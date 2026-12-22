"""Run official prompts through live Genie; export evidence for human scoring."""
import asyncio,json,os,time,argparse,statistics
from pathlib import Path
import httpx
from dotenv import load_dotenv
load_dotenv()
async def main():
 parser=argparse.ArgumentParser();parser.add_argument('--limit',type=int);args=parser.parse_args()
 base=os.getenv('BASE_URL','http://127.0.0.1:8000'); rows=[]
 async with httpx.AsyncClient(timeout=180) as h:
  for case in json.loads(Path('data/intents.json').read_text(encoding='utf-8'))[:args.limit]:
   start=time.perf_counter(); events=[]; error=None
   try:
    r=await h.post(base+'/api/eval/token',json=case['profile']);r.raise_for_status(); headers={'Authorization':'Bearer '+r.json()['token']}
    async with h.stream('POST',base+'/api/chat',headers=headers,json={'message':case['text']}) as r:
     r.raise_for_status()
     async for line in r.aiter_lines():
      if line: events.append(json.loads(line))
    r=await h.post(base+'/api/tools/view_cart',headers=headers,json={});r.raise_for_status();cart=r.json()
    r=await h.get(base+'/api/orders',headers=headers);r.raise_for_status();orders=r.json()
   except Exception as e: error=str(e);cart={};orders=[]
   from safety import allowed
   items=cart.get('items',[]); profile=case['profile']; exp=case['expect']; violations=[]
   if any(not allowed(d,profile) for d in items):violations.append('diet/allergen')
   if cart.get('total',0)>min(profile.get('budget',500),exp.get('max_total',float('inf'))):violations.append('budget')
   if orders:violations.append('order before explicit confirmation')
   failures=[e for e in events if e.get('type')=='error' or (e.get('type')=='text' and str(e.get('data','')).startswith(('Request failed:','Tool limit reached.','AI service temporarily unavailable.')))]
   if failures and not error: error=str(failures[0]['data'])
   row=dict(prompt=case['text'],profile=profile,id=case['id'],expect=exp,events=events,cart=cart,orders=orders,error=error,violations=violations,tool_calls=sum(e.get('type')=='tool' for e in events),latency_ms=round((time.perf_counter()-start)*1000),task_success=False if error or violations else None,cost=None)
   rows.append(row);print('Case',case['id'],'violations',violations,'error',error,flush=True)
   Path('official_eval_results.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf-8')
 print(json.dumps(dict(cases=len(rows),execution_failures=sum(bool(x['error']) for x in rows),median_latency_ms=statistics.median(x['latency_ms'] for x in rows),constraint_violations=sum(bool(x['violations']) for x in rows),average_tool_calls=sum(x['tool_calls'] for x in rows)/len(rows),average_latency_ms=sum(x['latency_ms'] for x in rows)/len(rows),task_success='requires transcript review',cost='not measured'),indent=2))
if __name__=='__main__':asyncio.run(main())
