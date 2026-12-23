"""Optional simulated serving windows; not official restaurant hours."""
import os,json,re
from pathlib import Path
from datetime import datetime,timedelta,timezone
IST=timezone(timedelta(hours=5,minutes=30))
MEALS=json.loads((Path(__file__).parent/'data/meal_schedule.json').read_text())
WINDOWS={'Breakfast':(360,660),'Lunch':(660,930),'Evening snacks':(930,1110),'Dinner':(1110,1380),'Late night':(1380,360)}
def enabled(): return os.getenv('SIMULATED_MEAL_HOURS','0')=='1'
def availability(d,now=None):
    now=(now or datetime.now(IST)).astimezone(IST)
    name=re.sub(r'\s*\((Regular|Large|Special|Combo)\)\s*$','',d['name'],flags=re.I).strip().lower()
    periods=[k for k,v in MEALS.items() if name in v]
    minute=now.hour*60+now.minute
    def inside(a,b): return a<=minute<b if a<b else minute>=a or minute<b
    active=not periods or any(inside(*WINDOWS[k]) for k in periods)
    def fmt(n): return f'{n//60:02d}:{n%60:02d}'
    windows=[f'{k} {fmt(WINDOWS[k][0])}–{fmt(WINDOWS[k][1])} IST' for k in periods]
    starts=[(now.replace(hour=WINDOWS[k][0]//60,minute=WINDOWS[k][0]%60,second=0,microsecond=0)) for k in periods]
    upcoming=min((x if x>now else x+timedelta(days=1) for x in starts),default=None)
    next_label=None if active or not enabled() or upcoming is None else 'Available '+('today' if upcoming.date()==now.date() else 'tomorrow')+' at '+upcoming.strftime('%I:%M %p').lstrip('0')+' IST'
    return {'next_availability':next_label,'next_at':upcoming.isoformat() if next_label else None,'available':active or not enabled(),'simulated_hours':enabled(),'serving_windows':windows,'meal_periods':periods}
def orderable(d): return availability(d)['available']
def describe(d): return dict(d,**availability(d))

def requested_period_notice(message,now=None):
    if not enabled(): return None
    match=re.fullmatch(r'\s*(?:order|find|show me|i want|i need)\s+(?:a\s+)?(breakfast|lunch|dinner|evening snacks|late night)(?:\s+(?:now|please))?[.!]?\s*',message,re.I)
    if not match:return None
    period=next(k for k in WINDOWS if k.lower()==match[1].lower())
    now=(now or datetime.now(IST)).astimezone(IST); minute=now.hour*60+now.minute
    a,b=WINDOWS[period]; active=a<=minute<b if a<b else minute>=a or minute<b
    if active:return None
    day='today' if minute<a else 'tomorrow'
    return f'{period} service is outside its simulated serving window. It next starts {day} at {a//60:02d}:{a%60:02d} IST. Would you like to find meals available now? Your cart is unchanged.'
