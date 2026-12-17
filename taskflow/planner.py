from datetime import date, timedelta
import calendar

class Planner:
    def __init__(self,tasks): self.tasks=tasks
    def upcoming(self,days=7):
        end=date.today()+timedelta(days=days); result=[]
        for t in self.tasks.all():
            if t.deadline and t.status!='Выполнена':
                try:
                    d=date.fromisoformat(t.deadline)
                    if date.today()<=d<=end: result.append(t)
                except ValueError: pass
        return sorted(result,key=lambda t:(t.deadline,-t.priority))
    def month_calendar(self,year,month):
        by_day={}
        for t in self.tasks.all():
            if t.deadline:
                try:
                    d=date.fromisoformat(t.deadline)
                    if d.year==year and d.month==month: by_day.setdefault(d.day,[]).append(t)
                except ValueError: pass
        return calendar.Calendar(firstweekday=0).monthdayscalendar(year,month),by_day
