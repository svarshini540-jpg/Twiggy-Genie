import asyncio
from recovery import diagnose
from order_planner import route_order
from catalogue_categories import is_dessert
from hybrid import discovery
from constraint_engine import extract
P=dict(city='Pune',budget=500,diet='nonveg',allergens=[])
R={'A':dict(city='Pune',open=True,rating=4,cuisine='Indian',name='Spice Kitchen 1'),'B':dict(city='Delhi',open=True,rating=4,cuisine='Indian',name='Cafe')}
def dish(name,restaurant='A',price=100,allergens=()):
 return dict(name=name,restaurant_id=restaurant,price=price,diet='veg',allergens=list(allergens),spice='mild')
def test_geography_and_relevance():
 text=diagnose(P,R,[dish('Chicken Biryani','B'),dish('Chicken Roll'),dish('Vada Pav',price=10)],lambda d,p:20,{'dish_query':'chicken biryani'},quantity=2)
 assert 'Pune' in text and 'other cities' in text and 'Chicken Roll' in text and 'Vada Pav' not in text

def test_dessert_no_unrelated_alternative():
 text=diagnose(P,R,[dish('Gulab Jamun','B'),dish('Vada Pav')],lambda d,p:20,{'category':'dessert'})
 assert 'dessert' in text and 'Vada Pav' not in text

def test_request_allergen_exclusion():
 text=diagnose(P,R,[dish('Rice',allergens=['groundnut']),dish('Dosa')],lambda d,p:20,{'dish_query':'biryani','exclude_allergens':['peanut']})
 assert 'Dosa' in text and 'Rice' not in text

def test_restaurant_resolution_read_only():
 async def call(name,args):
  assert name=='get_menu'
  return {'error':'Restaurant not found or ambiguous in your city'}
 state={}
 reply,events=asyncio.run(route_order('order from Spice House 7, whatever they recommend',P,call,state,lambda args,q:diagnose(P,R,[],lambda d,p:20,args,quantity=q)))
 assert 'Spice Kitchen 1' in reply and 'offer' not in state and len(events)==1

def test_dessert_routes():
 assert is_dessert('Chocolate Brownie (Combo)') and not is_dessert('Vada Pav')
 assert discovery('a dessert under 150')['category']=='dessert'
 assert extract('a dessert under 150',P)['category']=='dessert'
