import asyncio
from group_optimizer import optimize
from group_planner import group_plan
P={'diet':'veg','allergens':['peanut'],'budget':1000}
def dish(id,price,eta,allergens=[]):return dict(id=id,name='Rice',price=price,eta=eta,rating=4,diet='veg',allergens=allergens)
R={'restaurants':[{'name':'A','matches':[dish('D1',100,30),dish('D2',150,10),dish('D3',1,1,['peanut'])]}]}
def test_modes():
 p=optimize(R,P,5,800);assert len(p)==3;assert p[0]['total']==500;assert p[1]['eta']==10
 assert all(sum(d['quantity'] for d in x['items'])==5 and x['total']<=800 and all(d['id']!='D3' for d in x['items']) for x in p)
def test_infeasible():assert optimize(R,P,5,400)==[]
def test_eta():assert all(x['eta']<=15 for x in optimize(R,P,5,800,15))
def test_read_only():
 calls=[]
 async def call(name,args):calls.append(name);return R
 text,events=asyncio.run(group_plan('Plan vegetarian lunch for 5 people under 800',P,call));assert calls==['search_restaurants'];assert 'cart is unchanged' in text
