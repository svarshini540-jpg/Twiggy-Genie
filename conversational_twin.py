"""Strict, read-only conversational simulation grammar; never interprets consent."""
import re

def parse(message):
    s=' '.join(message.lower().strip().rstrip('.!?').split())
    m=re.fullmatch(r'(?:compare|simulate|find|recommend) (?:(vegetarian|veg|jain|eggetarian) )?(food|meals?|biryani|paneer biryani) under (?:₹|rs\.?\s*)?(\d{1,6}) (?:and )?within (\d{1,4}) (?:minutes|mins)',s)
    if not m: return None
    diet,query,budget,minutes=m.groups()
    if not 0<int(budget)<=100000 or not 0<int(minutes)<=1440: return None
    return dict(budget=int(budget),minutes=int(minutes),query='' if query in ('food','meal','meals') else query,diet='veg' if diet=='vegetarian' else diet)
