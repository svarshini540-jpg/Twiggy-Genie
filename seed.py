"""Load the official catalogue without changing source files or identifiers."""
import json
from combo_engine import enrich
from pathlib import Path
DATA=Path(__file__).resolve().parent/'data'
CITIES={'Chennai':(13.08,80.27),'Bengaluru':(12.97,77.59),'Hyderabad':(17.38,78.48),'Mumbai':(19.07,72.87),'Delhi':(28.61,77.20),'Pune':(18.52,73.85)}
def generate():
    r=json.loads((DATA/'restaurants.json').read_text(encoding='utf-8'))
    d=json.loads((DATA/'dishes.json').read_text(encoding='utf-8'))
    assert len(r)==len({x['id'] for x in r})==120
    assert len(d)==len({x['id'] for x in d})==3000
    ids={x['id'] for x in r}
    assert all(x['restaurant_id'] in ids for x in d)
    return [dict(x,lon=x['lng'],open=x['is_open']) for x in r], [enrich(dict(x,diet={'egg':'eggetarian'}.get(x['veg_type'],x['veg_type']),jain=x['jain_friendly'],prep_time=x['prep_minutes'],spice='mild' if x['spice_level']<=2 else 'medium' if x['spice_level']==3 else 'hot')) for x in d]
if __name__=='__main__':
    r,d=generate(); print(f'Official catalogue validated: {len(r)} restaurants, {len(d)} dishes')
