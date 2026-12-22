import re, asyncio, time, secrets
from group_optimizer import optimize
from safety import normalize

async def group_plan(message, profile, call, state=None):
    s=' '.join(message.lower().strip().rstrip('.!?').split())
    if state is not None:
        selection=re.fullmatch(r'select group ([a-f0-9]{16})',s)
        if selection:
            offer=state.pop('group_offer',None)
            if not offer or offer['expires']<time.time() or selection[1] not in offer['plans']:return 'Group plan expired or invalid. Request a fresh plan.',[]
            chosen=offer['plans'][selection[1]]
            result=await call('add_to_cart',{'batch':[{'dish_id':d['id'],'quantity':d['quantity']} for d in chosen['items']]})
            return ('Group selection failed: '+str(result['error']) if result.get('error') else f"Group cart updated: ₹{result['total']:g}. Request a preview before placing your order."),[('add_to_cart',result)]
        state.pop('group_offer',None)
    m=re.fullmatch(r'plan (?:(vegetarian|veg|jain|eggetarian) )?(?:group )?(lunch|dinner|meal|food) for (\d+) (?:people|persons)(?: under (?:₹|rs\.?\s*)?(\d+))?(?: within (\d+) (?:minutes|mins))?(?: (?:without|no) (peanuts?|milk|dairy|eggs?|soy|gluten|wheat|shellfish|treenuts?))?',s)
    if not m:
        if s.startswith('plan ') and re.search(r'\b(group|people|persons)\b',s): return 'Please use: Plan vegetarian lunch for 5 people under 1500 within 45 minutes without peanuts. Your cart is unchanged.',[]
        return None
    diet,meal,count,cap,eta,allergen=m.groups(); count=int(count); budget=min(float(profile['budget']),int(cap) if cap else float(profile['budget'])); limit=int(eta) if eta else 999
    if not 1<=count<=30 or budget<=0 or limit<=0: return 'Use 1–30 people and a positive budget and delivery limit.',[]
    p=dict(profile,allergens=list(profile['allergens'])+([normalize(allergen)] if allergen else []))
    # Profile diet remains enforced by MCP; requested diet is independently checked by optimizer.
    args={'max_price':budget,'max_eta':limit,'exclude_allergens':p['allergens']}
    if diet: args['diet']='veg' if diet=='vegetarian' else diet
    result=await call('search_restaurants',args); events=[('search_restaurants',result)]
    if result.get('error'): return 'Catalogue search failed. Your cart is unchanged.',events
    from safety import allowed
    for r in result.get('restaurants',[]):
        r['matches']=[d for d in r.get('matches',[]) if allowed(d,p) and (not diet or allowed(d,dict(p,diet=args['diet']))) and not re.search(r'chikki|custard|jamun|rasmalai|halwa|ice cream',d['name'],re.I)]
    plans=await asyncio.to_thread(optimize,result,p,count,budget,limit)
    if not plans:return f'No feasible plan found in the returned catalogue for {count} servings within ₹{budget:g}. Your cart is unchanged.',events
    lines=[f'Group meal for {count} people (one catalogue serving each). Budget ₹{budget:g}.']
    for plan in plans:
        lines.append(f"{plan['mode']}: {plan['restaurant']} — ₹{plan['total']:g}, ETA estimate {plan['eta']} min, rating {plan['rating']:.2f}/5")
        lines.extend(f"  {d['quantity']} × {d['name']} ({d['id']})" for d in plan['items'])
    if state is not None:
        for plan in plans:plan['selection_id']=secrets.token_hex(8)
        state['group_offer']={'expires':time.time()+300,'plans':{p['selection_id']:p for p in plans}}
        lines.append('Select a group plan using its card or command below. Selection requires an empty cart. Your cart is unchanged until selection.')
        lines.extend(f"{p['mode']}: Select group {p['selection_id']}" for p in plans)
    else:lines.append('Planning only. Your cart is unchanged.')
    lines.append('Allergen labels do not guarantee absence of cross-contact.')
    return '\n'.join(lines),events
