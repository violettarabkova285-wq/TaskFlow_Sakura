class SearchEngine:
    def __init__(self,tasks): self.tasks=tasks
    def search(self,query='',status=None,category_id=None,min_priority=None,overdue_only=False,sort_by='deadline'):
        q=query.casefold().strip(); out=[]
        for t in self.tasks.all():
            if q and q not in t.title.casefold() and q not in t.description.casefold(): continue
            if status and t.status!=status: continue
            if category_id and t.category_id!=category_id: continue
            if min_priority and t.priority<min_priority: continue
            if overdue_only and not t.is_overdue: continue
            out.append(t)
        keys={'priority':lambda t:(-t.priority,t.deadline or '9999'),'title':lambda t:t.title.casefold(),
              'created':lambda t:t.created_at,'deadline':lambda t:(t.deadline or '9999',-t.priority)}
        return sorted(out,key=keys.get(sort_by,keys['deadline']))
