"""Read-only search diagnostics; never creates an offer or changes a cart."""
import re
from safety import allowed
from temporal import availability

def diagnose(profile, restaurants, dishes, eta, args, message='', quantity=1):
    p=dict(profile, allergens=list(profile.get('allergens',[]))+list(args.get('exclude_allergens') or []))
    requested=args.get('diet'); requested='veg' if requested=='vegetarian' else requested
    cap=min(profile['budget'],args.get('max_price') or profile['budget'])
    eligible=[]
    for d in dishes:
        r=restaurants[d['restaurant_id']]
        if r['city'].casefold()!=p['city'].casefold() or not r['open']: continue
        if not allowed(d,p) or requested and not allowed(d,dict(p,diet=requested)): continue
        if args.get('cuisine') and args['cuisine'].casefold() not in r['cuisine'].casefold(): continue
        if args.get('dish_query') and args['dish_query'].casefold() not in d['name'].casefold(): continue
        if args.get('spice') and d['spice']!=args['spice']: continue
        if r['rating']<(args.get('min_rating') or 0): continue
        if 'light jain lunch' in message.lower() and not re.search(r'idli|khichdi|upma|salad|sprouts',d['name'],re.I): continue
        if re.search(r'\b(dinner|lunch)\b',message,re.I) and re.search(r'chikki|custard|jamun|rasmalai|halwa|ice cream|bhel puri|vada pav',d['name'],re.I): continue
        eligible.append((d['price']*quantity,eta(d,p),availability(d)))
    within=[x for x in eligible if x[0]<=cap and x[1]<=(args.get('max_eta') or 999)]
    future=[x for x in within if not x[2]['available'] and x[2]['next_at']]
    if within and not any(x[2]['available'] for x in within) and future:
        first=min(future,key=lambda x:x[2]['next_at'])
        return f'{len(within)} catalogue option(s) meet your constraints but are outside simulated serving hours. Earliest simulated meal window: {first[2]["next_availability"]}. Restaurant opening and delivery must be rechecked then. Would you like another meal available now? Your cart is unchanged.'
    if eligible and min(x[0] for x in eligible)>cap:
        return f'The lowest matching catalogue total is ₹{min(x[0] for x in eligible):g}, above your ₹{cap:g} limit. Would you like a smaller quantity or another dish? Your cart is unchanged.'
    affordable=[x for x in eligible if x[0]<=cap and x[2]['available']]
    if affordable and args.get('max_eta') and min(x[1] for x in affordable)>args['max_eta']:
        return f'The fastest currently available matching option takes {min(x[1] for x in affordable)} minutes, beyond your requested limit. Would you consider a longer delivery time? Your cart is unchanged.'
    return 'No verified matching options returned within your restrictions. Would you like another meal type? Your dietary and allergy restrictions remain unchanged. Your cart is unchanged.'
