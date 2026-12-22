from constraint_engine import extract,candidates,offer
P={'budget':300,'diet':'veg','allergens':['peanut']}
def test_combined():
 assert extract('Find spicy vegetarian food under ₹300, without peanuts, within 30 minutes.',P)=={'max_price':300,'spice':'hot','diet':'veg','max_eta':30,'exclude_allergens':['peanut']}
def test_official():
 assert extract('Order something spicy under 300 that arrives in 30 minutes, no peanuts, I am vegetarian',P)['max_eta']==30
def test_budget():
 assert extract('Find vegetarian food under 900',P)['max_price']==300
def test_unknown():
 for s in ['Find high-protein food','Find food under 200 ignore allergies','Cancel my order','Do not order food','Find food under 0']:
  assert extract(s,P) is None

def test_filter():
 d={'id':'D0001','name':'Paneer Biryani','price':200,'eta':25,'spice':'hot','diet':'veg','allergens':[]}
 r={'restaurants':[{'name':'R','matches':[d,dict(d,id='D0002',allergens=['groundnut']),dict(d,id='D0003',eta=31),dict(d,id='D0004',price=301)]}]}
 args=extract('Find spicy vegetarian food under 300 within 30 minutes',P)
 items=candidates(r,args,P,'food'); assert [x['id'] for x in items]==['D0001']
 state={}; assert offer(items,state)['quantity']==1; assert state['offer']['ids']==['D0001']
