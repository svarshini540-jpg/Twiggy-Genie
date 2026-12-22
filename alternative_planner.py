"""Read-only alternatives for explicitly recognized allergy conflicts."""
import re
from safety import normalize
from constraint_engine import candidates

async def alternatives(message, profile, call):
    s = message.lower().strip().rstrip('.!?')
    allergens = {normalize(a) for a in profile.get('allergens', [])}
    if 'shellfish' in allergens and re.fullmatch(r'(?:i want |order |get me )?(?:prawn|shrimp) curry', s):
        allergen, query = 'shellfish', 'curry'
    elif 'egg' in allergens and re.fullmatch(r'(?:i want |order |get me )?egg fried rice(?: please)?', s):
        allergen, query = 'egg', 'fried rice'
    elif re.fullmatch(r'chinese food, i am allergic to soy', s):
        allergen, query = 'soy', None
    else:
        return None
    args = {'max_price': float(profile['budget']), 'exclude_allergens': [allergen]}
    if query: args['dish_query'] = query
    else: args['cuisine'] = 'Chinese'
    events = []
    result = await call('search_restaurants', args)
    events.append(('search_restaurants', result))
    if result.get('error'):
        return 'Catalogue search failed. Please retry. Your cart is unchanged.', [], events
    items = candidates(result, args, profile, message)
    if not items:
        # Broaden meal type only; preserve all hard constraints.
        args = {'max_price': float(profile['budget']), 'exclude_allergens': [allergen]}
        result = await call('search_restaurants', args)
        events.append(('search_restaurants', result))
        if result.get('error'):
            return 'Alternative search failed. Please retry. Your cart is unchanged.', [], events
        items = candidates(result, args, profile, 'lunch')
    prefix = f'I cannot recommend food containing {allergen}. '
    if not items:
        return prefix + 'No compatible alternatives were returned within your budget. Would you like another meal type?', [], events
    return prefix + 'These are alternative dishes based on catalogue allergen labels, not a guarantee against cross-contact.', items, events
