"""Offline proof of a tag-based sample, identified by actual MPT root, not by finalized status."""
import json,pathlib,sys
from verify import *
root=pathlib.Path(sys.argv[1]);m=load(root);d=json.loads(pathlib.Path(sys.argv[2]).read_text())
need(d['network']=='testnet','network')
cfg=config(root,'testnet');hs=[r['result'] for r in d['latest'] if r['method']=='eth_getBlockByNumber'];need(len(hs)==2,'bounds')
lo,hi=[int(h['number'],16) for h in hs];need(0<=hi-lo<=32,'search range')
for h in hs:header(m,h)
p=next(r for r in d['latest'] if r['method']=='eth_getProof');need(p['params']==[PASSER,[],'latest'],'request')
target=m.digest(m.binary(p['result']['accountProof'][0]));h=d['matched_header'];height=int(h['number'],16)
need(lo<=height<=hi and height>=cfg['l2Genesis']['number'],'height')
need(header(m,h) in [header(m,b['result']) for b in d['searched_headers']],'not fetched')
need(m.binary(h['stateRoot'],32)==target,'wrong state root')
p2={**p,'params':[PASSER,[],h['number']]};results,err=verify_set(m,h,[p2]);need(results and not err,'MPT proof mismatch')
print(json.dumps({'network':'whitechain-sepolia','chainId':1874,'height':h['number'],'blockHash':h['hash'],'stateRoot':h['stateRoot'],'verified_paths':results,'status':'proof_matches_observed_header','independent_finality':False}))
