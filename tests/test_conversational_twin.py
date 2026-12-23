from conversational_twin import parse

def test_strict_simulation():
 assert parse('Compare vegetarian food under ₹300 within 30 minutes')==dict(budget=300,minutes=30,query='',diet='veg')
 assert parse('Find paneer biryani under 250 within 25 mins')['query']=='paneer biryani'

def test_no_transaction_or_unsupported_constraints():
 for s in ['order food under 300 within 30 minutes','compare food under 300 within 30 minutes and place order','compare food under 300 within 30 minutes without peanuts','compare food under 0 within 30 minutes','yes']:
  assert parse(s) is None
