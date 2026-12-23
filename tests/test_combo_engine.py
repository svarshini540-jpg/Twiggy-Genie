from combo_engine import enrich
from safety import allowed
from seed import generate

def test_combo_coverage():
    r,d=generate()
    assert len(r)==120 and len(d)==3000
    assert all(x.get('combo_components') for x in d if x['name'].endswith(' (Combo)'))

def test_component_allergy():
    d=enrich(dict(name='Paneer Biryani (Combo)',diet='veg',jain=False,allergens=['peanut']))
    assert {'peanut','milk','wheat'}<=set(d['allergens'])
    assert not allowed(d,dict(diet='veg',allergens=['milk']))

def test_regular_unchanged():
    d=dict(name='Paneer Biryani',allergens=[])
    assert enrich(d)==d
