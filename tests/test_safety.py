import pytest
from safety import allowed
@pytest.mark.parametrize('allergen',['peanut','peanuts','groundnut','groundnuts','arachis'])
def test_alias(allergen):
 assert not allowed({'diet':'veg','jain':True,'allergens':['peanuts']},{'diet':'veg','allergens':[allergen]})
@pytest.mark.parametrize('diet,actual,jain,expected',[(d,a,j,(d=='nonveg' or d=='veg' and a=='veg' or d=='eggetarian' and a!='nonveg' or d=='jain' and a=='veg' and j)) for d in ['veg','nonveg','eggetarian','jain'] for a in ['veg','nonveg','eggetarian'] for j in [True,False]])
def test_diet(diet,actual,jain,expected):
 assert allowed({'diet':actual,'jain':jain,'allergens':[]},{'diet':diet,'allergens':[]})==expected
