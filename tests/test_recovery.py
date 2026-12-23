from recovery import diagnose
from order_planner import options

def test_budget():
 p=dict(city='Chennai',budget=100,diet='veg',allergens=[])
 r={'R':dict(city='Chennai',open=True,rating=4,cuisine='Biryani')}
 d=dict(name='Paneer Biryani',restaurant_id='R',price=200,diet='veg',allergens=[],spice='mild')
 assert '₹200' in diagnose(p,r,[d],lambda d,p:20,{})
 assert '₹200' not in diagnose(dict(p,allergens=['milk']),r,[dict(d,allergens=['milk'])],lambda d,p:20,{})

def test_unavailable_menu_item():
 assert options({'items':[dict(id='D1',price=100,eta=20,available=False)]},'restaurant',1,500)==[]
