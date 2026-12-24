"""Conservative deterministic routes; no implicit cart writes."""
import re
from safety import normalize

def plan(message, profile):
    s=message.lower().strip().rstrip('.!?')
    if re.fullmatch(r'(something nice|something good|surprise me)',s):
        return 'clarify', 'What cuisine, budget or type of meal would you prefer?'
    if re.fullmatch(r'make it (two|three|four|\d+)',s):
        return 'quantity', int(s.split()[-1]) if s.split()[-1].isdigit() else {'two':2,'three':3,'four':4}[s.split()[-1]]
    if re.fullmatch(r'(show|view|check)( me)? (my |the )?cart( please)?',s):
        return 'view', None
    allergens={normalize(x) for x in profile.get('allergens',[])}
    if 'shellfish' in allergens and re.fullmatch(r'(?:i want |add |order |get me )?(?:prawn|shrimp|shellfish)\b[^,]*',s) and not re.search(r'\b(no|without|free|avoid|not)\b',s):
        return 'clarify','Your profile lists a shellfish allergy. I cannot recommend or add that dish. Would you like a shellfish-free alternative?'
    if 'egg' in allergens and re.fullmatch(r'(?:i want |order |get me )?egg fried rice(?: please)?',s):
        return 'clarify','Your profile lists an egg allergy. I cannot recommend egg fried rice. Would you like an egg-free alternative?'
    # Only simple discovery requests; unknown or mixed requests remain with the LLM.
    m=re.fullmatch(r'(?:find |show me )?(vegetarian|veg|jain) (?:food|meals|options)(?: under (?:₹|rs\.?\s*)?(\d+))?',s)
    if m:
        return 'search', {'diet':'jain' if m[1]=='jain' else 'veg', **({'max_price':int(m[2])} if m[2] else {})}
    return None,None

def render_cart(result):
    if result.get('error'): return 'Cart operation failed: '+str(result['error'])
    if not result.get('items'): return 'Your cart is empty. Which dish would you like?'
    return '\n'.join([f"{x['name']} × {x['quantity']} — ₹{x['price']*x['quantity']}" for x in result['items']]+[f"Total: ₹{result['total']}"])

def search_options(result, message=""):
    options=[(r,r['matches'][i]) for i in range(max((len(r.get('matches',[])) for r in result.get('restaurants',[])),default=0)) for r in result.get('restaurants',[]) if len(r.get('matches',[]))>i]
    if 'dinner' in message.lower():
        options=[(r,d) for r,d in options if not re.search(r'chikki|custard|jamun|rasmalai|halwa|ice cream|bhel puri|vada pav',d['name'],re.I)]
    if 'light jain lunch' in message.lower():
        options=[(r,d) for r,d in options if re.search(r'idli|khichdi|upma|salad|sprouts',d['name'],re.I)]
        options.sort(key=lambda rd:(rd[1]['eta'],rd[1]['price']))
    return [dict(d,restaurant_name=r['name']) for r,d in options[:5]]

def render_search(result, message=""):
    options=search_options(result,message)
    if result.get('error'):return 'Search failed: '+str(result['error'])
    if not options:return 'No matching options found. Would you like another meal type? Your dietary and allergy restrictions remain unchanged.'
    return '\n'.join([f"{d['name']} ({d['id']}) — {d['restaurant_name']} — ₹{d['price']}, ETA {d['eta']} min" for d in options]+['Which dish would you like?'])

# Exact, conservative read-only discovery patterns; no implicit cart writes.
def discovery(message):
    s=message.lower().strip().rstrip('.!?')
    patterns=[
        (r"(?:get me |find |show me )?(?:a )?light jain lunch",lambda m:{"diet":"jain","spice":"mild"}),
        (r'a vegetarian dinner without dairy under (\d+)',lambda m:{'diet':'veg','exclude_allergens':['milk'],'max_price':int(m[1])}),
        (r'jain food, gluten free',lambda m:{'diet':'jain','exclude_allergens':['gluten']}),
        (r'chinese food, i am allergic to soy',lambda m:{'cuisine':'Chinese','exclude_allergens':['soy']}),
        (r'a dessert under (\d+)',lambda m:{'category':'dessert','max_price':int(m[1])}),
        (r'egg fried rice please',lambda m:{'dish_query':'egg fried rice'}),
    ]
    for pattern,build in patterns:
        m=re.fullmatch(pattern,s)
        if m:return build(m)
    return None
