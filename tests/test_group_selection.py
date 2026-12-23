import pytest
from group_selection import validate_selection
P=dict(city='Chennai',diet='veg',allergens=['peanut'],budget=500)
D={'D1':dict(id='D1',restaurant_id='R1',diet='veg',allergens=[],price=100,jain=True),'D2':dict(id='D2',restaurant_id='R1',diet='veg',allergens=['milk'],price=100)}
R={'R1':dict(id='R1',city='Chennai',open=True)}
def check(ids,people,budget=500,minutes=60,available=True):return validate_selection(ids,people,P,budget,minutes,D,R,lambda d,p:20,lambda d:available)
def test_valid():assert check(['D1','D1'],[P,P])==[('D1',2)]
def test_guest_allergen():
 with pytest.raises(ValueError):check(['D2'],[dict(P,allergens=['dairy'])])
def test_budget():
 with pytest.raises(ValueError):check(['D1','D1'],[P,P],150)
def test_eta():
 with pytest.raises(ValueError):check(['D1'],[P],minutes=10)
def test_unavailable():
 with pytest.raises(ValueError):check(['D1'],[P],available=False)
