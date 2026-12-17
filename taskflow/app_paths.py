"""Stable per-user application data paths and safe first-run migration."""
import os
import shutil
import sys
from pathlib import Path


def user_data_directory(install_dir=None, appdata_dir=None):
    """Return the Windows roaming data folder and import legacy JSON once.

    The optional arguments make path selection and migration deterministic in tests.
    Existing destination files are never overwritten.
    """
    if appdata_dir is None:
        if sys.platform == 'win32':
            appdata_dir = os.environ.get('APPDATA') or (Path.home() / 'AppData' / 'Roaming')
        else:
            appdata_dir = Path.home() / '.local' / 'share'
    data_dir = Path(appdata_dir) / 'TaskFlow Sakura'
    data_dir.mkdir(parents=True, exist_ok=True)

    legacy_candidates = []
    if install_dir is not None:
        legacy_candidates.append(Path(install_dir) / 'data')
    # The previous desktop build used this literal path instead of APPDATA.
    legacy_candidates.append(Path.home() / 'AppData' / 'Roaming' / 'TaskFlow Sakura')
    if not (data_dir / 'tasks.json').exists():
        for legacy_data in legacy_candidates:
            if not (legacy_data / 'tasks.json').is_file():
                continue
            for name in ('tasks.json', 'categories.json', 'settings.json'):
                source = legacy_data / name
                destination = data_dir / name
                if source.is_file() and not destination.exists():
                    shutil.copy2(source, destination)
            break
    return data_dir
