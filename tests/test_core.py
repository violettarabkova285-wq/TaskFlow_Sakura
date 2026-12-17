import json, tempfile, unittest
from pathlib import Path
from taskflow.storage import Storage
from taskflow.managers import TaskManager, CategoryManager
from taskflow.models import Task
from taskflow.statistics import Statistics

class CoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.storage=Storage(self.tmp.name)
        self.tasks=TaskManager(self.storage); self.categories=CategoryManager(self.storage,self.tasks)
    def tearDown(self): self.tmp.cleanup()
    def test_task_persistence(self):
        self.tasks.add(Task.create('Проверка',priority=4))
        self.assertEqual(TaskManager(self.storage).all()[0].title,'Проверка')
    def test_update_delete(self):
        t=self.tasks.add(Task.create('Удалить')); self.assertTrue(self.tasks.update(t.id,status='В работе'))
        self.assertEqual(self.tasks.get(t.id).status,'В работе'); self.assertTrue(self.tasks.delete(t.id))
    def test_category(self):
        self.assertTrue(self.categories.add('Учёба')); self.assertFalse(self.categories.add('Учёба'))
    def test_empty_statistics(self): self.assertEqual(Statistics(self.tasks).calculate()['completion_rate'],0.0)

if __name__=='__main__': unittest.main()

class StorageSafetyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.storage = Storage(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_backup_restore_is_atomic_and_restores_data(self):
        manager = TaskManager(self.storage)
        manager.add(Task.create('До копии'))
        self.storage.create_backup()
        manager.add(Task.create('После копии'))
        ok, message = self.storage.restore_latest()
        self.assertTrue(ok, message)
        self.assertEqual([task.title for task in TaskManager(self.storage).all()], ['До копии'])
        self.assertTrue(any(self.storage.backups.glob('backup_*')))

    def test_corrupt_json_is_preserved_for_recovery(self):
        self.storage.paths['tasks'].write_text('{broken', encoding='utf-8')
        self.assertEqual(self.storage.read('tasks'), [])
        damaged = list(self.storage.backups.glob('tasks_damaged_*.json'))
        self.assertEqual(len(damaged), 1)
        self.assertEqual(damaged[0].read_text(encoding='utf-8'), '{broken')

    def test_user_data_migration_never_overwrites_existing_user_data(self):
        from taskflow.app_paths import user_data_directory
        root = Path(self.tmp.name)
        legacy = root / 'legacy'
        legacy_data = legacy / 'data'
        legacy_data.mkdir(parents=True)
        (legacy_data / 'tasks.json').write_text('[{"title":"legacy"}]', encoding='utf-8')
        (legacy_data / 'categories.json').write_text('[{"id":"general","name":"Old"}]', encoding='utf-8')
        target = root / 'profile'
        result = user_data_directory(install_dir=legacy, appdata_dir=target)
        self.assertEqual(json.loads((result / 'tasks.json').read_text(encoding='utf-8'))[0]['title'], 'legacy')
        (result / 'tasks.json').write_text('[{"title":"new"}]', encoding='utf-8')
        user_data_directory(install_dir=legacy, appdata_dir=target)
        self.assertEqual(json.loads((result / 'tasks.json').read_text(encoding='utf-8'))[0]['title'], 'new')
