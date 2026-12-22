from group_cart import validate_batch
P={'budget':500,'city':'Chennai'}
D={'A':{'restaurant_id':'R','price':100},'B':{'restaurant_id':'R','price':150}}
R={'R':{'city':'Chennai','open':True}}
def check(batch):return validate_batch(batch,P,D,R,lambda d,p:True)
def test_valid():assert check([{'dish_id':'A','quantity':2},{'dish_id':'B','quantity':2}])==([('A',2),('B',2)],None)
def test_budget():assert check([{'dish_id':'B','quantity':4}])[1]
def test_duplicate():assert check([{'dish_id':'A','quantity':1}]*2)[1]
def test_invalid():assert check([{'dish_id':'A','quantity':True}])[1]
