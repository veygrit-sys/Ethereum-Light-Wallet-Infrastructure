import sys,tempfile,os,concurrent.futures
sys.path.insert(0,'../round2')
from store import reserve,setup,conn,snapshot
def cancel(path):
 c=conn(path)
 try:
  c.execute('BEGIN IMMEDIATE')
  if c.execute("UPDATE reservations SET state='cancelled' WHERE scope='56:t:a' AND id='old' AND digest='approved' AND state='reserved'").rowcount!=1:
   c.rollback()
   return 'ignored'
  c.execute("INSERT INTO audit(scope,id,decision) VALUES('56:t:a','old','cancelled')")
  c.commit()
  return 'cancelled'
 finally:c.close()
def run(arg):
 path,i=arg
 if i<4:return cancel(path)
 return reserve(path,'56:t:a',str(i),60,100,'test')
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as d:
  p=d+'/ledger'
  setup(p)
  assert reserve(p,'56:t:a','old',60,100,'approved')=='candidate'
  with concurrent.futures.ProcessPoolExecutor(6) as pool:
   outcomes=list(pool.map(run,[(p,i) for i in range(24)]))
  assert outcomes.count('cancelled')==1 and outcomes.count('candidate')<=1
  assert reserve(p,'56:t:a','old',60,100,'approved')=='duplicate'
  rows,audit=snapshot(p)
  assert len(audit)==23 and sum(int(a) for _,_,_,a,t in rows if t=='reserved')<=100
  print('race OK',outcomes.count('candidate'),'new reservations',len(audit),'events')
with tempfile.TemporaryDirectory() as d:
 p=d+'/day';setup(p)
 for i in range(3):assert reserve(p,'56:t:a',str(i),30,100,'v1')=='candidate'
 for t in [86399,86400,86401]:
  assert reserve(p,'56:t:a',str(t),11,100,'v2')=='hold'
 assert reserve(p,'56:t:b','0',100,100,'v1')=='candidate'
 assert reserve(p,'56:t:a','0',31,100,'v2')=='conflict'
 assert reserve(p,'56:t:a','0',30,100,'v1')=='duplicate'
 assert len(snapshot(p)[0])==4
 print('scope carry-forward OK; no automatic calendar rollover')
