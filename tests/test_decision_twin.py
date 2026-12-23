from decision_twin import simulate,frontier

def test_frontier():
 assert frontier([{'x':1,'y':2},{'x':2,'y':1},{'x':3,'y':3}],['x','y'])==[{'x':1,'y':2},{'x':2,'y':1}]

def test_constraints(monkeypatch):
 monkeypatch.setenv('SIMULATED_MEAL_HOURS','0')
 p={'city':'Chennai','budget':300,'diet':'veg','allergens':['peanuts']}
 r={'R':{'city':'Chennai','open':True,'rating':4,'name':'Cafe','id':'R'}}
 d=dict(id='D1',name='Rice',restaurant_id='R',price=200,diet='veg',allergens=[])
 result=simulate(p,r,[d,dict(d,id='D2',allergens=['peanut']),dict(d,id='D3',price=350)],lambda d,p:25,150,20)
 assert result['feasible_count']==0 and len(result['alternatives'])==1
 assert result['alternatives'][0]['extra_budget']==50 and result['alternatives'][0]['extra_minutes']==5
 assert result['excluded']['safety']==1 and result['excluded']['hard_budget']==1
 assert not simulate(p,r,[d],lambda d,p:25,300,30,cart_total=150)['frontier']
