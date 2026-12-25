"""Read existing receipt then fetch SuperFaultDisputeGame type 5 data and latest testnet proof.
No transactions. L1 registry results are RPC observations, not independently executed/proven."""
import concurrent.futures as cf
from collect import *
def run(net):
 path=OUT/(net+'.json');base=json.loads(path.read_text());l2,l1,c2,c1=NETS[net]
 cfg=config(ROOT,net);roll=json.loads((ROOT/f'bootstrap/{net}/rollup.json').read_text())
 result={'network':net,'l2_url':l2,'l1_url':l1,'latest':[],'anchor':None,'errors':[]}
 if net=='testnet':
  try:
   h=rpc(l2,'eth_getBlockByNumber',['latest',False]);result['latest'].append(h)
   p,e=proof_set(l2,h['result']['number']);result['latest']+=p;result['errors']+=e
   result['latest'].append(rpc(l2,'eth_getBlockByNumber',[h['result']['number'],False]))
  except Exception as e:result['errors'].append({'stage':'latest','error':str(e)})
 (OUT/(net+'-super.json')).write_text(json.dumps(result,separators=(',',':'))+'\n')
 try:
  l1h=next(x for x in base['l1'] if x['method']=='eth_getBlockByNumber');tag=l1h['result']['number']
  count=next(scalar(x) for x in base['l1'] if x['method']=='eth_call' and x['params'][0]['to']==cfg['factory'])
  # Same L1 block, prefer a recently accepted game and fall back to recorded older candidates.
  for i in dict.fromkeys(max(0,count-1-off) for off in ((10,20,40,80,400) if net=='mainnet' else (400,800,1600))):
   try:
    game=call(l1,cfg['factory'],'gameAtIndex(uint256)',word(i),tag)
    raw=m.binary(game['result']);need(len(raw)==96 and int.from_bytes(raw[:32],'big')==5,'not supported game type 5')
    g='0x'+raw[-20:].hex()
    valid=call(l1,cfg['registry'],'isGameClaimValid(address)',bytes(12)+m.binary(g,20),tag)
    if scalar(valid)!=1:continue
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
     fs=[pool.submit(call,l1,g,s,args,tag) for s,args in [('rootClaim()',b''),('l2SequenceNumber()',b''),('rootClaimByChainId(uint256)',word(c2)),('status()',b'')]]
     claim,seq,local,status=[f.result() for f in fs]
    need(scalar(status)==2,'not defender wins')
    ts=scalar(seq);delta=ts-roll['genesis']['l2_time'];need(delta>=0,'timestamp before genesis')
    height=roll['genesis']['l2']['number']+delta//roll['block_time'];h=rpc(l2,'eth_getBlockByNumber',[hex(height),False])
    result['anchor']={'game_index':i,'game':g,'l1_header':l1h,'game_record':game,'registry_result':valid,'claim':claim,'sequence':seq,'local_claim':local,'status':status,'block':h,'assumption':'singleton super root; registry acceptance and L1 finality reported by provider'}
    break
   except Exception as e:result['errors'].append({'stage':'super candidate','index':i,'error':str(e)})
 except Exception as e:result['errors'].append({'stage':'super','error':str(e)})
 (OUT/(net+'-super.json')).write_text(json.dumps(result,separators=(',',':'))+'\n')
 print(net,'super anchor',bool(result['anchor']),'errors',result['errors'],flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(max_workers=2) as ex:list(ex.map(run,NETS))
