from recovery import diagnose
from person_optimizer import allocate

def test_recovery_alternative_preserves_allergy_and_quantity():
 p=dict(city='Chennai',budget=500,diet='veg',allergens=['peanut'])
 r={'R':dict(city='Chennai',open=True,rating=4,cuisine='Indian',name='Test')}
 base=dict(restaurant_id='R',diet='veg',allergens=[],spice='mild')
 ds=[dict(base,name='Paneer Biryani',price=300),dict(base,name='Rice',price=200),dict(base,name='Unsafe',price=10,allergens=['peanuts'])]
 text=diagnose(p,r,ds,lambda d,p:20,{'dish_query':'biryani'},quantity=2)
 assert '₹600' in text and '₹400' in text and 'Rice' in text and 'Unsafe' not in text

def test_balanced_diversity_and_blank_preference():
 p=dict(city='Chennai',budget=500,diet='veg',allergens=[])
 ds=[dict(id=i,name=i,restaurant_id='R',diet='veg',allergens=[],price=100,eta=20,rating=4) for i in ['Rice','Dosa']]
 result={'restaurants':[dict(id='R',name='Test',city='Chennai',open=True,matches=ds)]}
 guests=[dict(p,name=str(i),preference='') for i in range(2)]
 plan=allocate(result,p,guests,500)[-1]
 assert plan['distinct_dishes']==2
 assert all(not a['preference_matched'] and 'no preference specified' in a['reason'] for a in plan['assignments'])
