import asyncio
from order_planner import route_order

def test_selection_context():
    async def scenario():
        state={}; calls=[]
        async def call(name,args):
            calls.append((name,args))
            if name=='search_restaurants': return {'restaurants':[{'matches':[{'id':'D1234','name':'Chicken Biryani','price':100,'eta':20}]}]}
            return {'total':200}
        p={'budget':300,'diet':'nonveg'}
        await route_order('Chicken biryani for two',p,call,state)
        assert len(calls)==1
        await route_order('Select D1234',p,call,{})
        assert len(calls)==1
        await route_order('Select D1234',p,call,state)
        assert calls[-1]==('add_to_cart',{'dish_id':'D1234','quantity':2})
        await route_order('Select D1234',p,call,state)
        assert len(calls)==2
        await route_order('Chicken biryani for two',p,call,state)
        await route_order('Do not order chicken',p,call,state)
        await route_order('Select D1234',p,call,state)
        assert len(calls)==3
    asyncio.run(scenario())

def test_diet_refusal():
    async def call(*args): raise AssertionError('unexpected tool call')
    reply,_=asyncio.run(route_order('Chicken biryani for two',{'diet':'veg','budget':300},call,{}))
    assert 'dietary profile' in reply
