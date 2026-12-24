"""Conservative catalogue-backed quantity planning, independent of LLM availability."""
import re
import time

def parse_order(message):
    s=message.strip().lower().rstrip('.!?')
    m=re.fullmatch(r'(?:order|add|get me) (\d+) ([a-z ]+?)(?: for the office| to my cart)?',s)
    if m:
        dish=m[2].strip(); dish=dish[:-1] if dish.endswith('biryanis') else dish
        return ('dish',dish,int(m[1]))
    m=re.fullmatch(r'([a-z ]+) for (two|three|four|\d+)',s)
    if m:return ('dish',m[1],{'two':2,'three':3,'four':4}.get(m[2],int(m[2]) if m[2].isdigit() else 0))
    m=re.fullmatch(r'order from ([a-z0-9 ]+), whatever they recommend',s)
    if m:return ('restaurant',m[1],1)
    return None

def options(result,kind,quantity,budget):
    if result.get('error'):return []
    items=result.get('items',[]) if kind=='restaurant' else [d for r in result.get('restaurants',[]) for d in r.get('matches',[])]
    return sorted((d for d in items if d['price']*quantity<=budget and d.get('available',True)),key=lambda d:(d['price'],d['eta'],d['id']))

async def route_order(message, profile, call, state=None, diagnose=None):
    """Catalogue planning and explicit selection of a previously offered dish."""
    state = {} if state is None else state
    selection = re.fullmatch(r'(?:select|add)\s+(D\d+)(?: to my cart)?[.!]?', message.strip(), re.I)
    if selection:
        offer = state.pop('offer', None)
        if not offer or offer['expires'] < time.time() or selection[1].upper() not in offer['ids']:
            return 'Please request fresh options before selecting a dish ID.', []
        result = await call('add_to_cart', {'dish_id':selection[1].upper(), 'quantity':offer['quantity']})
        reply = ('Cart update failed: '+str(result['error'])) if result.get('error') else f'Cart updated. Total: ₹{result["total"]}. Request a preview when ready.'
        return reply, [('add_to_cart',result)]
    state.pop('offer', None)
    if re.match(r"^(?:please\s+)?(?:do not|don't|never)\s+(?:order|add|place)\b", message.strip(), re.I):
        return 'Understood. I will not add or place that order. Your cart is unchanged.', []
    parsed = parse_order(message)
    if parsed is None:
        return None
    kind, name, quantity = parsed
    if not 1 <= quantity <= 99:
        return 'Please choose a quantity between 1 and 99.', []
    if kind == 'dish' and profile.get('diet') in ('veg','jain') and re.search(r'\b(chicken|mutton|prawn|fish|egg|beef|pork)\b',name):
        return 'That dish conflicts with your dietary profile. Would you like a compatible alternative?', []
    tool, args = ('get_menu', {'restaurant_id':name}) if kind == 'restaurant' else ('search_restaurants', {'dish_query':name})
    result = await call(tool, args)
    events = [(tool, result)]
    if result.get('error'):
        if kind=='restaurant' and diagnose is not None and 'not found or ambiguous' in str(result['error']).lower():
            return diagnose(args,quantity), events
        return 'Unable to retrieve matching options: '+str(result['error'])+'. Please check the restaurant name or choose another restaurant in your city. Your cart is unchanged.', events
    candidates = options(result, kind, quantity, float(profile['budget']))
    if not candidates:
        if diagnose is not None and kind=='dish':
            return diagnose(args,quantity), events
        return f'No eligible catalogue options found for {quantity} serving(s) within your ₹{profile["budget"]:g} budget. Your cart is unchanged. Would you like a smaller quantity or another dish?', events
    state['offer'] = {'ids':[d['id'] for d in candidates[:5]], 'quantity':quantity, 'expires':time.time()+300}
    lines = [f'{d["name"]} ({d["id"]}) — {quantity} × ₹{d["price"]} = ₹{quantity*d["price"]}' for d in candidates[:5]]
    return '\n'.join(lines+['Select a dish by typing Select followed by its dish ID. Your cart is unchanged.']), events
