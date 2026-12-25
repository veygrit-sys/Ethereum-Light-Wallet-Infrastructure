import json,pathlib,sys
from verify import *
root=pathlib.Path(sys.argv[1]);m=load(root)
for f in sys.argv[2:]:
 d=json.loads(pathlib.Path(f).read_text());n=d['network'];roll=json.loads((root/f'bootstrap/{n}/rollup.json').read_text());r={'network':n,'latest_paths':0,'super_root_match':False,'l2_output_root_match':False,'independent_finality':False,'errors':[]}
 if d['latest']:
  try:
   b=[x['result'] for x in d['latest'] if x['method']=='eth_getBlockByNumber'];need(len(b)==2 and header(m,b[0])==header(m,b[1]),'latest header changed')
   results,err=verify_set(m,b[0],[x for x in d['latest'] if x['method']=='eth_getProof']);r['latest_paths']=sum(x['paths'] for x in results);r['latest_verified']=results;r['latest_block']=b[0]['number'];r['errors']+=err
  except Exception as e:r['errors'].append({'stage':'latest','error':str(e)})
 if d['anchor']:
  try:
   a=d['anchor'];l1=a['l1_header']['result'];header(m,l1);tag=l1['number'];cfg=config(root,n)
   g=a['game'];game=m.binary(a['game_record']['result']);need(len(game)==96 and int.from_bytes(game[:32],'big')==5 and '0x'+game[-20:].hex()==g,'game binding')
   for k in ['game_record','registry_result','claim','sequence','local_claim','status']:need(a[k]['params'][1]==tag,'L1 block mismatch')
   need(a['game_record']['params'][0]['to']==cfg['factory'] and a['registry_result']['params'][0]['to']==cfg['registry'],'registry binding')
   need(int(a['registry_result']['result'],16)==1 and int(a['status']['result'],16)==2,'not accepted')
   def selector(sig,args=b''):return '0x'+(m.digest(sig.encode())[:4]+args).hex()
   need(a['game_record']['params'][0]['data']==selector('gameAtIndex(uint256)',a['game_index'].to_bytes(32,'big')),'game index')
   need(a['registry_result']['params'][0]['data']==selector('isGameClaimValid(address)',bytes(12)+m.binary(g,20)),'registry call')
   chain=roll['l2_chain_id'];checks={'claim':('rootClaim()',b''),'sequence':('l2SequenceNumber()',b''),'local_claim':('rootClaimByChainId(uint256)',chain.to_bytes(32,'big')),'status':('status()',b'')}
   for k,(sig,args) in checks.items():need(a[k]['params'][0]=={'to':g,'data':selector(sig,args)},'call binding '+k)
   h=a['block']['result'];header(m,h);ts=int(a['sequence']['result'],16);bt=int(h['timestamp'],16)
   need(ts-roll['block_time']<bt<=ts and ts>=roll['genesis']['l2_time'],'super timestamp')
   need(int(h['number'],16)==roll['genesis']['l2']['number']+(ts-roll['genesis']['l2_time'])//roll['block_time'],'height mapping')
   need(bt>=roll['isthmus_time'] and h.get('withdrawalsRoot') is not None,'pre-Isthmus or missing root')
   need(m.binary(h['requestsHash'],32)==__import__('hashlib').sha256(b'').digest(),'OP requestsHash')
   local=m.digest(bytes(32)+m.binary(h['stateRoot'],32)+m.binary(h['withdrawalsRoot'],32)+m.binary(h['hash'],32))
   need(local==m.binary(a['local_claim']['result'],32),'L2 output mismatch');r['l2_output_root_match']=True
   superroot=m.digest(b'\x01'+ts.to_bytes(8,'big')+chain.to_bytes(32,'big')+local)
   need(superroot==m.binary(a['claim']['result'],32),'not matching singleton super root');r['super_root_match']=True
   r.update(l1_block=tag,l1_hash=l1['hash'],l2_block=h['number'],l2_hash=h['hash'],super_root=a['claim']['result'],game=g,provider_registry_acceptance=True,scope='L1 header hash and provider eth_call matched; no independent consensus light client or execution proof of registry call')
  except Exception as e:r['errors'].append({'stage':'super','error':str(e)})
 print(json.dumps(r))
