from decimal import Decimal

def validate_batch(batch,p,dishes,restaurants,safe):
    if not isinstance(batch,list) or not 1<=len(batch)<=30:return [],'Invalid group items'
    items=[]; seen=set(); rid=None; total=Decimal(0)
    for item in batch:
        if not isinstance(item,dict):return [],'Invalid group item'
        i=item.get('dish_id'); q=item.get('quantity')
        if not isinstance(i,str) or type(q) is not int or not 1<=q<=30 or i in seen or i not in dishes:return [],'Invalid group item'
        d=dishes[i]; r=restaurants[d['restaurant_id']]
        if not safe(d,p) or not r['open'] or r['city'].lower()!=p['city'].lower():return [],'Group restriction failed'
        if rid is not None and rid!=d['restaurant_id']:return [],'Group must use one restaurant'
        rid=d['restaurant_id'];seen.add(i);items.append((i,q));total+=Decimal(str(d['price']))*q
    if sum(q for _,q in items)>30 or total>Decimal(str(p['budget'])):return [],'Group budget or serving limit exceeded'
    return items,None
