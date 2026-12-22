import json,time
from contextlib import closing

def load_state(connect, uid, profile):
    state={'history':[],'pending':None,'high':False,'order_id':None,'facts':[]}
    with closing(connect()) as c:
        row=c.execute('SELECT payload,profile,updated FROM agent_memory WHERE uid=?',(uid,)).fetchone()
    if row and row[1]==json.dumps(profile,sort_keys=True) and time.time()-row[2]<86400:
        saved=json.loads(row[0]); state.update(saved)
    # Never restore checkout authorization after restart or between requests.
    return state

def save_state(connect,uid,profile,state):
    # Persist only discovery context, not authority to place orders.
    payload={k:state[k] for k in ('offer','facts') if k in state}
    with closing(connect()) as c, c:
        c.execute('INSERT OR REPLACE INTO agent_memory VALUES(?,?,?,?)',(uid,json.dumps(payload),json.dumps(profile,sort_keys=True),time.time()))
