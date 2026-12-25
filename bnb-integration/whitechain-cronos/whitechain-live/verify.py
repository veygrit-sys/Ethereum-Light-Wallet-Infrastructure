"""Reconstruct execution-header hash; verify trie paths independently; no consensus finality inference."""
import json,pathlib,sys,hashlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'phase2'))
from proof_replay import load,config,need,PASSER,check_output
CORE='parentHash sha3Uncles miner stateRoot transactionsRoot receiptsRoot logsBloom difficulty number gasLimit gasUsed timestamp extraData mixHash nonce'.split()
OPT='baseFeePerGas withdrawalsRoot blobGasUsed excessBlobGas parentBeaconBlockRoot requestsHash blockAccessListHash slotNumber'.split()
NUM=set('difficulty number gasLimit gasUsed timestamp baseFeePerGas blobGasUsed excessBlobGas slotNumber'.split())
def header(m,h):
 names=CORE[:]; absent=False
 for k in OPT:
  if h.get(k) is None:absent=True
  else:need(not absent,'noncontiguous header fields');names.append(k)
 raw=m.rlp([int(h[k],16) if k in NUM else m.binary(h[k]) for k in names])
 need(m.digest(raw)==m.binary(h['hash'],32),'header hash mismatch')
 return h['hash']
def verify_set(m,h,ps):
 header(m,h);root=m.binary(h['stateRoot'],32);out=[];errors=[]
 for p in ps:
  a=p['result']
  try:
   need(a['address'].lower()==p['params'][0].lower(),'address mismatch')
   need([int(s['key'],16) for s in a['storageProof']]==[int(s,16) for s in p['params'][1]],'storage key mismatch')
   need(p['params'][2]==h['number'],'height mismatch')
   m.unrlp.cache_clear();n=m.verify_each(root,[a]);out.append({'address':a['address'],'paths':n,'balance':a['balance'],'storage_root':a['storageHash']})
  except Exception as e:errors.append({'address':a.get('address'),'error':str(e)})
 return out,errors
def verify(m,root,data):
 cfg=config(root,data['network']);r={'network':data['network'],'paths':0,'verified':[],'errors':[],'l1_provider_acceptance':False,'output_root_matches':False,'independent_finality':False}
 try:
  blocks=[x['result'] for x in data['l2'] if x['method']=='eth_getBlockByNumber'];need(len(blocks)==2,'missing repeated header')
  h=blocks[0];need(header(m,h)==header(m,blocks[1]),'header changed');need(int(h['number'],16)>=cfg['l2Genesis']['number'],'legacy height')
  ps=[x for x in data['l2'] if x['method']=='eth_getProof'];out,err=verify_set(m,h,ps)
  r.update(block=h['number'],block_hash=h['hash'],state_root=h['stateRoot'],verified=out,paths=sum(x['paths'] for x in out));r['errors']+=err
 except Exception as e:r['errors'].append({'stage':'L2','error':str(e)})
 if data.get('anchor'):
  try:
   a=data['anchor'];l1h=next(x['result'] for x in data['l1'] if x['method']=='eth_getBlockByNumber')
   need(header(m,l1h)==a['l1_hash'],'L1 header binding')
   r['l1_provider_acceptance']=True # collector observed registry result; not separate EVM execution
   h=a['block']['result'];header(m,h)
   out,err=verify_set(m,h,a['proofs']);r['anchor_paths']=sum(x['paths'] for x in out);r['errors']+=err
   p=next(x['result'] for x in a['proofs'] if x['result']['address'].lower()==PASSER)
   anchor={k:cfg[k] for k in ('factory','registry','l1Chain','l2Chain')};anchor.update(height=int(a['l2_height'],16),outputRoot=a['output_root'])
   check_output(m,cfg,anchor,{'height':int(h['number'],16),'stateRoot':h['stateRoot'],'hash':h['hash']},p)
   r['output_root_matches']=True
  except Exception as e:r['errors'].append({'stage':'anchor','error':str(e)})
 return r
if __name__=='__main__':
 root=pathlib.Path(sys.argv[1]);m=load(root)
 for name in sys.argv[2:]:
  print(json.dumps(verify(m,root,json.loads(pathlib.Path(name).read_text()))))
