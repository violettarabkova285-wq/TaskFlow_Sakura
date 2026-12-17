"""Durable JSON storage with atomic writes and recoverable backups."""
import json
import os
import shutil
from datetime import datetime
from pathlib import Path


DEFAULTS = {
    'tasks': [],
    'categories': [{'id': 'general', 'name': 'Общее'}],
    'settings': {'default_priority': 3, 'auto_backup': True, 'week_starts_monday': True},
}


class Storage:
    def __init__(self, base_dir=None):
        self.base = Path(base_dir) if base_dir else Path(__file__).resolve().parent.parent
        self.data = self.base
        self.backups = self.data / 'backups'
        self.data.mkdir(parents=True, exist_ok=True)
        self.backups.mkdir(parents=True, exist_ok=True)
        self.paths = {key: self.data / f'{key}.json' for key in DEFAULTS}
        for key, value in DEFAULTS.items():
            if not self.paths[key].exists():
                self._atomic(self.paths[key], value)

    def read(self, key):
        if key not in self.paths:
            raise KeyError(f'Неизвестный раздел данных: {key}')
        path = self.paths[key]
        try:
            with path.open(encoding='utf-8') as stream:
                value = json.load(stream)
            expected = list if key in ('tasks', 'categories') else dict
            if not isinstance(value, expected):
                raise ValueError(f'Ожидался JSON-объект типа {expected.__name__}')
            return value
        except (OSError, json.JSONDecodeError, ValueError):
            # Keep the damaged original for manual recovery instead of silently deleting it.
            if path.exists():
                stamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
                damaged = self.backups / f'{key}_damaged_{stamp}.json'
                try:
                    shutil.copy2(path, damaged)
                except OSError:
                    pass
            return json.loads(json.dumps(DEFAULTS[key], ensure_ascii=False))

    @staticmethod
    def _atomic(path, data):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + '.tmp')
        try:
            with tmp.open('w', encoding='utf-8', newline='\n') as stream:
                json.dump(data, stream, ensure_ascii=False, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(tmp, path)
        finally:
            if tmp.exists():
                tmp.unlink(missing_ok=True)

    def write(self, key, data):
        if key not in self.paths:
            raise KeyError(f'Неизвестный раздел данных: {key}')
        expected = list if key in ('tasks', 'categories') else dict
        if not isinstance(data, expected):
            raise TypeError(f'{key} должен быть типа {expected.__name__}')
        if key == 'tasks' and self.read('settings').get('auto_backup', True) and self.paths[key].exists():
            stamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
            shutil.copy2(self.paths[key], self.backups / f'tasks_{stamp}.json')
            old = sorted(self.backups.glob('tasks_*.json'), key=lambda item: item.stat().st_mtime)
            for item in old[:-20]:
                item.unlink(missing_ok=True)
        self._atomic(self.paths[key], data)

    def create_backup(self):
        folder = self.backups / ('backup_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
        folder.mkdir(parents=True, exist_ok=False)
        for path in self.paths.values():
            if path.exists():
                shutil.copy2(path, folder / path.name)
        return folder

    def restore_latest(self):
        folders = sorted(self.backups.glob('backup_*'), key=lambda item: item.name, reverse=True)
        if not folders:
            return False, 'Резервные копии не найдены.'
        folder = folders[0]
        restored = {}
        try:
            # Validate every available file before replacing any current data.
            for key, path in self.paths.items():
                source = folder / path.name
                if source.exists():
                    with source.open(encoding='utf-8') as stream:
                        value = json.load(stream)
                    expected = list if key in ('tasks', 'categories') else dict
                    if not isinstance(value, expected):
                        raise ValueError(f'Некорректный формат {path.name}')
                    restored[key] = value
            if not restored:
                return False, 'В резервной копии нет файлов данных.'
            # Keep the current state recoverable before applying an older snapshot.
            safety_copy = self.create_backup()
            for key, value in restored.items():
                self._atomic(self.paths[key], value)
        except (OSError, json.JSONDecodeError, ValueError) as error:
            return False, f'Не удалось восстановить копию: {error}'
        return True, f'Восстановлена копия {folder.name}. Текущее состояние сохранено в {safety_copy.name}.'
