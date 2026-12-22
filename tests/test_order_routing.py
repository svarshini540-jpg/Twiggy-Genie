import asyncio
from order_planner import route_order

def run(message, result):
    calls=[]
    async def call(name,args):
        calls.append((name,args));return result
    reply=asyncio.run(route_order(message,{'budget':300,'diet':'nonveg'},call))
    return reply,calls

def test_bulk_budget():
    (reply,_),calls=run('Order 10 paneer biryanis for the office.',{'restaurants':[{'matches':[{'id':'D1','name':'Paneer Biryani','price':228,'eta':20}]}]})
    assert 'No eligible' in reply and calls==[('search_restaurants',{'dish_query':'paneer biryani'})]

def test_negative_no_calls():
    (reply,_),calls=run('Do not order 10 paneer biryanis.',{})
    assert 'unchanged' in reply and not calls

def test_restaurant_error():
    (reply,_),calls=run('Order from Spice House 7, whatever they recommend.',{'error':'Restaurant not found'})
    assert 'Restaurant not found' in reply and calls==[('get_menu',{'restaurant_id':'spice house 7'})]

def test_quantity_options():
    (reply,_),calls=run('Chicken biryani for two.',{'restaurants':[{'matches':[{'id':'D2','name':'Chicken Biryani','price':100,'eta':20}]}]})
    assert '₹200' in reply and len(calls)==1

def test_unhandled():
    reply,calls=run('Show my cart.',{})
    assert reply is None and not calls
