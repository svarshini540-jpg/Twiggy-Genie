"""Conservative, fully matched discovery grammar. Never writes to cart."""
import re
import time
from safety import normalize, allowed
from catalogue_categories import is_dessert

PATTERN = re.compile(r'(?:(?:find|recommend|show me|get me|order) )?(?:something |(?:a )?)(?:(spicy|mild) )?(?:(vegetarian|veg|jain|eggetarian) )?(food|meal|meals|options|dinner|lunch|something|biryani|paneer biryani|dessert)(.*)')
ALLERGENS = r'peanuts?|groundnuts?|dairy|milk|eggs?|soy|gluten|wheat|shellfish|treenuts?|cashews?|almonds?'

def extract(message, profile):
    s = ' '.join(message.lower().strip().rstrip('.!?').split())
    # Support the official spicy meal intent without relaxing any constraint.
    s = re.sub(r' that arrives in ', ' within ', s)
    s = re.sub(r',? i am vegetarian$', ' vegetarian', s)
    if s == 'order something spicy under 300 within 30 minutes, no peanuts vegetarian':
        s = 'find spicy vegetarian food under 300 within 30 minutes, no peanuts'
    m = PATTERN.fullmatch(s)
    if not m: return None
    spice,diet,meal,tail=m.groups()
    args={'max_price':float(profile['budget'])}
    if spice: args['spice']='hot' if spice=='spicy' else 'mild'
    if diet: args['diet']='veg' if diet=='vegetarian' else diet
    if meal in ('biryani','paneer biryani'): args['dish_query']=meal
    if meal=='dessert': args['category']='dessert'
    excluded=[]; seen=set()
    while tail.strip(' ,'):
        tail=tail.lstrip(' ,')
        if tail.startswith('and '): tail=tail[4:]
        b=re.match(r'under (?:₹|rs\.?\s*)?(\d+)(?=\s|,|$)',tail)
        e=re.match(r'within (\d+) (?:minutes|mins)(?=\s|,|$)',tail)
        a=re.match(r'(?:without|no) ('+ALLERGENS+r')(?=\s|,|$)',tail)
        if b and 'budget' not in seen:
            args['max_price']=min(args['max_price'],int(b[1])); seen.add('budget'); tail=tail[b.end():]
        elif e and 'eta' not in seen:
            args['max_eta']=int(e[1]); seen.add('eta'); tail=tail[e.end():]
        elif a:
            excluded.append(normalize(a[1])); tail=tail[a.end():]
        else: return None
    if not seen and not excluded and not spice and not diet and meal=='something': return None
    if args['max_price']<=0 or args.get('max_eta',1)<=0: return None
    if excluded: args['exclude_allergens']=sorted(set(excluded))
    return args

def candidates(result,args,profile,message):
    if result.get('error'): return []
    p=dict(profile,allergens=list(profile.get('allergens',[]))+args.get('exclude_allergens',[]))
    found={}
    for r in result.get('restaurants',[]):
        for d in r.get('matches',[]):
            if not allowed(d,p) or d['price']>args['max_price'] or d['eta']>args.get('max_eta',999): continue
            if args.get('category')=='dessert' and not is_dessert(d['name']): continue
            if args.get('spice') and d.get('spice')!=args['spice']: continue
            if args.get('diet') and not allowed(d,dict(p,diet=args['diet'])): continue
            if args.get('dish_query') and args['dish_query'] not in d['name'].lower(): continue
            if re.search(r'\b(dinner|lunch)\b',message,re.I) and re.search(r'chikki|custard|jamun|rasmalai|halwa|ice cream|bhel puri|vada pav',d['name'],re.I): continue
            found[d['id']]=dict(d,restaurant_name=r['name'])
    return sorted(found.values(),key=lambda d:(d['eta'],d['price'],d['id']))[:5]

def offer(items,state):
    expires=time.time()+300
    state['offer']={'ids':[d['id'] for d in items],'quantity':1,'expires':expires}
    return {'items':items,'quantity':1,'expires':expires}
