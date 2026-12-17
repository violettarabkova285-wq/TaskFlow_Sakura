from dataclasses import dataclass, asdict
from datetime import date, datetime
import uuid

@dataclass
class Task:
    id: str
    title: str
    description: str = ''
    category_id: str | None = None
    priority: int = 3
    status: str = 'Новая'
    created_at: str = ''
    deadline: str | None = None
    complexity: int = 3
    hours_remaining: float = 1.0

    @classmethod
    def create(cls, title, description='', category_id='general', priority=3, deadline=None, complexity=3, hours_remaining=1.0):
        return cls(uuid.uuid4().hex[:10], title.strip(), description.strip(), category_id,
                   max(1, min(5, int(priority))), 'Новая',
                   datetime.now().isoformat(timespec='seconds'), deadline or None,
                   max(1, min(5, int(complexity))), max(0.0, float(hours_remaining)))

    @classmethod
    def from_dict(cls, d):
        fields = cls.__dataclass_fields__
        data = {k: d.get(k) for k in fields}
        data['priority'] = max(1, min(5, int(data.get('priority') or 3)))
        data['status'] = data.get('status') or 'Новая'
        data['created_at'] = data.get('created_at') or datetime.now().isoformat(timespec='seconds')
        data['complexity'] = max(1, min(5, int(data.get('complexity') or 3)))
        data['hours_remaining'] = max(0.0, float(data.get('hours_remaining') if data.get('hours_remaining') is not None else 1.0))
        return cls(**data)

    def to_dict(self): return asdict(self)

    @property
    def is_overdue(self):
        if not self.deadline or self.status == 'Выполнена': return False
        try: return date.fromisoformat(self.deadline) < date.today()
        except ValueError: return False

    @property
    def days_left(self):
        if not self.deadline: return 365
        try: return (date.fromisoformat(self.deadline) - date.today()).days
        except ValueError: return 365
