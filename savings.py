"""Comparable catalogue prices, not discounts or historical savings."""
import re

def comparisons(rows, limit=3):
    groups={}
    for r in rows:
        # Exact named variant and dietary/allergen signature, not inferred portions.
        key=(' '.join(r['name'].casefold().split()),r['diet'],tuple(sorted(r['allergens'])))
        by=groups.setdefault(key,{})
        old=by.get(r['restaurant_id'])
        if old is None or (r['price'],r['eta'],r['id'])<(old['price'],old['eta'],old['id']): by[r['restaurant_id']]=r
    out=[]
    for by in groups.values():
        options=sorted(by.values(),key=lambda r:(r['price'],r['eta'],r['id']))
        if len(options)<2: continue
        low,high=options[0],options[-1]
        if high['price']>low['price']:
            out.append(dict(cheaper=low,comparison=high,difference=round(high['price']-low['price'],2)))
    return sorted(out,key=lambda r:(-r['difference'],r['cheaper']['id']))[:limit]
