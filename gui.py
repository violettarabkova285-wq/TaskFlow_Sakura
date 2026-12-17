import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QAction, QFont, QIcon, QPixmap, QTextCharFormat, QColor
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QStackedWidget, QTableWidget, QTableWidgetItem,
    QHeaderView, QLineEdit, QComboBox, QDialog, QFormLayout, QTextEdit,
    QSpinBox, QDoubleSpinBox, QDateEdit, QMessageBox, QCalendarWidget,
    QProgressBar, QInputDialog, QSizePolicy, QAbstractItemView, QGraphicsOpacityEffect
)

from taskflow.storage import Storage
from taskflow.app_paths import user_data_directory
from taskflow.managers import TaskManager, CategoryManager
from taskflow.models import Task
from taskflow.cpp_bridge import CppPriorityEngine

FROZEN = getattr(sys, "frozen", False)
APP_DIR = Path(sys._MEIPASS) if FROZEN else Path(__file__).resolve().parent
INSTALL_DIR = Path(sys.executable).resolve().parent if FROZEN else APP_DIR
ASSET_DIR = APP_DIR / "assets"

PINK = "#E7A0C0"
PINK_DARK = "#D27FA8"
PINK_PALE = "#35243F"
BG = "#081426"
CARD = "#14233B"
TEXT = "#F2F4FA"
MUTED = "#A9B5CC"
BORDER = "#2C3D5B"
GREEN = "#72C7A7"
RED = "#F08091"
ORANGE = "#E7B36F"
BLUE = "#8DADEB"

STYLESHEET = f"""
QMainWindow, QWidget#root {{ background: {BG}; color: {TEXT}; font-family: 'Segoe UI'; font-size: 10pt; }}
QWidget {{ color: {TEXT}; }}
QLabel#muted {{ color: {MUTED}; }}
QLabel#pageTitle {{ font-size: 23pt; font-weight: 750; color: #F7F2FB; }}
QLabel#cardValue {{ font-size: 25pt; font-weight: 750; color: {TEXT}; }}
QLabel#sectionTitle {{ font-size: 14pt; font-weight: 700; color: #F1EAF7; }}
QLabel#brandName {{ font-size: 18pt; font-weight: 800; color: #FFF4FA; }}
QFrame#topPanel {{
    background-color: #101E36;
    border: 1px solid #344766;
    border-radius: 16px;
    background-color: rgba(16, 30, 54, 245);
}}
QFrame#card {{ background: rgba(17,31,53,238); border: 1px solid {BORDER}; border-radius: 16px; }}
QFrame#softCard {{ background: rgba(27,38,65,238); border: 1px solid #3B4265; border-radius: 16px; }}
QPushButton {{ background: #1B2B47; border: 1px solid #3A4B6B; border-radius: 10px; padding: 9px 15px; color: {TEXT}; }}
QPushButton:hover {{ border-color: {PINK}; color: #FFE5F0; background: #293451; }}
QPushButton#primary {{ background: {PINK_DARK}; color: #160F20; border: 0; font-weight: 750; }}
QPushButton#primary:hover {{ background: #F0B2CE; }}
QPushButton#nav {{ border: 0; background: rgba(8,18,36,125); padding: 12px 16px; color: #D1D9E9; font-weight: 650; }}
QPushButton#nav:hover {{ background: rgba(64,75,111,180); color: white; }}
QPushButton#nav:checked {{ color: #FFE4F0; background: rgba(190,111,157,150); border: 1px solid rgba(239,180,211,120); border-radius: 10px; }}
QLineEdit, QComboBox, QTextEdit, QSpinBox, QDoubleSpinBox, QDateEdit {{ background: #0D1A2E; color: {TEXT}; border: 1px solid #3A4C6B; border-radius: 9px; padding: 8px; min-height: 20px; selection-background-color: {PINK_DARK}; selection-color: #160F20; }}
QLineEdit:focus, QComboBox:focus, QTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus {{ border: 1px solid {PINK}; }}
QComboBox::drop-down {{ border: 0; width: 24px; }}
QComboBox QAbstractItemView {{ background: #14233B; color: {TEXT}; selection-background-color: #684568; selection-color: white; border: 1px solid {BORDER}; }}
QTableWidget {{ background: rgba(13,26,46,242); alternate-background-color: rgba(24,39,64,242); color: {TEXT}; border: 1px solid {BORDER}; border-radius: 13px; gridline-color: #263955; selection-background-color: #4B385A; selection-color: white; outline: 0; }}
QTableWidget::item {{ padding: 8px 7px; border-bottom: 1px solid #263955; }}
QHeaderView::section {{ background: #1B2B47; color: #D9C9E2; border: 0; border-bottom: 1px solid {BORDER}; padding: 12px 9px; font-weight: 700; }}
QCalendarWidget QWidget {{ background: #14233B; color: {TEXT}; alternate-background-color: #1B2B47; }}
QCalendarWidget QToolButton {{ color: #FFE4F0; background: #34405F; border: 0; border-radius: 7px; padding: 6px; margin: 3px; }}
QCalendarWidget QSpinBox {{ background: #0D1A2E; color: {TEXT}; }}
QCalendarWidget QAbstractItemView:enabled {{ color: {TEXT}; background: #14233B; selection-background-color: {PINK_DARK}; selection-color: #160F20; }}
QProgressBar {{ border: 0; background: #263752; border-radius: 6px; height: 11px; text-align: center; color: transparent; }}
QProgressBar::chunk {{ background: {PINK}; border-radius: 6px; }}
QScrollBar:vertical {{ background: #0D1A2E; width: 11px; margin: 2px; border-radius: 5px; }}
QScrollBar::handle:vertical {{ background: #52617F; min-height: 24px; border-radius: 5px; }}
QScrollBar::handle:vertical:hover {{ background: {PINK_DARK}; }}
"""

