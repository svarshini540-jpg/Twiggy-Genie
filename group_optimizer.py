"""Read-only integer meal allocation over the returned catalogue subset."""
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from safety import allowed

def optimize(result, profile, servings, budget, max_eta=999):
    if not 1 <= servings <= 30 or not 0 < budget <= profile['budget']: return []
    plans=[]
    for r in result.get('restaurants', []):
        ds=[d for d in r.get('matches',[]) if allowed(d,profile) and 0<d['price']<=budget and 0<=d['eta']<=max_eta]
        if not ds: continue
        n=len(ds); price=np.array([round(d['price']*100) for d in ds]); eta=np.array([d['eta'] for d in ds]); rating=np.array([d.get('rating',0) for d in ds]); cap=int(budget*100)
        # Last variable represents maximum selected ETA; binary indicators link selection to ETA.
        rows=[np.r_[np.ones(n),np.zeros(n+1)],np.r_[price,np.zeros(n+1)]]; lo=[servings,0]; hi=[servings,cap]
        for i in range(n):
            a=np.zeros(2*n+1);a[i]=1;a[n+i]=-servings;rows.append(a);lo.append(-np.inf);hi.append(0)
            a=np.zeros(2*n+1);a[n+i]=eta[i];a[-1]=-1;rows.append(a);lo.append(-np.inf);hi.append(0)
        bounds=Bounds(np.zeros(2*n+1),np.r_[np.full(n,servings),np.ones(n),max_eta]); cons=LinearConstraint(rows,lo,hi)
        for mode,c in [('Economical',np.r_[price,np.zeros(n+1)]),('Fastest',np.r_[price/max(cap,1)*0.001,np.zeros(n),1]),('Balanced',np.r_[price/max(cap,1)*0.45-rating/(5*servings)*0.25,np.zeros(n),0.30/max(max_eta if max_eta!=999 else 90,1)])]:
            sol=milp(c,integrality=np.r_[np.ones(2*n),0],bounds=bounds,constraints=cons,options={'time_limit':0.3})
            if not sol.success or sol.x is None: continue
            q=np.rint(sol.x[:n]).astype(int); total=int(price@q)
            if sum(q)!=servings or total>cap or any(q<0): continue
            items=[dict(d,quantity=int(k)) for d,k in zip(ds,q) if k]; t=max(d['eta'] for d in items); rat=float(rating@q/servings)
            plans.append(dict(mode=mode,restaurant=r['name'],items=items,total=total/100,eta=t,rating=rat))
    out=[]
    for mode in ('Economical','Fastest','Balanced'):
        pool=[p for p in plans if p['mode']==mode]
        if not pool: continue
        key={'Economical':lambda p:(p['total'],p['eta'],-p['rating']), 'Fastest':lambda p:(p['eta'],p['total'],-p['rating']), 'Balanced':lambda p:0.45*p['total']/budget+0.30*p['eta']/max(max_eta if max_eta!=999 else 90,1)-0.25*p['rating']/5}[mode]
        out.append(min(pool,key=key))
    return out
