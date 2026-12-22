import re

def intent(message):
    s = ' '.join(re.findall(r"[\w']+", message.lower()))
    if re.search(r"\b(do not|don't|never|not yet)\b", s):
        return 'preview' if 'preview' in s else 'read'
    if re.fullmatch(r'(yes|confirm|haan|yes please|yes confirm and place my order|yes confirm my order|confirm and place my order|yes place my order|yes confirm|confirm my order)', s):
        return 'confirm'
    if re.search(r'\b(cancel)\b',s): return 'cancel'
    if re.search(r'\b(track|status|where is my order)\b',s): return 'track'
    if re.fullmatch(r'(show|view|check)( me)? (my |the )?cart( please)?',s): return 'view'
    if re.fullmatch(r'(make it two|make it three|something nice)',s): return 'clarify'
    if re.search(r'\b(add|remove|change quantity|update quantity)\b',s): return 'cart'
    if re.search(r'\b(preview|checkout|check out|place my order)\b',s): return 'preview'
    if re.match(r'^(order |get me |i want )',s) or re.search(r'\bfor (two|three|four)\b',s): return 'cart'
    return 'preview' if 'preview' in s else 'read'