DIALOG_STYLESHEET = f"""
QDialog {{ background-color: #101D34; color: {TEXT}; border: 1px solid #344766; }}
QDialog QWidget {{ color: {TEXT}; font-family: 'Segoe UI'; font-size: 10pt; }}
QDialog QLabel {{ color: #E8DDEB; background: transparent; font-weight: 650; padding: 1px 0; }}
QDialog QLineEdit, QDialog QComboBox, QDialog QTextEdit,
QDialog QSpinBox, QDialog QDoubleSpinBox, QDialog QDateEdit {{
    background-color: #0B172A; color: #F5F3FA;
    border: 1px solid #435371; border-radius: 9px;
    padding: 8px 10px; min-height: 22px;
    selection-background-color: {PINK_DARK}; selection-color: #160F20;
}}
QDialog QLineEdit:focus, QDialog QComboBox:focus, QDialog QTextEdit:focus,
QDialog QSpinBox:focus, QDialog QDoubleSpinBox:focus, QDialog QDateEdit:focus {{
    border: 2px solid {PINK};
}}
QDialog QComboBox QAbstractItemView {{ background: #14233B; color: {TEXT}; selection-background-color: #684568; }}
QDialog QPushButton {{ background: #1B2B47; color: #F2F4FA; border: 1px solid #435371; border-radius: 9px; padding: 9px 16px; }}
QDialog QPushButton:hover {{ background: #2C3A58; border-color: {PINK}; }}
QDialog QPushButton#primary {{ background: {PINK_DARK}; color: #160F20; border: 0; font-weight: 750; }}
QDialog QPushButton#primary:hover {{ background: #F0B2CE; }}
"""


def make_card(soft=False):
    frame = QFrame()
    frame.setObjectName("softCard" if soft else "card")
    return frame



