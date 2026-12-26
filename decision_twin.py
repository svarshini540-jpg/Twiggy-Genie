from decision_explainer import explain_decision
"""Read-only catalogue optimization. No transaction or LLM authority."""
import re
from safety import allowed
from savings import comparisons
from temporal import availability
from datetime import datetime, timezone

def frontier(rows, keys):
    # Deduplicate objective vectors, preserving deterministic representative.
    unique={}
    for row in rows:
        unique.setdefault(tuple(row[k] for k in keys),row)
    pairs=list(unique.items())
    return [r for v,r in pairs if not any(all(a<=b for a,b in zip(w,v)) and w!=v for w,_ in pairs)]

def diverse(rows, limit=5):
    """Prefer distinct base dishes, then distinct restaurants; never change eligibility."""
    chosen=[]; names=set(); restaurants=set()
    pending=list(rows)
    while pending and len(chosen)<limit:
        def name(r): return re.sub(r'\s*\((regular|large|special|combo)\)\s*$', '', r['name'], flags=re.I).strip().casefold()
        i=min(range(len(pending)),key=lambda i:(name(pending[i]) in names,pending[i]['restaurant_id'] in restaurants,i))
        row=pending.pop(i)
        if name(row) in names: break
        chosen.append(row); names.add(name(row)); restaurants.add(row['restaurant_id'])
    return chosen

def simulate(profile, restaurants, dishes, eta, budget, minutes, query='', cart_total=0, requested_diet=None, now=None):
    cap=max(0,profile['budget']-cart_total)
    budget=min(budget,cap)
    now=now or datetime.now(timezone.utc)
    counts=dict(city=0,query=0,safety=0,closed=0,temporal=0,hard_budget=0,flexible=0)
    candidates=[]; future=[]; substitutes=[]
    for d in dishes:
        r=restaurants[d['restaurant_id']]
        if r['city'].casefold()!=profile['city'].casefold(): counts['city']+=1;continue
        matches=query.casefold() in d['name'].casefold()
        if not matches: counts['query']+=1
        if not allowed(d,profile) or (requested_diet and not allowed(d,dict(profile,diet=requested_diet))): counts['safety']+=int(matches);continue
        if not r['open']: counts['closed']+=int(matches);continue
        av=availability(d,now)
        if matches and not av['available']: counts['temporal']+=1
        if d['price']>cap:
            if matches and av['available']: counts['hard_budget']+=1
            continue
        row=dict(id=d['id'],name=d['name'],restaurant=r['name'],restaurant_id=r['id'],price=d['price'],eta=eta(d,profile),rating=r['rating'],rating_loss=5-r['rating'],diet=d['diet'],allergens=d['allergens'])
        row.update(extra_budget=max(0,row['price']-budget),extra_minutes=max(0,row['eta']-minutes))
        if not av['available']:
            if matches and av['next_at']:
                row.update(next_at=av['next_at'],next_availability=av['next_availability'],wait_minutes=max(0, __import__('math').ceil((datetime.fromisoformat(av['next_at'])-now).total_seconds()/60)))
                future.append(row)
            continue
        if matches: candidates.append(row)
        elif query and not row['extra_budget'] and not row['extra_minutes']:
            # Transparent lexical overlap, not a learned semantic model.
            row['similarity']=len(set(query.lower().split()) & set(d['name'].lower().split()))
            substitutes.append(row)
    feasible=[r for r in candidates if not r['extra_budget'] and not r['extra_minutes']]
    counts['flexible']=len(candidates)-len(feasible)
    pareto=sorted(frontier(feasible,['price','eta','rating_loss']),key=lambda r:(r['price'],r['eta'],r['id']))
    alternatives=sorted(frontier(candidates,['extra_budget','extra_minutes']),key=lambda r:(r['extra_budget'],r['extra_minutes'])) if not feasible else []
    result = dict(savings=comparisons(feasible),future_options=sorted(frontier(future,['wait_minutes','extra_budget','extra_minutes']),key=lambda r:(r['wait_minutes'],r['extra_budget'],r['extra_minutes']))[:8] if not feasible else [],substitutes=diverse(sorted(substitutes,key=lambda r:(-r['similarity'],r['price'],r['eta'],r['id']))) if not feasible else [],discovery=diverse(sorted(feasible,key=lambda r:(r['price'],r['eta'],r['rating_loss'],r['id'])),6),as_of=now.isoformat(),budget=budget,hard_cap=cap,minutes=minutes,feasible_count=len(feasible),frontier_count=len(pareto),frontier=pareto,alternatives=alternatives,excluded=counts,cart_total=cart_total,mode='read-only single meal simulation',cart_note='Existing cart is not modified; restaurant compatibility is rechecked at checkout.')

    result["explanation"] = explain_decision(result)
    return result
