import asyncio
from alternative_planner import alternatives

P={'diet':'veg','allergens':['egg'],'budget':300}
def dish(id, allergens, price=100):
    return {'id':id,'name':'Veg Fried Rice','diet':'veg','allergens':allergens,'price':price,'eta':20}
def test_filter_and_read_only():
    async def call(name,args):
        assert name=='search_restaurants' and args['exclude_allergens']==['egg']
        return {'restaurants':[{'name':'Test','matches':[dish('D1',['egg']),dish('D2',[]),dish('D3',[],301)]}]}
    _,items,events=asyncio.run(alternatives('egg fried rice please',P,call))
    assert [d['id'] for d in items]==['D2'] and len(events)==1

def test_broaden_preserves_constraints():
    calls=[]
    async def call(name,args):
        calls.append(args)
        return {'restaurants':[]} if len(calls)==1 else {'restaurants':[{'name':'Test','matches':[dish('D2',[])]}]}
    _,items,_=asyncio.run(alternatives('egg fried rice please',P,call))
    assert items and calls[1]=={'max_price':300.0,'exclude_allergens':['egg']}

def test_unrelated():
    async def call(*args): raise AssertionError('unexpected call')
    assert asyncio.run(alternatives('yes',P,call)) is None

def test_error_no_broadening():
    async def call(*args): return {'error':'unavailable'}
    _,items,events=asyncio.run(alternatives('egg fried rice please',P,call))
    assert not items and len(events)==1
