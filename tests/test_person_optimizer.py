from person_optimizer import allocate
P=dict(diet='nonveg',allergens=['peanut'],budget=500,city='Chennai')
def dish(id,diet,price,allergens=(),jain=False):
 return dict(id=id,name=id,diet=diet,price=price,allergens=list(allergens),jain=jain,eta=20,rating=4,restaurant_id='R1')
R={'restaurants':[dict(id='R1',name='Test',city='Chennai',open=True,matches=[dish('veg','veg',100,jain=True),dish('chicken','nonveg',150),dish('unsafe','veg',10,['peanuts'])])]}
A=dict(name='A',diet='jain',allergens=[],budget=150,preference='veg')
B=dict(name='B',diet='nonveg',allergens=[],budget=200,preference='chicken')
def test_individual():
 plans=allocate(R,P,[A,B],300); assert len(plans)==3
 for p in plans:
  assert p['assignments'][0]['dish']['id']=='veg'; assert p['total']<=300; assert all(x['dish']['id']!='unsafe' for x in p['assignments'])
 assert plans[-1]['satisfaction']==1

def test_impossible(): assert allocate(R,P,[A,B],100)==[]
def test_account_diet():
 plans=allocate(R,dict(P,diet='veg'),[A,B],300); assert all(x['dish']['diet']=='veg' for p in plans for x in p['assignments'])

def test_preference_first():
 r={'restaurants':[dict(R['restaurants'][0],matches=[dish('cheap','veg',10,jain=True),dish('veg','veg',140,jain=True),dish('chicken','nonveg',150)])]}
 assert allocate(r,P,[A,B],300)[-1]['satisfaction']==1

def test_unavailable_and_diagnostics():
 from person_optimizer import diagnose
 r={'restaurants':[dict(R['restaurants'][0],matches=[dict(dish('veg','veg',100,jain=True),available=False,next_availability='Tomorrow'),dish('other','veg',100,jain=True)])]}
 assert all(a['dish']['id']!='veg' for p in allocate(r,P,[A],300) for a in p['assignments'])
 assert diagnose(r,P,[A],300,60)[0]['counts']['serving_hours']==1

def test_related():
 from person_optimizer import preference_score
 assert preference_score('Paneer Biryani','Veg Dum Biryani (Large)')==.25
 assert preference_score('Paneer Biryani','Paneer Biryani (Large)')==1
 assert preference_score('Paneer Biryani','Sprouts Chaat')==0
