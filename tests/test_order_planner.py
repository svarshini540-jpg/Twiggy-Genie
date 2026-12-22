from order_planner import parse_order,options

def test_bulk():
    assert parse_order('order 10 paneer biryanis for the office')==('dish','paneer biryani',10)
def test_pair():
    assert parse_order('chicken biryani for two')==('dish','chicken biryani',2)
def test_restaurant():
    assert parse_order('order from Spice House 7, whatever they recommend')==('restaurant','spice house 7',1)
def test_negation():
    assert parse_order('do not order 10 paneer biryanis') is None
def test_budget():
    d={'id':'D1','price':250,'eta':20}
    assert options({'items':[d]},'restaurant',2,400)==[]
    assert options({'items':[d]},'restaurant',2,500)==[d]
