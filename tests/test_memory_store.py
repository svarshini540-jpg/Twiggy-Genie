import sqlite3
from memory_store import load_state,save_state

def test_memory_isolation_and_restart(tmp_path):
    def db(): return sqlite3.connect(tmp_path/'test.db')
    with db() as c: c.execute('CREATE TABLE agent_memory(uid TEXT PRIMARY KEY,payload TEXT,profile TEXT,updated REAL)')
    p={'diet':'veg'}
    save_state(db,'a',p,{'offer':{'ids':['D0001'],'quantity':2},'pending':'secret','high':True})
    assert load_state(db,'a',p)['offer']['quantity']==2
    assert load_state(db,'a',p)['pending'] is None
    assert not load_state(db,'a',p)['high']
    assert 'offer' not in load_state(db,'b',p)
    assert 'offer' not in load_state(db,'a',{'diet':'jain'})
