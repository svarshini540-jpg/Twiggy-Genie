from datetime import datetime
from temporal import IST
from decision_twin import simulate

def test_future_and_substitution(monkeypatch):
 monkeypatch.setenv('SIMULATED_MEAL_HOURS','1')
 p=dict(city='Chennai',budget=300,diet='veg',allergens=['peanuts'])
 r={'R':dict(city='Chennai',open=True,rating=4,name='Cafe',id='R')}
 d=dict(id='D1',name='Paneer Biryani',restaurant_id='R',price=200,diet='veg',allergens=[])
 ds=[d,dict(d,id='D2',allergens=['peanut']),dict(d,id='D3',price=350),dict(d,id='D4',name='Chilli Paneer')]
 result=simulate(p,r,ds,lambda d,p:25,250,30,'paneer biryani',now=datetime(2026,12,22,16,0,tzinfo=IST))
 assert result['feasible_count']==0
 assert [x['id'] for x in result['future_options']]==['D1']
 assert result['future_options'][0]['wait_minutes']==150
 assert [x['id'] for x in result['substitutes']]==['D4']
 assert sum(result['excluded'].values())==4

def test_diverse_discovery_and_substitutes(monkeypatch):
 from decision_twin import diverse
 rows=[dict(id='1',name='Chilli Paneer',restaurant_id='R'),dict(id='2',name='Chilli Paneer (Special)',restaurant_id='R'),dict(id='3',name='Medu Vada',restaurant_id='S')]
 assert [r['id'] for r in diverse(rows)]==['1','3']
