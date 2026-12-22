import re
ALIASES={'groundnut':'peanut','groundnuts':'peanut','peanuts':'peanut','arachis':'peanut','dairy':'milk','lactose':'milk','eggs':'egg','gluten':'wheat','cashew':'treenut','cashews':'treenut','almond':'treenut','almonds':'treenut','treenuts':'treenut','prawn':'shellfish','prawns':'shellfish','shrimp':'shellfish'}
def normalize(value):
    key=re.sub('[^a-z]','',value.lower())
    return ALIASES.get(key,key)
def allowed(d,p):
    if not isinstance(d.get('allergens'),list): return False
    if {normalize(x) for x in d['allergens']} & {normalize(x) for x in p['allergens']}: return False
    diet=p['diet']; actual=d.get('diet')
    return actual in ('veg','eggetarian','nonveg') and (diet=='nonveg' or diet=='eggetarian' and actual in ('veg','eggetarian') or diet=='veg' and actual=='veg' or diet=='jain' and actual=='veg' and d.get('jain') is True)
