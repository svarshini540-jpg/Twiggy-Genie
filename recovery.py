"""Read-only search diagnostics; never creates an offer or changes a cart."""
import re
from safety import allowed
from temporal import availability
from catalogue_categories import is_dessert
from difflib import SequenceMatcher

def diagnose(profile, restaurants, dishes, eta, args, message='', quantity=1):
    p=dict(profile, allergens=list(profile.get('allergens',[]))+list(args.get('exclude_allergens') or []))
    requested=args.get('diet'); requested='veg' if requested=='vegetarian' else requested
    cap=min(profile['budget'],args.get('max_price') or profile['budget'])
    if args.get('restaurant_id'):
        name=args['restaurant_id']
        local=[r for r in restaurants.values() if r['city'].casefold()==p['city'].casefold() and r['open']]
        tokens=set(re.findall(r'[a-z]+',name.casefold()))
        similar=[r for r in local if tokens & set(re.findall(r'[a-z]+',r.get('name','').casefold()))]
        similar.sort(key=lambda r:(-SequenceMatcher(None,name.casefold(),r['name'].casefold()).ratio(),r['name']))
        suffix=(' Similar open catalogue restaurants: '+', '.join(r['name'] for r in similar[:3])+'. Would you like me to check their compatible menus?') if similar else ' Would you like to choose another restaurant?'
        return f'Restaurant not found or ambiguous in {p["city"]}.'+suffix+' Your cart is unchanged.'
    dessert=args.get('category')=='dessert' or args.get('cuisine')=='Desserts'
    query=args.get('dish_query') or ''
    def exact(d,r):
        return (not dessert or is_dessert(d['name'])) and (not query or query.casefold() in d['name'].casefold()) and (not args.get('cuisine') or dessert or args['cuisine'].casefold() in r.get('cuisine','').casefold())
    global_matches=[d for d in dishes if exact(d,restaurants[d['restaurant_id']])]
    local_matches=[d for d in global_matches if restaurants[d['restaurant_id']]['city'].casefold()==p['city'].casefold()]
    eligible=[]; alternatives=[]
    for d in dishes:
        r=restaurants[d['restaurant_id']]
        if r['city'].casefold()!=p['city'].casefold() or not r['open']: continue
        if not allowed(d,p) or requested and not allowed(d,dict(p,diet=requested)): continue
        if (not dessert or is_dessert(d['name'])) and not (re.search(r'\b(dinner|lunch)\b',message,re.I) and re.search(r'chikki|custard|jamun|rasmalai|halwa|ice cream|bhel puri|vada pav',d['name'],re.I)) and r['rating']>=(args.get('min_rating') or 0) and d['price']*quantity<=cap and eta(d,p)<=(args.get('max_eta') or 999) and availability(d)['available'] and (not args.get('spice') or d['spice']==args['spice']):
            words=set(re.findall(r'[a-z]+',query.casefold()))
            overlap=len(words & set(re.findall(r'[a-z]+',d['name'].casefold())))
            alternatives.append((-overlap,d['price']*quantity,eta(d,p),d['name'],r.get('name','catalogue restaurant')))
        if not exact(d,r): continue
        if args.get('spice') and d['spice']!=args['spice']: continue
        if r['rating']<(args.get('min_rating') or 0): continue
        if 'light jain lunch' in message.lower() and not re.search(r'idli|khichdi|upma|salad|sprouts',d['name'],re.I): continue
        if re.search(r'\b(dinner|lunch)\b',message,re.I) and re.search(r'chikki|custard|jamun|rasmalai|halwa|ice cream|bhel puri|vada pav',d['name'],re.I): continue
        eligible.append((d['price']*quantity,eta(d,p),availability(d)))
    def suggestion():
        if not alternatives: return ''
        _,price,minutes,name,restaurant=min(alternatives)
        return f' Possible different meal: {quantity} serving(s) of {name} from {restaurant}, ₹{price:g}, estimated {minutes} min. This is a read-only catalogue alternative, not a selection; request fresh options to proceed.'
    if (query or dessert or args.get('cuisine')) and not local_matches:
        label=query or ('dessert' if dessert else args['cuisine'])
        reason=f'No {label} matching the catalogue category is listed in {p["city"]}.'
        if global_matches: reason+=' Matching entries exist in other cities, outside your delivery location.'
        return reason+' Would you like another meal type? Your dietary and allergy restrictions remain unchanged. Your cart is unchanged.'+suggestion()
    within=[x for x in eligible if x[0]<=cap and x[1]<=(args.get('max_eta') or 999)]
    future=[x for x in within if not x[2]['available'] and x[2]['next_at']]
    if within and not any(x[2]['available'] for x in within) and future:
        first=min(future,key=lambda x:x[2]['next_at'])
        return f'{len(within)} catalogue option(s) meet your constraints but are outside simulated serving hours. Earliest simulated meal window: {first[2]["next_availability"]}. Restaurant opening and delivery must be rechecked then. Would you like another meal available now? Your cart is unchanged.'
    if eligible and min(x[0] for x in eligible)>cap:
        return f'The lowest matching catalogue total is ₹{min(x[0] for x in eligible):g}, above your ₹{cap:g} limit. Would you like a smaller quantity or another dish? Your cart is unchanged.'+suggestion()
    affordable=[x for x in eligible if x[0]<=cap and x[2]['available']]
    if affordable and args.get('max_eta') and min(x[1] for x in affordable)>args['max_eta']:
        return f'The fastest currently available matching option takes {min(x[1] for x in affordable)} minutes, beyond your requested limit. Would you consider a longer delivery time? Your cart is unchanged.'
    return 'No verified matching options returned within your restrictions. Would you like another meal type? Your dietary and allergy restrictions remain unchanged. Your cart is unchanged.'+suggestion()
