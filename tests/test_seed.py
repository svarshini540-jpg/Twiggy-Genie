from seed import generate
def test_catalogue():
 r,d=generate();assert len(r)==120 and len(d)==3000;assert len({x['id'] for x in d})==3000;assert all(x['restaurant_id'] in {y['id'] for y in r} for x in d)
def test_jain():
 _,d=generate();assert all(x['diet']=='veg' for x in d if x['jain'])
