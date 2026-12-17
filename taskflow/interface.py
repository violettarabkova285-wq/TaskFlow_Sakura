from datetime import date
from .storage import Storage
from .managers import TaskManager,CategoryManager
from .models import Task
from .planner import Planner
from .search import SearchEngine
from .statistics import Statistics
from .cpp_bridge import CppPriorityEngine

PRIORITIES={1:'Низкий',2:'Пониженный',3:'Обычный',4:'Высокий',5:'Критический'}
STATUSES=['Новая','В работе','Выполнена']

class TaskFlowApp:
    def __init__(self):
        self.storage=Storage(); self.tasks=TaskManager(self.storage); self.categories=CategoryManager(self.storage,self.tasks)
        self.planner=Planner(self.tasks); self.search=SearchEngine(self.tasks); self.stats=Statistics(self.tasks); self.cpp=CppPriorityEngine()
    @staticmethod
    def ask(prompt,default=None):
        x=input(prompt).strip(); return x if x else default
    @staticmethod
    def number(prompt,lo,hi,default=None):
        while True:
            raw=input(prompt).strip()
            if not raw and default is not None: return default
            try:
                n=int(raw)
                if lo<=n<=hi:return n
            except ValueError: pass
            print(f'Введите число от {lo} до {hi}.')
    @staticmethod
    def read_date(prompt,optional=True):
        while True:
            raw=input(prompt).strip()
            if not raw and optional:return None
            try:return date.fromisoformat(raw).isoformat()
            except ValueError:print('Формат даты: YYYY-MM-DD, например 2026-12-20.')
    def show_categories(self):
        for c in self.categories.all():print(f"  {c['id']} — {c['name']}")
    def print_tasks(self,items):
        if not items: print('Задач не найдено.'); return
        print('-'*68)
        for t in items:
            cat=self.categories.get_name(t.category_id); late=' [ПРОСРОЧЕНА]' if t.is_overdue else ''
            print(f'#{t.id} | {t.title}{late}\n  {t.status} | {PRIORITIES.get(t.priority)} | {cat} | {t.deadline or "без срока"}')
            if t.description: print('  '+t.description)
        print('-'*68)
    def add_task(self):
        title=self.ask('Название: ')
        if not title: print('Название обязательно.'); return
        desc=self.ask('Описание: ',''); self.show_categories(); cid=self.ask('ID категории [general]: ','general')
        if not any(c['id']==cid for c in self.categories.all()):cid='general'
        p=self.number('Приоритет 1–5 [3]: ',1,5,3); due=self.read_date('Срок YYYY-MM-DD (Enter — нет): ')
        complexity=self.number('Сложность 1–5 [3]: ',1,5,3)
        while True:
            try: hours=max(0.0,float(self.ask('Оставшееся время в часах [1]: ','1').replace(',','.'))); break
            except ValueError: print('Введите число, например 2.5.')
        t=self.tasks.add(Task.create(title,desc,cid,p,due,complexity,hours)); print(f'Добавлено. ID: {t.id}')
    def edit_task(self):
        t=self.tasks.get(self.ask('ID задачи: '))
        if not t:print('Не найдена.');return
        title=self.ask(f'Название [{t.title}]: ',t.title); desc=self.ask(f'Описание [{t.description}]: ',t.description)
        p=self.number(f'Приоритет [{t.priority}]: ',1,5,t.priority)
        complexity=self.number(f'Сложность [{t.complexity}]: ',1,5,t.complexity)
        while True:
            try: hours=max(0.0,float(self.ask(f'Оставшееся время в часах [{t.hours_remaining:g}]: ',str(t.hours_remaining)).replace(',','.'))); break
            except ValueError: print('Введите число, например 2.5.')
        self.show_categories()
        cid=self.ask(f'ID категории [{t.category_id or "general"}]: ',t.category_id or 'general')
        raw=self.ask(f'Срок [{t.deadline or "нет"}] (Enter — без изменений, - — убрать): ',t.deadline or '')
        due=None if raw=='-' else raw or None
        if due:
            try:date.fromisoformat(due)
            except ValueError:print('Дата неверна; срок оставлен прежним.');due=t.deadline
        self.tasks.update(t.id,title=title,description=desc,priority=p,category_id=cid,deadline=due,complexity=complexity,hours_remaining=hours);print('Сохранено.')
    def delete_task(self):
        print('Удалено.' if self.tasks.delete(self.ask('ID задачи: ')) else 'Задача не найдена.')
    def status_task(self):
        tid=self.ask('ID задачи: ');t=self.tasks.get(tid)
        if not t:print('Не найдена.');return
        for i,s in enumerate(STATUSES,1):print(f'{i}. {s}')
        self.tasks.set_status(tid,STATUSES[self.number('Статус: ',1,3)-1]);print('Статус изменён.')
    def category_menu(self):
        self.show_categories();print('1. Добавить  2. Удалить  0. Назад');c=self.ask('> ','0')
        if c=='1':print('Добавлено.' if self.categories.add(self.ask('Название: ')) else 'Пустое или повторяющееся имя.')
        elif c=='2':print('Удалено.' if self.categories.delete(self.ask('ID: ')) else 'Нельзя удалить эту категорию или ID не найден.')
    def planner_view(self):self.print_tasks(self.planner.upcoming(self.number('Показать ближайшие дни [7]: ',1,90,7)))
    def calendar_view(self):
        today=date.today();raw=self.ask(f'Месяц YYYY-MM [{today:%Y-%m}]: ',f'{today:%Y-%m}')
        try:
            y,m=map(int,raw.split('-'));weeks,byday=self.planner.month_calendar(y,m)
            print(f'{y}-{m:02d}  ПН  ВТ  СР  ЧТ  ПТ  СБ  ВС')
            for w in weeks:print('   '.join(f'{d:2}' if d else '  ' for d in w))
            for d in sorted(byday):print(f'{d:02d}: '+'; '.join(t.title for t in byday[d]))
        except ValueError:print('Неверный месяц.')
    def search_view(self):
        q=self.ask('Поиск по названию/описанию (Enter — все): ','');print('Сортировка: 1 срок, 2 приоритет, 3 название, 4 дата создания')
        sort={1:'deadline',2:'priority',3:'title',4:'created'}[self.number('Выбор [1]: ',1,4,1)]
        print('Статус: 0 любой, 1 Новая, 2 В работе, 3 Выполнена');s=self.number('Выбор [0]: ',0,3,0)
        p=self.number('Минимальный приоритет 1–5 (0 — любой): ',0,5,0)
        self.print_tasks(self.search.search(q,status=STATUSES[s-1] if s else None,min_priority=p or None,sort_by=sort))
    def statistics_view(self):
        s=self.stats.calculate();print(f"Всего: {s['total']} | Активных: {s['active']} | Выполнено: {s['completed']} | Просрочено: {s['overdue']}\nВыполнение: {s['completion_rate']}%")
        for st in STATUSES:print(f"{st}: {s['statuses'].get(st,0)}")
        for p in range(5,0,-1):print(f"{PRIORITIES[p]}: {s['priorities'].get(p,0)}")
    def cpp_view(self):
        if not self.cpp.available:print('C++ DLL не найдена. Основная программа работает; соберите DLL по README.md.');return
        try:
            for score,t in self.cpp.rank_tasks([x for x in self.tasks.all() if x.status!='Выполнена']):print(f'{score:5.1f}/100  {t.title} [{t.id}]')
        except Exception as e:print(f'Ошибка C++: {e}')
    def settings_view(self):
        s=self.storage.read('settings');print(f"Приоритет по умолчанию: {s.get('default_priority',3)}\nАвтокопирование: {s.get('auto_backup',True)}")
        print('1. Изменить приоритет по умолчанию  2. Переключить автокопирование  0. Назад');c=self.ask('> ','0')
        if c=='1':s['default_priority']=self.number('Новый приоритет 1–5: ',1,5)
        elif c=='2':s['auto_backup']=not s.get('auto_backup',True)
        self.storage.write('settings',s);print('Настройки сохранены.')
    def backup_menu(self):
        print('1. Создать копию  2. Восстановить последнюю копию  0. Назад');c=self.ask('> ','0')
        if c=='1':print('Создано: '+str(self.storage.create_backup()))
        elif c=='2' and self.ask('Заменить текущие данные? (да/нет): ','нет').casefold()=='да':
            ok,msg=self.storage.restore_latest();print(msg)
            if ok:self.__init__()
    def run(self):
        actions={'1':lambda:self.print_tasks(self.tasks.all()),'2':self.add_task,'3':self.edit_task,'4':self.delete_task,
        '5':self.status_task,'6':self.category_menu,'7':self.planner_view,'8':self.calendar_view,'9':self.search_view,
        '10':self.statistics_view,'11':lambda:self.print_tasks(self.tasks.overdue()),'12':self.cpp_view,'13':self.settings_view,'14':self.backup_menu}
        while True:
            print('\n'+'='*68+'\nTASKFLOW — ПЛАНИРОВЩИК ЗАДАЧ\n'+'='*68)
            print('1 Все задачи             2 Добавить задачу\n3 Редактировать           4 Удалить\n5 Изменить статус         6 Категории\n7 Планировщик             8 Календарь\n9 Поиск и фильтры         10 Статистика\n11 Просроченные           12 Умная приоритизация (C++)\n13 Настройки              14 Резервная копия / восстановление\n0 Выход')
            c=self.ask('Выберите действие: ','0')
            if c=='0':print('Данные сохранены. До встречи!');break
            try:
                if c in actions:actions[c]()
                else:print('Неизвестный пункт меню.')
            except (KeyboardInterrupt,EOFError):print('\nОперация отменена.')
            except Exception as e:print(f'Ошибка: {e}')
            input('\nНажмите Enter для продолжения...')
