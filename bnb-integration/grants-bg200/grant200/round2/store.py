"""A synthetic local reservation ledger. No on-chain action or external authorization."""
import sqlite3,json,hashlib
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def conn(path):
 c=sqlite3.connect(path,timeout=10,isolation_level=None)
 c.execute('PRAGMA foreign_keys=ON')
 return c
def setup(path):
 with conn(path) as c:
  c.execute('PRAGMA journal_mode=WAL')
  c.execute('CREATE TABLE IF NOT EXISTS reservations(scope TEXT,id TEXT,digest TEXT,amount TEXT,state TEXT,PRIMARY KEY(scope,id))')
  c.execute('CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY,scope TEXT,id TEXT,decision TEXT)')
def reserve(path,scope,request_id,amount,limit,approval_digest,crash=False):
 # scope is synthetic stable chain/asset/agent key across day windows.
 if not isinstance(amount,int) or not isinstance(limit,int) or not 0<amount<=2**256-1 or not 0<=limit<=2**256-1:return 'invalid'
 if not all(isinstance(x,str) and x for x in [scope,request_id,approval_digest]):return 'invalid'
 c=conn(path)
 try:
  c.execute('BEGIN IMMEDIATE')
  old=c.execute('SELECT digest,amount,state FROM reservations WHERE scope=? AND id=?',(scope,request_id)).fetchone()
  if old:
   result='duplicate' if old[0]==approval_digest and int(old[1])==amount else 'conflict'
  else:
   used=sum(int(a) for (a,) in c.execute('SELECT amount FROM reservations WHERE scope=? AND state=?',(scope,'reserved')))
   if used+amount>limit:result='hold'
   else:
    c.execute('INSERT INTO reservations VALUES(?,?,?,?,?)',(scope,request_id,approval_digest,str(amount),'reserved'))
    result='candidate'
  c.execute('INSERT INTO audit(scope,id,decision) VALUES(?,?,?)',(scope,request_id,result))
  if crash:raise RuntimeError('synthetic interruption before commit')
  c.execute('COMMIT')
  return result
 except:
  c.execute('ROLLBACK')
  raise
 finally:c.close()
def snapshot(path):
 with conn(path) as c:
  return c.execute('SELECT scope,id,digest,amount,state FROM reservations ORDER BY scope,id').fetchall(),c.execute('SELECT seq,scope,id,decision FROM audit ORDER BY seq').fetchall()
