"""Actual Whitechain receipt replay, per-mode fresh process. Compressed offline payload not network I/O."""
import json,pathlib,sys,hashlib,time,resource,statistics,zlib
from verify import *
root=pathlib.Path(sys.argv[1]);m=load(root);data=json.loads(pathlib.Path(sys.argv[2]).read_text());mode=sys.argv[3]
need(mode in ('json','packet'),'mode')
recs=data['l2'] if 'l2' in data else data['latest'];h=next(x['result'] for x in recs if x['method']=='eth_getBlockByNumber')
ps=[x for x in recs if x['method']=='eth_getProof']
if data.get('matched_header'):
 h=data['matched_header'];ps=[{**x,'params':[x['params'][0],x['params'][1],h['number']]} for x in ps]
good,err=verify_set(m,h,ps);need(good and not err,'invalid proof receipt')
accounts=[x['result'] for x in ps];root_hash=m.binary(h['stateRoot'],32);panel=m.panel_of(accounts);expected=m.reference(accounts)
plain=zlib.compress(m.canonical(accounts),6)
view=m.View({'header':h,'accounts':accounts},list(range(len(accounts))));packet=view.full
need(m.decode(packet,root_hash,panel,{})==expected,'packet mismatch')
del view
def run():
 m.unrlp.cache_clear()
 if mode=='json':
  q=json.loads(zlib.decompress(plain));need(m.verify_each(root_hash,q)==len(expected),'proof mismatch');return m.reference(q)
 return m.decode(packet,root_hash,panel,{})
times=[];digest=None
for repeat in range(7):
 t=time.perf_counter_ns()
 for _ in range(100):
  vals=run();need(vals==expected,'value mismatch')
 times.append((time.perf_counter_ns()-t)/100/1e6)
result={'network':data['network'],'mode':mode,'height':h['number'],'paths':len(expected),'median_ms':statistics.median(times),'trial_samples_ms':times,'json_zlib_bytes':len(plain),'packet_bytes':len(packet),'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'result_sha256':hashlib.sha256(m.canonical([v.hex() for v in vals])).hexdigest(),'rpc_response_bytes':sum(p['response_bytes'] for p in ps),'rpc_request_bytes':sum(p['request_bytes'] for p in ps),'scope':'same actual proof data; local cold RLP cache, decompression and cryptographic verification; HTTP/RPC timing and transport headers excluded; packet preparation excluded from timed loop; process peak includes initialization'}
print(json.dumps(result))
