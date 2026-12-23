from savings import comparisons

def row(id,restaurant,price,name='Paneer Biryani',allergens=()):
    return dict(id=id,restaurant_id=restaurant,price=price,eta=30,name=name,diet='veg',allergens=list(allergens))

def test_cross_restaurant_difference():
    result=comparisons([row('1','A',200),row('2','B',250),row('3','A',220)])
    assert result[0]['difference']==50
    assert result[0]['cheaper']['id']=='1'

def test_no_mismatched_variants_or_allergens():
    assert comparisons([row('1','A',200),row('2','B',250,'Paneer Biryani (Large)'),row('3','C',300,allergens=('milk',))])==[]

def test_no_same_restaurant_or_equal_price():
    assert comparisons([row('1','A',200),row('2','A',250)])==[]
    assert comparisons([row('1','A',200),row('2','B',200)])==[]
