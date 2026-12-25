import sqlite3,sys,itertools,tempfile,multiprocessing as mp,os,json
sys.path.insert(0,'../../round2')
import store
def submit(p,event,i):
 event.wait()
 store.reserve(p,'56:t:a',i,60,100,i)
# One frozen decision per request. Rewards and external notifications are disabled.
requests=[('a',8,25),('b',8,101),('c',9,40),('d',10,30)]
fixture_events=[('c',8,'cancel'),('a',9,'cancel'),('d',6,'received'),
        ('b',5,'received'),('a',4,'received'),('c',5,'received')]
def save(path,fail):
 c=store.conn(path)
 c.execute('BEGIN IMMEDIATE')
 # Freeze the result and the exact reference policy in the same transaction.
 c.execute("""
 INSERT INTO decisions
 SELECT r.id,p.version,CASE
  WHEN r.amount>p.cap THEN 'budget'
  WHEN MAX(e.kind='cancel')=1 THEN 'canceled'
  WHEN COALESCE(MAX(e.kind='received'),0)=0 THEN 'missing_receipt'
  WHEN r.cutoff>=p.expiry THEN 'deadline'
  ELSE 'observed' END
 FROM requests r JOIN policy p ON p.active=1
 LEFT JOIN events e ON e.id=r.id AND e.at<=r.cutoff
 GROUP BY r.id,p.version
 """)
 if fail=='before':os._exit(23)
 c.commit()
 if fail=='after':os._exit(23)
 notify(path)
 os._exit(23)
def reference(log,version):
 # Independent complete history replay in timestamp order, using the original
 # fixture's policy table, without consulting either materialized table.
 cap,deadline={'v1':(100,10),'v2':(20,7)}[version]
 out=[]
 for key,t,amount in requests:
  reason='missing_receipt'
  for owner,at,kind in sorted(log,key=lambda e:e[1]):
   if key!=owner or at>t:continue
   if kind=='cancel':reason='canceled'
   elif reason!='canceled':reason='deadline' if deadline<=t else 'observed'
  out.append((key,version,'budget' if amount>cap else reason))
 return out
def notify(path):
 with sqlite3.connect(path) as c:
  return c.execute('INSERT OR IGNORE INTO inbox SELECT * FROM decisions').rowcount
def start(f,args):
 p=mp.get_context('fork').Process(target=f,args=args)
 p.start()
 return p
def wait(p,status):
 p.join(10)
 assert p.exitcode==status
def test(d):
 serial=set()
 for order in itertools.permutations(('p','q')):
  available=100
  labels={}
  for i in order:
   labels[i]='candidate' if available>=60 else 'hold'
   if labels[i]=='candidate':available-=60
  serial.add(tuple(sorted(labels.items())))
 for i in range(12):
  path=d+'/race'+str(i)
  store.setup(path)
  event=mp.get_context('fork').Event()
  procs=[start(submit,(path,event,key)) for key in ('p','q')]
  event.set()
  for p in procs:wait(p,0)
  rows,events=store.snapshot(path)
  assert tuple(sorted((id,decision) for seq,scope,id,decision in events)) in serial
  assert len(rows)==1 and int(rows[0][3])==60
 for i,order in enumerate([['a','b','a'],['b','a','b']]):
  path=d+'/ids'+str(i)
  store.setup(path)
  ids={}
  for body in order:
   old=ids.get('r')
   assert store.reserve(path,'56:t:a','r',60,100,body)==('candidate' if old is None else 'duplicate' if old==body else 'conflict')
   ids.setdefault('r',body)
   assert store.snapshot(path)[0][0][2]==ids['r']
 cases=0
 for phase in ['before','after','notified']:
  path=d+'/history'+phase
  with sqlite3.connect(path) as c:
   c.execute('CREATE TABLE policy(version TEXT PRIMARY KEY,cap INTEGER,expiry INTEGER,active INTEGER)')
   c.execute("INSERT INTO policy VALUES ('v1',100,10,1),('v2',20,7,0)")
   c.execute('CREATE TABLE requests(id TEXT PRIMARY KEY,cutoff INTEGER,amount INTEGER)')
   c.execute('CREATE TABLE events(id TEXT,at INTEGER,kind TEXT)')
   c.executemany('INSERT INTO requests VALUES (?,?,?)',requests)
   c.executemany('INSERT INTO events VALUES (?,?,?)',fixture_events)
   for name in ['decisions','inbox']:
    c.execute('CREATE TABLE '+name+'(id TEXT PRIMARY KEY,version TEXT,reason TEXT)')
  wait(start(save,(path,phase)),23)
  with sqlite3.connect(path) as c:
   c.execute('UPDATE policy SET active=1-active')
   assert c.execute('SELECT version FROM policy WHERE active=1').fetchall()==[('v2',)]
   assert c.execute('SELECT COUNT(*) FROM inbox').fetchone()[0]==(4 if phase=='notified' else 0)
  for retry in range(5):
   assert notify(path)==(4 if phase=='after' and retry==0 else 0)
   with sqlite3.connect(path) as c:
    log=c.execute('SELECT * FROM events').fetchall()
    assert sorted(log)==sorted(fixture_events)
    replay=reference(log,'v1')
    assert [x[2] for x in replay]==['observed','budget','canceled','deadline']
    assert [x[2] for x in reference(log,'v2')]!=[x[2] for x in replay]
    expected=[] if phase=='before' else replay
    for name in ['decisions','inbox']:
     assert c.execute('SELECT * FROM '+name+' ORDER BY id').fetchall()==expected
    cases+=len(requests)
 return cases
with tempfile.TemporaryDirectory() as d:count=test(d)
print(json.dumps({'A03':12,'A07':6,'A12':count}))