class TaskDialog(QDialog):
    def __init__(self, categories, task=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Редактировать задачу" if task else "Новая задача")
        self.setMinimumWidth(500)
        self.setStyleSheet(DIALOG_STYLESHEET)
        self.setAutoFillBackground(True)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(22, 18, 22, 18)
        outer.setSpacing(10)

        intro = QLabel("Заполните детали задачи 🌸")
        intro.setStyleSheet("font-size: 13pt; font-weight: 750; color: #F4B8D2; padding-bottom: 4px;")
        outer.addWidget(intro)

        def add_field(caption, widget, hint=None):
            group = QVBoxLayout()
            group.setSpacing(4)
            label = QLabel(caption)
            label.setStyleSheet("color: #F1EAF7; background: transparent; font-weight: 700; padding: 2px 0;")
            group.addWidget(label)
            if hint:
                widget.setToolTip(hint)
            group.addWidget(widget)
            outer.addLayout(group)

        self.title = QLineEdit(task.title if task else "")
        self.title.setPlaceholderText("Например: подготовить проект")
        add_field("Название задачи *", self.title)

        self.description = QTextEdit()
        self.description.setFixedHeight(72)
        self.description.setPlaceholderText("Кратко опишите, что нужно сделать…")
        self.description.setPlainText(task.description if task else "")
        add_field("Описание", self.description)

        self.category = QComboBox()
        self.category.addItem("Общее", "general")
        for c in categories:
            if c["id"] != "general":
                self.category.addItem(c["name"], c["id"])
        if task:
            idx = self.category.findData(task.category_id)
            if idx >= 0:
                self.category.setCurrentIndex(idx)
        add_field("Категория", self.category)

        self.priority = QComboBox()
        self.priority.addItems(["1 — Очень низкий", "2 — Низкий", "3 — Средний", "4 — Высокий", "5 — Срочный"])
        self.priority.setCurrentIndex((task.priority - 1) if task else 2)
        add_field("Приоритет", self.priority)

        self.status = QComboBox()
        self.status.addItems(["Новая", "В процессе", "Ожидает", "Выполнена"])
        if task:
            self.status.setCurrentText(task.status)
        add_field("Статус", self.status)

        self.deadline = QDateEdit()
        self.deadline.setCalendarPopup(True)
        self.deadline.setDisplayFormat("dd.MM.yyyy")
        self.deadline.setSpecialValueText("Без срока")
        self.deadline.setMinimumDate(QDate(2000, 1, 1))
        self.deadline.setDate(QDate.fromString(task.deadline, "yyyy-MM-dd") if task and task.deadline else QDate(2000, 1, 1))
        add_field("Срок выполнения", self.deadline)

        extra = QHBoxLayout()
        self.complexity = QSpinBox()
        self.complexity.setRange(1, 5)
        self.complexity.setValue(task.complexity if task else 3)
        self.hours = QDoubleSpinBox()
        self.hours.setRange(0, 1000)
        self.hours.setDecimals(1)
        self.hours.setValue(task.hours_remaining if task else 1.0)
        left = QVBoxLayout(); left.setSpacing(4)
        left_label = QLabel("Сложность (1–5)"); left_label.setStyleSheet("color: #F1EAF7; background: transparent; font-weight: 700; padding: 2px 0;")
        left.addWidget(left_label); left.addWidget(self.complexity)
        right = QVBoxLayout(); right.setSpacing(4)
        right_label = QLabel("Осталось часов"); right_label.setStyleSheet("color: #F1EAF7; background: transparent; font-weight: 700; padding: 2px 0;")
        right.addWidget(right_label); right.addWidget(self.hours)
        extra.addLayout(left); extra.addLayout(right)
        outer.addLayout(extra)

        buttons = QHBoxLayout()
        buttons.addStretch()
        cancel = QPushButton("Отмена")
        cancel.clicked.connect(self.reject)
        save = QPushButton("Сохранить")
        save.setObjectName("primary")
        save.clicked.connect(self.accept)
        buttons.addWidget(cancel)
        buttons.addWidget(save)
        outer.addLayout(buttons)

    def values(self):
        deadline = self.deadline.date().toString("yyyy-MM-dd")
        if self.deadline.date() == QDate(2000, 1, 1):
            deadline = None
        return dict(title=self.title.text().strip(), description=self.description.toPlainText().strip(),
                    category_id=self.category.currentData(), priority=self.priority.currentIndex() + 1,
                    status=self.status.currentText(), deadline=deadline,
                    complexity=self.complexity.value(), hours_remaining=self.hours.value())


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TaskFlow Sakura — личный планировщик")
        icon_path = ASSET_DIR / "taskflow_sakura.ico"
        if icon_path.exists(): self.setWindowIcon(QIcon(str(icon_path)))
        self.resize(1280, 820)
        self.setMinimumSize(1000, 680)
        self.storage = Storage(user_data_directory(install_dir=INSTALL_DIR))
        self.tasks = TaskManager(self.storage)
        self.categories = CategoryManager(self.storage, self.tasks)
        self.cpp = CppPriorityEngine()
        self.current_page = "Обзор"

        root = QWidget(); root.setObjectName("root")
        self.setCentralWidget(root)
        self.background = QLabel(root)
        self.background.setGeometry(root.rect())
        self.background.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.background.setScaledContents(True)
        self.background.setAlignment(Qt.AlignBottom | Qt.AlignRight)
        self.background.lower()
        self._background_pixmap = QPixmap(str(ASSET_DIR / "night_scene.jpg"))
        if not self._background_pixmap.isNull():
            self.background.setPixmap(self._background_pixmap)
        effect = QGraphicsOpacityEffect(self.background); effect.setOpacity(0.34)
        self.background.setGraphicsEffect(effect)

        outer = QVBoxLayout(root); outer.setContentsMargins(28, 20, 28, 24); outer.setSpacing(18)
        top_panel = QFrame(); top_panel.setObjectName("topPanel")
        top = QHBoxLayout(top_panel)
        top.setContentsMargins(18, 12, 18, 12)
        top.setSpacing(10)
        brand = QHBoxLayout()
        logo = QLabel(); logo.setFixedSize(54, 54)
        logo.setPixmap(QPixmap(str(ASSET_DIR / "taskflow_sakura.png")).scaled(48, 48, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        brand.addWidget(logo)
        namecol = QVBoxLayout(); namecol.setSpacing(1)
        name = QLabel("TaskFlow Sakura"); name.setObjectName("brandName")
        sub = QLabel("夜の京都  •  Планируй под звёздами"); sub.setObjectName("muted")
        namecol.addWidget(name); namecol.addWidget(sub); brand.addLayout(namecol)
        top.addLayout(brand); top.addStretch()
        self.nav_buttons = {}
        for label in ["Обзор", "Задачи", "Календарь", "Аналитика"]:
            b = QPushButton(label); b.setObjectName("nav"); b.setCheckable(True)
            b.clicked.connect(lambda checked=False, p=label: self.show_page(p))
            self.nav_buttons[label] = b; top.addWidget(b)
        add = QPushButton("＋ Новая задача"); add.setObjectName("primary"); add.clicked.connect(self.add_task)
        top.addWidget(add)
        outer.addWidget(top_panel)

        self.pages = QStackedWidget()
        self.pages.setStyleSheet("QStackedWidget { background: transparent; }")
        outer.addWidget(self.pages, 1)
        self.dashboard = self.build_dashboard()
        self.task_page = self.build_tasks_page()
        self.calendar_page = self.build_calendar_page()
        self.analytics_page = self.build_analytics_page()
        for page in [self.dashboard, self.task_page, self.calendar_page, self.analytics_page]:
            page.setAttribute(Qt.WA_TranslucentBackground, True)
            page.setStyleSheet("background: transparent;")
            self.pages.addWidget(page)
        self.show_page("Обзор")
        self.refresh_all()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "background"):
            self.background.setGeometry(self.centralWidget().rect())
            self.background.lower()

    def page_heading(self, title, subtitle):
        box = QVBoxLayout(); box.setSpacing(4)
        a = QLabel(title); a.setObjectName("pageTitle")
        b = QLabel(subtitle); b.setObjectName("muted")
        box.addWidget(a); box.addWidget(b)
        return box

    def metric_card(self, title, accent=PINK):
        f = make_card(); l = QVBoxLayout(f); l.setContentsMargins(18, 15, 18, 15); l.setSpacing(5)
        t = QLabel(title); t.setObjectName("muted")
        v = QLabel("0"); v.setObjectName("cardValue"); v.setStyleSheet(f"color:{accent};")
        l.addWidget(t); l.addWidget(v)
        return f, v

    def build_dashboard(self):
        w = QWidget(); layout = QVBoxLayout(w); layout.setSpacing(17)
        layout.addLayout(self.page_heading("Добро пожаловать 🌸", "Небольшие шаги каждый день складываются в большой результат."))
        grid = QGridLayout(); grid.setSpacing(13)
        self.metric_total_card, self.metric_total = self.metric_card("Всего задач", PINK_DARK)
        self.metric_active_card, self.metric_active = self.metric_card("В работе", BLUE)
        self.metric_done_card, self.metric_done = self.metric_card("Выполнено", GREEN)
        self.metric_late_card, self.metric_late = self.metric_card("Просрочено", RED)
        for i, f in enumerate([self.metric_total_card, self.metric_active_card, self.metric_done_card, self.metric_late_card]): grid.addWidget(f, 0, i)
        layout.addLayout(grid)
        row = QHBoxLayout(); section = QLabel("Ближайшие задачи"); section.setObjectName("sectionTitle")
        row.addWidget(section); row.addStretch()
        btn = QPushButton("Все задачи →"); btn.clicked.connect(lambda: self.show_page("Задачи")); row.addWidget(btn)
        layout.addLayout(row)
        self.upcoming_table = self.make_table(["Задача", "Категория", "Приоритет", "Срок", "Статус"])
        self.upcoming_table.setMinimumHeight(230); layout.addWidget(self.upcoming_table, 1)
        return w

    def build_tasks_page(self):
        w = QWidget(); layout = QVBoxLayout(w); layout.setSpacing(13)
        layout.addLayout(self.page_heading("Мои задачи", "Все важные детали теперь видны сразу — без открытия каждой задачи."))
        controls = QHBoxLayout()
        self.search = QLineEdit(); self.search.setPlaceholderText("⌕  Поиск по названию и описанию…"); self.search.textChanged.connect(self.refresh_tasks_table)
        self.status_filter = QComboBox(); self.status_filter.addItems(["Все статусы", "Новая", "В процессе", "Ожидает", "Выполнена"]); self.status_filter.currentTextChanged.connect(self.refresh_tasks_table)
        self.category_filter = QComboBox(); self.category_filter.addItem("Все категории", ""); self.category_filter.currentIndexChanged.connect(self.refresh_tasks_table)
        controls.addWidget(self.search, 2); controls.addWidget(self.status_filter); controls.addWidget(self.category_filter); layout.addLayout(controls)
        actions = QHBoxLayout()
        for text, fn in [("＋ Добавить", self.add_task), ("Изменить", self.edit_task), ("Удалить", self.delete_task), ("Сменить статус", self.change_status), ("Умный приоритет", self.smart_priority)]:
            b = QPushButton(text)
            if text.startswith("＋"): b.setObjectName("primary")
            b.clicked.connect(fn); actions.addWidget(b)
        actions.addStretch(); layout.addLayout(actions)
        self.tasks_table = self.make_table(["Название задачи", "Категория", "Приоритет", "Срок", "Статус", "ID"])
        self.tasks_table.setColumnHidden(5, True); self.tasks_table.doubleClicked.connect(self.edit_task)
        self.tasks_table.setMinimumHeight(280); layout.addWidget(self.tasks_table, 1)
        hint = QLabel("Подсказка: дважды щёлкните по задаче, чтобы открыть её редактирование."); hint.setObjectName("muted")
        layout.addWidget(hint)
        return w

    def build_calendar_page(self):
        w = QWidget(); layout = QVBoxLayout(w); layout.setSpacing(14)
        layout.addLayout(self.page_heading("Календарь", "Розовые отметки показывают дни, на которые назначены задачи."))
        row = QHBoxLayout(); row.setSpacing(16)
        self.calendar = QCalendarWidget(); self.calendar.setGridVisible(True); self.calendar.setMinimumWidth(400); self.calendar.setVerticalHeaderFormat(QCalendarWidget.ISOWeekNumbers)
        self.calendar.setFirstDayOfWeek(Qt.Monday); self.calendar.selectionChanged.connect(self.refresh_calendar_list)
        cal_card = make_card(); cal_l = QVBoxLayout(cal_card); cal_l.setContentsMargins(12, 12, 12, 12); cal_l.addWidget(self.calendar)
        row.addWidget(cal_card, 1)
        right_card = make_card(); right = QVBoxLayout(right_card); right.setContentsMargins(18, 16, 18, 16); right.setSpacing(10)
        self.calendar_day_title = QLabel("Задачи на выбранный день"); self.calendar_day_title.setObjectName("sectionTitle")
        self.calendar_day_subtitle = QLabel("Выберите дату слева"); self.calendar_day_subtitle.setObjectName("muted")
        right.addWidget(self.calendar_day_title); right.addWidget(self.calendar_day_subtitle)
        self.calendar_list = self.make_table(["Задача", "Приоритет", "Статус"]); self.calendar_list.setMinimumHeight(240)
        right.addWidget(self.calendar_list, 1)
        self.calendar_empty = QLabel("На эту дату задач нет. Можно спокойно оставить день свободным 🌸")
        self.calendar_empty.setObjectName("muted"); self.calendar_empty.setWordWrap(True); right.addWidget(self.calendar_empty)
        row.addWidget(right_card, 1); layout.addLayout(row, 1)
        return w

    def build_analytics_page(self):
        w = QWidget(); layout = QVBoxLayout(w); layout.setSpacing(14)
        layout.addLayout(self.page_heading("Аналитика", "Понятная картина: сколько сделано, что в работе и где накапливаются задачи."))
        metrics = QGridLayout(); metrics.setSpacing(12)
        self.analytics_total_card, self.analytics_total = self.metric_card("Всего задач", PINK_DARK)
        self.analytics_done_card, self.analytics_done = self.metric_card("Завершено", GREEN)
        self.analytics_open_card, self.analytics_open = self.metric_card("Осталось", BLUE)
        self.analytics_overdue_card, self.analytics_overdue = self.metric_card("Просрочено", RED)
        for i, f in enumerate([self.analytics_total_card, self.analytics_done_card, self.analytics_open_card, self.analytics_overdue_card]): metrics.addWidget(f, 0, i)
        layout.addLayout(metrics)
        progress_card = make_card(soft=True); pl = QVBoxLayout(progress_card); pl.setContentsMargins(18, 14, 18, 14)
        progress_head = QHBoxLayout(); self.analytics_summary = QLabel("Общий прогресс: 0%"); self.analytics_summary.setObjectName("sectionTitle")
        self.progress_label = QLabel("0 из 0 выполнено"); self.progress_label.setObjectName("muted")
        progress_head.addWidget(self.analytics_summary); progress_head.addStretch(); progress_head.addWidget(self.progress_label); pl.addLayout(progress_head)
        self.progress = QProgressBar(); self.progress.setRange(0, 100); self.progress.setTextVisible(False); pl.addWidget(self.progress)
        layout.addWidget(progress_card)
        lower = QHBoxLayout(); lower.setSpacing(14)
        status_card = make_card(); sl = QVBoxLayout(status_card); sl.setContentsMargins(17, 14, 17, 14)
        st = QLabel("Распределение по статусам"); st.setObjectName("sectionTitle"); sl.addWidget(st)
        self.status_bars = {}
        for status, color in [("Новая", BLUE), ("В процессе", PINK), ("Ожидает", ORANGE), ("Выполнена", GREEN)]:
            line = QHBoxLayout(); label = QLabel(status); label.setMinimumWidth(100)
            bar = QProgressBar(); bar.setRange(0, 100); bar.setTextVisible(False); bar.setStyleSheet(f"QProgressBar::chunk{{background:{color};border-radius:5px;}}")
            count = QLabel("0"); count.setMinimumWidth(24); count.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            line.addWidget(label); line.addWidget(bar, 1); line.addWidget(count); sl.addLayout(line)
            self.status_bars[status] = (bar, count)
        sl.addStretch(); lower.addWidget(status_card, 1)
        cat_card = make_card(); cl = QVBoxLayout(cat_card); cl.setContentsMargins(17, 14, 17, 14)
        ct = QLabel("Задачи по категориям"); ct.setObjectName("sectionTitle"); cl.addWidget(ct)
        self.category_stats = self.make_table(["Категория", "Всего", "Готово", "Прогресс"]); self.category_stats.setMinimumHeight(220); cl.addWidget(self.category_stats, 1)
        lower.addWidget(cat_card, 1); layout.addLayout(lower, 1)
        return w

    def make_table(self, headers):
        t = QTableWidget(0, len(headers)); t.setHorizontalHeaderLabels(headers); self.style_table(t); return t

    def style_table(self, t):
        t.setAlternatingRowColors(True); t.setShowGrid(False); t.verticalHeader().setVisible(False)
        t.verticalHeader().setDefaultSectionSize(48)
        t.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        for col in range(1, t.columnCount()): t.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        t.setSelectionBehavior(QAbstractItemView.SelectRows); t.setSelectionMode(QAbstractItemView.SingleSelection)
        t.setEditTriggers(QAbstractItemView.NoEditTriggers); t.setWordWrap(True)
        t.setAlternatingRowColors(True); t.setShowGrid(False)

    def show_page(self, name):
        pages = {"Обзор": 0, "Задачи": 1, "Календарь": 2, "Аналитика": 3}
        self.pages.setCurrentIndex(pages[name]); self.current_page = name
        for key, b in self.nav_buttons.items(): b.setChecked(key == name)
        self.refresh_all()

    def selected_task(self, table=None):
        table = table or self.tasks_table
        row = table.currentRow()
        if row < 0: return None
        id_col = 5 if table.columnCount() > 5 else -1
        if id_col < 0: return None
        item = table.item(row, id_col)
        return self.tasks.get(item.text()) if item else None

    def add_task(self):
        dlg = TaskDialog(self.categories.all(), parent=self)
        if dlg.exec():
            v = dlg.values()
            if not v["title"]:
                QMessageBox.warning(self, "Не указано название", "Введите название задачи."); return
            task = Task.create(v["title"], v["description"], v["category_id"], v["priority"], v["deadline"], v["complexity"], v["hours_remaining"])
            task.status = v["status"]
            self.tasks.add(task); self.refresh_all()

    def edit_task(self):
        task = self.selected_task()
        if not task: QMessageBox.information(self, "Выберите задачу", "Сначала выберите задачу в таблице."); return
        dlg = TaskDialog(self.categories.all(), task, self)
        if dlg.exec():
            v = dlg.values()
            if not v["title"]: QMessageBox.warning(self, "Не указано название", "Введите название задачи."); return
            self.tasks.update(task.id, **v); self.refresh_all()

    def delete_task(self):
        task = self.selected_task()
        if not task: QMessageBox.information(self, "Выберите задачу", "Сначала выберите задачу."); return
        answer = QMessageBox.question(self, "Удалить задачу", f"Удалить «{task.title}»?")
        if answer == QMessageBox.Yes: self.tasks.delete(task.id); self.refresh_all()

    def change_status(self):
        task = self.selected_task()
        if not task: QMessageBox.information(self, "Выберите задачу", "Сначала выберите задачу."); return
        choices = ["Новая", "В процессе", "Ожидает", "Выполнена"]
        value, ok = QInputDialog.getItem(self, "Статус задачи", "Новый статус:", choices, choices.index(task.status) if task.status in choices else 0, False)
        if ok: self.tasks.set_status(task.id, value); self.refresh_all()

    def smart_priority(self):
        if not self.cpp.available:
            QMessageBox.information(self, "C++ модуль не найден", "Приложение работает без C++ модуля. Чтобы включить умную приоритизацию, соберите модуль командой build_cpp.bat.")
            return
        try:
            ranked = self.cpp.rank_tasks([t for t in self.tasks.all() if t.status != "Выполнена"])
            lines = [f"{i + 1}. {t.title} — оценка {score:.2f}" for i, (score, t) in enumerate(ranked)]
            QMessageBox.information(self, "Умная приоритизация", "\n".join(lines) if lines else "Нет активных задач.")
        except Exception as e: QMessageBox.warning(self, "Ошибка C++", str(e))

    def priority_text(self, value):
        return {1: "Очень низкий", 2: "Низкий", 3: "Средний", 4: "Высокий", 5: "Срочный"}.get(value, "Средний")

    def status_color(self, status):
        return {"Новая": BLUE, "В процессе": PINK_DARK, "Ожидает": ORANGE, "Выполнена": GREEN}.get(status, MUTED)

    def fill_table(self, table, tasks, include_id=True):
        table.setRowCount(0)
        for task in tasks:
            r = table.rowCount(); table.insertRow(r)
            deadline = "Без срока"
            if task.deadline:
                try: deadline = date.fromisoformat(task.deadline).strftime("%d.%m.%Y")
                except ValueError: deadline = task.deadline
            if task.is_overdue: deadline = "⚠ " + deadline
            values = [task.title or "Без названия", self.categories.get_name(task.category_id), self.priority_text(task.priority), deadline, task.status]
            if include_id: values.append(task.id)
            for c, val in enumerate(values):
                item = QTableWidgetItem(str(val)); item.setData(Qt.UserRole, task.id)
                if c == 0:
                    item.setFont(QFont("Segoe UI", 10, QFont.DemiBold))
                    if task.description: item.setToolTip(task.description)
                if c == 2:
                    item.setForeground(QColor({1: "#8D8790", 2: BLUE, 3: "#8B72B4", 4: ORANGE, 5: RED}.get(task.priority, TEXT)))
                if c == 3 and task.is_overdue: item.setForeground(QColor(RED))
                if c == 4:
                    item.setForeground(QColor(self.status_color(task.status)))
                    item.setFont(QFont("Segoe UI", 9, QFont.DemiBold))
                table.setItem(r, c, item)

    def refresh_tasks_table(self):
        if not hasattr(self, "tasks_table"): return
        tasks = self.tasks.all()
        q = self.search.text().casefold() if hasattr(self, "search") else ""
        status = self.status_filter.currentText() if hasattr(self, "status_filter") else "Все статусы"
        cat = self.category_filter.currentData() if hasattr(self, "category_filter") else ""
        tasks = [t for t in tasks if (not q or q in t.title.casefold() or q in t.description.casefold())
                 and (status == "Все статусы" or t.status == status) and (not cat or t.category_id == cat)]
        tasks.sort(key=lambda t: (t.status == "Выполнена", t.deadline or "9999-99-99", -t.priority))
        self.fill_table(self.tasks_table, tasks)

    def refresh_all(self):
        all_tasks = self.tasks.all()
        done = sum(t.status == "Выполнена" for t in all_tasks)
        active = sum(t.status == "В процессе" for t in all_tasks)
        late = len(self.tasks.overdue())
        self.metric_total.setText(str(len(all_tasks))); self.metric_active.setText(str(active))
        self.metric_done.setText(str(done)); self.metric_late.setText(str(late))
        upcoming = sorted([t for t in all_tasks if t.status != "Выполнена"], key=lambda t: t.deadline or "9999-99-99")[:8]
        self.fill_table(self.upcoming_table, upcoming, False)
        self.category_filter.blockSignals(True); current = self.category_filter.currentData()
        self.category_filter.clear(); self.category_filter.addItem("Все категории", "")
        for c in self.categories.all(): self.category_filter.addItem(c["name"], c["id"])
        idx = self.category_filter.findData(current)
        if idx >= 0: self.category_filter.setCurrentIndex(idx)
        self.category_filter.blockSignals(False)
        self.refresh_tasks_table(); self.refresh_calendar_list(); self.refresh_analytics()

    def refresh_calendar_list(self):
        if not hasattr(self, "calendar"): return
        selected = self.calendar.selectedDate()
        d = selected.toString("yyyy-MM-dd")
        tasks = [t for t in self.tasks.all() if t.deadline == d]
        self.calendar_day_title.setText("Задачи на " + selected.toString("dd.MM.yyyy"))
        self.calendar_day_subtitle.setText(f"{len(tasks)} задач(и) на выбранную дату")
        self.calendar_list.setRowCount(0)
        for t in tasks:
            r = self.calendar_list.rowCount(); self.calendar_list.insertRow(r)
            for c, val in enumerate([t.title, self.priority_text(t.priority), t.status]):
                item = QTableWidgetItem(val)
                if c == 2: item.setForeground(QColor(self.status_color(t.status)))
                self.calendar_list.setItem(r, c, item)
        self.calendar_empty.setVisible(not tasks)
        # Mark dates that contain tasks. Reset the calendar formatting first.
        default_format = QTextCharFormat()
        self.calendar.setDateTextFormat(QDate(), default_format)
        marked = QTextCharFormat(); marked.setForeground(QColor(PINK_DARK)); marked.setFontWeight(QFont.Bold)
        for task in self.tasks.all():
            if task.deadline:
                qd = QDate.fromString(task.deadline, "yyyy-MM-dd")
                if qd.isValid(): self.calendar.setDateTextFormat(qd, marked)

    def refresh_analytics(self):
        if not hasattr(self, "analytics_summary"): return
        tasks = self.tasks.all(); total = len(tasks); done = sum(t.status == "Выполнена" for t in tasks)
        open_count = total - done; overdue = sum(t.is_overdue for t in tasks)
        percent = round(done * 100 / total) if total else 0
        self.analytics_total.setText(str(total)); self.analytics_done.setText(str(done))
        self.analytics_open.setText(str(open_count)); self.analytics_overdue.setText(str(overdue))
        self.analytics_summary.setText(f"Общий прогресс: {percent}%")
        self.progress_label.setText(f"{done} из {total} выполнено")
        self.progress.setValue(percent)
        for status, (bar, count_label) in self.status_bars.items():
            count = sum(t.status == status for t in tasks)
            bar.setValue(round(count * 100 / total) if total else 0); count_label.setText(str(count))
        cats = self.categories.all(); self.category_stats.setRowCount(0)
        for c in cats:
            group = [t for t in tasks if t.category_id == c["id"]]
            if not group: continue
            completed = sum(t.status == "Выполнена" for t in group)
            pct = round(completed * 100 / len(group))
            r = self.category_stats.rowCount(); self.category_stats.insertRow(r)
            for col, val in enumerate([c["name"], str(len(group)), str(completed), f"{pct}%"]):
                self.category_stats.setItem(r, col, QTableWidgetItem(val))
        if not self.category_stats.rowCount():
            self.category_stats.setRowCount(1)
            item = QTableWidgetItem("Пока нет задач по категориям — добавьте первую задачу")
            item.setForeground(QColor(MUTED)); self.category_stats.setItem(0, 0, item)
            self.category_stats.setSpan(0, 0, 1, 4)


def main():
    app = QApplication(sys.argv)
    app.setOrganizationName("TaskFlow")
    app.setApplicationName("TaskFlow Sakura")
    app.setWindowIcon(QIcon(str(ASSET_DIR / "taskflow_sakura.ico")))
    app.setStyle("Fusion")
    app.setStyleSheet(STYLESHEET)
    window = MainWindow(); window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

