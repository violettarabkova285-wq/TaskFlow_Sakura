"""Optional native C++ priority engine loaded from the application bundle."""
import ctypes
import sys
from pathlib import Path


class CppPriorityEngine:
    def __init__(self):
        self.lib = None
        filename = 'taskflow_priority.dll' if sys.platform == 'win32' else 'libtaskflow_priority.so'
        candidates = []
        if getattr(sys, 'frozen', False):
            candidates.append(Path(sys._MEIPASS) / filename)
            candidates.append(Path(sys.executable).resolve().parent / filename)
        else:
            candidates.append(Path(__file__).resolve().parent.parent / filename)
        for path in candidates:
            if not path.is_file():
                continue
            try:
                library = ctypes.CDLL(str(path))
                function = library.taskflow_priority_score
                function.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_double]
                function.restype = ctypes.c_double
                self.lib = library
                break
            except (OSError, AttributeError):
                self.lib = None

    @property
    def available(self):
        return self.lib is not None

    def score(self, days_left, importance, complexity, hours_remaining):
        if not self.lib:
            raise RuntimeError('Модуль умной приоритизации недоступен в этой сборке.')
        return float(self.lib.taskflow_priority_score(
            int(days_left), int(importance), int(complexity), float(hours_remaining)
        ))

    def rank_tasks(self, tasks):
        return sorted(
            ((self.score(t.days_left, t.priority, t.complexity, t.hours_remaining), t) for t in tasks),
            key=lambda item: item[0], reverse=True
        )
