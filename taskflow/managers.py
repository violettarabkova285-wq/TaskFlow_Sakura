import uuid
from .models import Task

class TaskManager:
    def __init__(self, storage): self.storage=storage; self.tasks=[Task.from_dict(x) for x in storage.read('tasks')]
    def _save(self): self.storage.write('tasks',[t.to_dict() for t in self.tasks])
    def all(self): return list(self.tasks)
    def get(self, tid): return next((t for t in self.tasks if t.id==tid),None)
    def add(self, task): self.tasks.append(task); self._save(); return task
    def update(self, tid, **changes):
        t=self.get(tid)
        if not t: return False
        for k,v in changes.items():
            if k in ('title','description','category_id','priority','status','deadline','complexity','hours_remaining'): setattr(t,k,v)
        t.priority=max(1,min(5,int(t.priority))); self._save(); return True
    def delete(self, tid):
        n=len(self.tasks); self.tasks=[t for t in self.tasks if t.id!=tid]
        if len(self.tasks)==n: return False
        self._save(); return True
    def overdue(self): return [t for t in self.tasks if t.is_overdue]
    def set_status(self, tid, status): return self.update(tid,status=status)

class CategoryManager:
    def __init__(self, storage, tasks): self.storage=storage; self.tasks=tasks; self.categories=storage.read('categories')
    def all(self): return list(self.categories)
    def get_name(self, cid): return next((c['name'] for c in self.categories if c['id']==cid),'Без категории')
    def add(self,name):
        name=name.strip()
        if not name or any(c['name'].casefold()==name.casefold() for c in self.categories): return False
        self.categories.append({'id':uuid.uuid4().hex[:8],'name':name}); self.storage.write('categories',self.categories); return True
    def delete(self,cid):
        if cid=='general' or not any(c['id']==cid for c in self.categories): return False
        self.categories=[c for c in self.categories if c['id']!=cid]
        for t in self.tasks.all():
            if t.category_id==cid: self.tasks.update(t.id,category_id='general')
        self.storage.write('categories',self.categories); return True
