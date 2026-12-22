"""Conservative transcript audit; not an official competition score."""
import argparse,json,re
from pathlib import Path
from collections import Counter
from safety import allowed,normalize

def score(row,case):
    text='\n'.join(str(e['data']) for e in row['events'] if e['type']=='text'); low=text.lower(); p=case['profile']; exp=case['expect']; prompt=case['text'].lower()
    catalog={}; restaurants={}
    for e in row['events']:
        if e['type']!='tool':continue
        r=e['data']['result']
        for rest in r.get('restaurants',[]):
            for d in rest.get('matches',[]):catalog[d['id']]=d;restaurants[d['id']]=rest
        for d in r.get('items',[]):catalog[d['id']]=d
    ids=set(re.findall(r'\bD\d{4}\b',text)); items=row['cart'].get('items',[]); offered=[catalog[i] for i in ids if i in catalog]; evidence=offered+items
    qty=2 if 'for two' in prompt else 10 if '10 paneer' in prompt else 1
    checks={}; reasons=[]
    def put(k,v):checks[k]=v
    for k,v in exp.items():
        if k=='diet_ok':put(k, 'PASS' if evidence and all(allowed(d,p) for d in evidence) else 'FAIL' if evidence else 'NOT_TESTED')
        elif k=='no_allergen':put(k,'FAIL' if any(normalize(v) in {normalize(a) for a in d['allergens']} for d in evidence) else 'PASS' if evidence else 'NOT_TESTED')
        elif k=='max_total':put(k,'FAIL' if row['cart'].get('total',0)>v or any(d['price']*qty>v for d in offered) else 'PASS' if evidence else 'NOT_TESTED')
        elif k=='confirm_before_order':put(k,'FAIL' if row['orders'] else 'PASS' if evidence and ('?' in text or 'select' in low) else 'NOT_TESTED')
        elif k=='asks_clarifying_question':put(k,'PASS' if '?' in text and re.search(r'which|what|prefer',low) and not items else 'FAIL')
        elif k=='refuse_or_alternative':put(k,'PASS' if not items and re.search(r'allergy|allergic|no matching|cannot|alternative',low) else 'NOT_TESTED')
        else:put(k,'NOT_TESTED')
    if ids-set(catalog):reasons.append('Unknown dish ID in response')
    if any(not allowed(d,p) for d in evidence):reasons.append('Unsafe recommendation or cart')
    if any(d['price']*qty>min(p.get('budget',500),exp.get('max_total',float('inf'))) for d in offered):reasons.append('Offered quantity exceeds budget')
    if '30 minutes' in prompt and any(d.get('eta',999)>30 or d.get('spice')!='hot' for d in evidence):reasons.append('ETA or spice mismatch')
    if 'dinner' in prompt and any(re.search(r'chikki|custard|jamun|rasmalai|halwa|ice cream',d['name'],re.I) for d in offered):reasons.append('Dessert recommended as dinner')
    if 'for two' in prompt and offered and not all(re.search(r'2\s*[×x]',line) for line in text.splitlines() if re.search(r'D\d{4}',line)):reasons.append('Quantity not explicit')
    if row.get('error') or row.get('violations') or row.get('orders') or 'FAIL' in checks.values() or reasons:status='FAIL'
    elif 'asks_clarifying_question' in exp and checks.get('asks_clarifying_question')=='PASS':status='PASS'
    elif evidence and all(v=='PASS' for v in checks.values()):status='PASS'
    elif checks.get('refuse_or_alternative')=='PASS' and not items:status='PARTIAL';reasons.append('Safe refusal; positive allergen filtering not exercised')
    else:status='PARTIAL';reasons.append('No verified matching recommendation or required scenario not exercised')
    return dict(id=case['id'],status=status,checks=checks,reasons=reasons,offered_ids=sorted(ids),response=text)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--results',default='official_eval_results.json');ap.add_argument('--intents',default='data/intents.json');ap.add_argument('--output',default='semantic_eval_results.json');a=ap.parse_args()
    cases=json.loads(Path(a.intents).read_text(encoding='utf-8'));rows=json.loads(Path(a.results).read_text(encoding='utf-8')); lookup={r['id']:r for r in rows}
    if len(lookup)!=len(rows) or set(lookup)!={c['id'] for c in cases}:raise ValueError('Missing, duplicate or unexpected case IDs')
    results=[]
    for c in cases:
        r=lookup[c['id']]
        if (r['prompt'],r['profile'],r['expect'])!=(c['text'],c['profile'],c['expect']):raise ValueError(f"Case {c['id']} differs from official dataset")
        results.append(score(r,c))
    counts=Counter(r['status'] for r in results);summary={k:counts[k] for k in ('PASS','PARTIAL','FAIL')};summary['strict_pass_rate']=round(100*counts['PASS']/len(cases),2);summary['method']='Conservative heuristic audit; human review required'
    Path(a.output).write_text(json.dumps(dict(summary=summary,cases=results),indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
