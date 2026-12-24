"""Read-only person-specific allocation, with account restrictions always enforced."""
from math import isfinite
import re
from collections import Counter
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from safety import allowed


def base_name(name):
    return re.sub(r'\s*\((regular|large|special|combo)\)\s*$', '', name.casefold()).strip()


def preference_score(preference, name):
    pref=base_name(preference); actual=base_name(name)
    if not pref: return 1.0
    if pref == actual or re.search(r'\b'+re.escape(pref)+r'\b',actual): return 1.0
    shared=set(pref.split()) & set(actual.split()) & {'biryani','khichdi','dosa','idli','noodles','rice','paneer','vada','chaat','curry','paratha'}
    return 0.25 if shared else 0.0


def diagnose(result, profile, people, budget, max_eta):
    output=[]
    for i,p in enumerate(people):
        pref=p.get('preference','').strip()
        if not pref: continue
        counts=Counter(); upcoming=[]
        for r in result.get('restaurants',[]):
            if r.get('city','').casefold()!=profile['city'].casefold(): continue
            for d in r.get('matches',[]):
                if preference_score(pref,d['name'])!=1: continue
                counts['catalogue']+=1
                if not allowed(d,profile) or not allowed(d,p): counts['diet_or_allergen']+=1
                elif not r.get('open'): counts['closed']+=1
                elif not d.get('available',True):
                    counts['serving_hours']+=1
                    if d.get('next_availability'): upcoming.append(d['next_availability'])
                elif d['price']>min(budget,p['budget']): counts['budget']+=1
                elif d['eta']>max_eta: counts['eta']+=1
                else: counts['eligible']+=1
        output.append(dict(person=p.get('name',f'Person {i+1}'),preference=pref,counts=dict(counts),upcoming=sorted(set(upcoming)),notice='Eligible individual matches may still conflict with the shared budget or single-restaurant rule.'))
    return output


def allocate(result, profile, people, budget, max_eta=60):
    if not 1 <= len(people) <= 30 or not isfinite(budget) or not 0 < budget <= profile['budget'] or not 1 <= max_eta <= 1440:
        raise ValueError('Invalid group limits')
    for p in people:
        if p['diet'] not in ('veg','jain','eggetarian','nonveg') or not isinstance(p['allergens'],list) or not all(isinstance(a,str) for a in p['allergens']) or not isfinite(p['budget']) or p['budget'] <= 0:
            raise ValueError('Invalid individual restrictions')
    plans=[]
    for r in result.get('restaurants',[]):
        if not r.get('open') or r.get('city','').casefold()!=profile['city'].casefold(): continue
        edges=[]
        for i,p in enumerate(people):
            for d in r.get('matches',[]):
                if not d.get('available',True) or d.get('restaurant_id')!=r['id'] or not allowed(d,profile) or not allowed(d,p): continue
                price=d['price']; eta=d['eta']
                if not isfinite(price) or not 0<price<=min(budget,p['budget']) or not 0<=eta<=max_eta: continue
                preference=p.get('preference','').strip().casefold()
                score=preference_score(preference,d['name'])
                edges.append((i,d,round(price*100),score))
        n=len(edges)
        if not n or len({e[0] for e in edges})!=len(people): continue
        # Binary assignment variables, maximum ETA, minimum preference satisfaction.
        names=sorted({base_name(e[1]["name"]) for e in edges}); k=len(names)
        rows=[]; lower=[]; upper=[]
        def row(a,l,u): rows.append(np.pad(a,(0,k)) if len(a)==n+2 else a); lower.append(l); upper.append(u)
        for i in range(len(people)):
            mask=np.array([e[0]==i for e in edges],dtype=float)
            row(np.r_[mask,0,0],1,1)
            row(np.r_[mask*np.array([e[3] for e in edges]),0,-1],0,np.inf)
        costs=np.array([e[2] for e in edges]); scores=np.array([e[3] for e in edges]); ratings=np.array([max(0,min(5,float(e[1].get('rating',0)))) for e in edges])
        cap=round(budget*100)
        row(np.r_[costs,0,0],0,cap)
        for j,e in enumerate(edges):
            a=np.zeros(n+2); a[j]=e[1]['eta']; a[n]=-1; row(a,-np.inf,0)
        for j,name in enumerate(names):
            a=np.zeros(n+2+k); a[:n]=[e[1]["name"] and base_name(e[1]["name"])==name for e in edges]; a[n+2+j]=-1; row(a,0,np.inf)
        objectives={'Economical':np.r_[costs/cap,0,0], 'Fastest':np.r_[costs/cap*0.0001,1,0], 'Balanced':np.r_[0.04*costs/cap-2*scores-0.01*ratings/(5*len(people)),.02/max_eta,-.5]}
        for mode,c in objectives.items():
            c=np.r_[c,np.full(k,-.02/len(people) if mode=="Balanced" else 0)]
            sol=milp(c,integrality=np.r_[np.ones(n),0,0,np.ones(k)],bounds=Bounds(np.zeros(n+2+k),np.r_[np.ones(n),max_eta,1,np.ones(k)]),constraints=LinearConstraint(rows,lower,upper),options={'time_limit':0.5})
            if not sol.success or sol.x is None: continue
            selected=[e for e,x in zip(edges,sol.x) if x>.5]
            if sorted(e[0] for e in selected)!=list(range(len(people))) or sum(e[2] for e in selected)>cap: continue
            assignments=[{'person':people[i].get('name',f'Person {i+1}'),'dish':d,'preference_matched':bool(people[i].get('preference','').strip()) and s==1,'preference_score':s,'reason':'Diet, listed allergens, individual budget and delivery limit satisfied; '+('no preference specified' if not people[i].get('preference','').strip() else 'preference matched' if s==1 else 'related alternative' if s else 'preferred dish not matched')} for i,d,_,s in selected]
            batch={}
            for _,d,_,_ in selected: batch[d['id']]=batch.get(d['id'],0)+1
            total=sum(e[2] for e in selected)/100; eta=max(e[1]['eta'] for e in selected); satisfaction=sum(e[3] for e in selected)/len(people); fairness=min(e[3] for e in selected); rating=sum(float(e[1].get('rating',0)) for e in selected)/len(people)
            plans.append(dict(mode=mode,restaurant=r['name'],assignments=assignments,batch=[{'dish_id':k,'quantity':v} for k,v in batch.items()],total=total,eta=eta,satisfaction=satisfaction,fairness=fairness,rating=rating,distinct_dishes=len({base_name(e[1]["name"]) for e in selected})))
    out=[]
    for mode in ('Economical','Fastest','Balanced'):
        pool=[p for p in plans if p['mode']==mode]
        if pool:
            key={'Economical':lambda p:(p['total'],p['eta']), 'Fastest':lambda p:(p['eta'],p['total']), 'Balanced':lambda p:(-p['satisfaction'],-p['fairness'],-p['distinct_dishes'],p['total'],p['eta'])}[mode]
            out.append(min(pool,key=key))
    return out
