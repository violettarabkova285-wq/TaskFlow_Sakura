from collections import Counter
class Statistics:
    def __init__(self,tasks): self.tasks=tasks
    def calculate(self):
        items=self.tasks.all(); statuses=Counter(t.status for t in items); priorities=Counter(t.priority for t in items)
        done=statuses.get('Выполнена',0); total=len(items)
        return {'total':total,'completed':done,'active':total-done,'overdue':sum(t.is_overdue for t in items),
                'completion_rate':round(done*100/total,1) if total else 0.0,'statuses':statuses,'priorities':priorities}
