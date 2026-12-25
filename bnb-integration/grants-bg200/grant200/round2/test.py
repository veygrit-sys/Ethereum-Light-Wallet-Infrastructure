import tempfile,concurrent.futures,pathlib,json
from store import setup,reserve,snapshot,digest
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d)/'local.sqlite'
 setup(p)
 def call(i,scope='56:T:agent'): return reserve(p,scope,str(i),60,100,digest({'id':i,'amount':60}))
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex: result=list(ex.map(call,range(20)))
 assert result.count('candidate')==1 and result.count('hold')==19
 first,audit=snapshot(p)
 assert len(first)==1 and len(audit)==20
 i=int(first[0][1]);assert call(i)=='duplicate';assert reserve(p,'56:T:agent',str(i),60,100,'changed')=='conflict'
 assert reserve(p,'56:T:agent','tomorrow',41,100,'new-day')=='hold'
 assert reserve(p,'204:T:agent','other-chain',60,100,'new-chain')=='candidate'
 saved=snapshot(p)
 try: reserve(p,'56:T:other','crash',1,100,'test',crash=True)
 except RuntimeError:pass
 assert snapshot(p)==saved
 assert reserve(p,'56:T:other','crash',1,100,'test')=='candidate'
 expected=snapshot(p)
 setup(p);assert snapshot(p)==expected
 print(json.dumps({'parallel_requests':20,'accepted':result.count('candidate'),'held':result.count('hold'),'observations':['duplicate ID','conflicting digest','carryover hold','separate chain','rollback injected exception','reopen stable'],'scope':'threaded SQLite WAL fixture, no physical power failure, external processes, trusted authorization, release or settlement'}))
