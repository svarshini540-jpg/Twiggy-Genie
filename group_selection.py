"""Validate explicit per-person selection against current catalogue, not client prices."""
from collections import Counter
from decimal import Decimal
from safety import allowed

def validate_selection(ids, people, profile, budget, minutes, dishes, restaurants, eta, orderable):
    if len(ids)!=len(people) or not 1<=len(ids)<=30: raise ValueError('Select one dish per guest')
    total=Decimal(0); rid=None
    for i,p in zip(ids,people):
        d=dishes.get(i)
        if not d: raise ValueError('Unknown dish')
        r=restaurants[d['restaurant_id']]
        if not r['open'] or r['city'].casefold()!=profile['city'].casefold() or not orderable(d) or not allowed(d,profile) or not allowed(d,p): raise ValueError('Guest or account restriction failed')
        if rid is not None and rid!=r['id']: raise ValueError('One restaurant required')
        rid=r['id']; price=Decimal(str(d['price']))
        if price>Decimal(str(p['budget'])) or eta(d,profile)>minutes: raise ValueError('Individual budget or ETA exceeded')
        total+=price
    if total>Decimal(str(min(budget,profile['budget']))): raise ValueError('Shared budget exceeded')
    return list(Counter(ids).items())
