"""Read-only public RPC acquisition. No keys, transaction submission, or paid endpoint.
Use -- explicitly only on authorization to query publicly available chain state."""
import concurrent.futures as cf,hashlib,json,pathlib,subprocess,sys,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'phase2'))
from proof_replay import load,config,need,PASSER
ROOT=pathlib.Path(sys.argv[1]);OUT=pathlib.Path(sys.argv[2]);OUT.mkdir(parents=True,exist_ok=True)
m=load(ROOT)
NETS={'mainnet':('https://rpc.whitechain.io','https://ethereum-rpc.publicnode.com',1875,1),'testnet':('https://rpc.testnet.whitechain.io','https://ethereum-sepolia-rpc.publicnode.com',1874,11155111)}
ACCOUNTS=[PASSER,'0x4200000000000000000000000000000000000010','0x4200000000000000000000000000000000000015','0x420000000000000000000000000000000000000f']
SLOT='0x'+'0'*64
def rpc(url,method,params):
 need(method in ('eth_chainId','eth_getBlockByNumber','eth_getProof','eth_call'),'read only')
 q=json.dumps(dict(jsonrpc='2.0',id=1,method=method,params=params),separators=(',',':')).encode()
 s=time.perf_counter()
 c=subprocess.run(['curl','-q','-sS','--fail','--proto','=https','--max-time','25','--max-filesize','2097152','-H','content-type: application/json','--data-binary','@-',url],input=q,capture_output=True)
 dt=time.perf_counter()-s
 if c.returncode:raise RuntimeError('RPC transport: '+c.stderr.decode(errors='replace')[:180])
 x=json.loads(c.stdout);need(x.get('id')==1 and x.get('jsonrpc')=='2.0','RPC envelope')
 if 'error' in x:raise RuntimeError('RPC error: '+str(x['error'])[:240])
 need(x.get('result') is not None,'null result')
 return dict(method=method,params=params,result=x['result'],request_bytes=len(q),response_bytes=len(c.stdout),seconds=dt,response_sha256=hashlib.sha256(c.stdout).hexdigest())
def call(url,to,sig,args,block):
 data='0x'+(m.digest(sig.encode())[:4]+args).hex()
 return rpc(url,'eth_call',[{'to':to,'data':data},block])
def scalar(r):return int(r['result'],16)
def word(n):return n.to_bytes(32,'big')
def proof_set(url,h):
 with cf.ThreadPoolExecutor(max_workers=4) as pool:
  fut=[pool.submit(rpc,url,'eth_getProof',[a,[] if a==PASSER else [SLOT],h]) for a in ACCOUNTS]
  results=[];errors=[]
  for a,f in zip(ACCOUNTS,fut):
   try:results.append(f.result())
   except Exception as e:errors.append({'address':a,'error':str(e)})
 return results,errors
def mark(net,data):
 (OUT/(net+'.json')).write_text(json.dumps(data,separators=(',',':'))+'\n')
def collect(net):
 l2,l1,c2,c1=NETS[net];cfg=config(ROOT,net);a=json.loads((ROOT/f'bootstrap/{net}/l1-addresses.json').read_text())
 result={'network':net,'l2_url':l2,'l1_url':l1,'errors':[],'l2':[],'l1':[],'anchor':None}
 try:
  r=rpc(l2,'eth_chainId',[]);need(scalar(r)==c2,'L2 chain');result['l2'].append(r)
  h=rpc(l2,'eth_getBlockByNumber',['finalized',False]);result['l2'].append(h)
  n=h['result']['number'];need(int(n,16)>=cfg['l2Genesis']['number'],'legacy height')
  p,errors=proof_set(l2,n);result['l2']+=p;result['errors']+=errors
  result['l2'].append(rpc(l2,'eth_getBlockByNumber',[n,False]))
 except Exception as e:result['errors'].append({'stage':'L2','error':str(e)})
 mark(net,result)
 try:
  r=rpc(l1,'eth_chainId',[]);need(scalar(r)==c1,'L1 chain');result['l1'].append(r)
  h=rpc(l1,'eth_getBlockByNumber',['finalized',False]);result['l1'].append(h);tag=h['result']['number']
  factory=cfg['factory'];registry=cfg['registry']
  count=call(l1,factory,'gameCount()',b'',tag);result['l1'].append(count)
  total=scalar(count);need(total>0,'no games')
  # Bounded public query; older candidate chosen to allow challenge resolution, never assume validity.
  for i in dict.fromkeys(max(0,total-1-off) for off in (400,800,1600,0)):
   try:
    game=call(l1,factory,'gameAtIndex(uint256)',word(i),tag);result['l1'].append(game)
    raw=m.binary(game['result']);need(len(raw)==96,'game ABI')
    game_type=int.from_bytes(raw[:32],'big');g='0x'+raw[-20:].hex()
    valid=call(l1,registry,'isGameClaimValid(address)',bytes(12)+m.binary(g,20),tag);result['l1'].append(valid)
    if scalar(valid)!=1:continue
    claim=call(l1,g,'rootClaim()',b'',tag);height=call(l1,g,'l2BlockNumber()',b'',tag);status=call(l1,g,'status()',b'',tag)
    result['l1'] += [claim,height,status]
    need(scalar(status)==2,'status not defender wins')
    hn=hex(scalar(height))
    result['anchor']={'game_index':i,'game_type':game_type,'game':g,'l1_block':tag,'l1_hash':h['result']['hash'],'l2_height':hn,'output_root':claim['result'],'acceptance':'RPC eth_call isGameClaimValid at provider-reported finalized block; not independently authenticated'}
    bh=rpc(l2,'eth_getBlockByNumber',[hn,False]);result['anchor']['block']=bh
    p,errs=proof_set(l2,hn);result['anchor']['proofs']=p;result['errors']+=errs
    break
   except Exception as e:result['errors'].append({'stage':'candidate','index':i,'error':str(e)})
 except Exception as e:result['errors'].append({'stage':'L1','error':str(e)})
 mark(net,result)
 print(net,'L2 responses',len(result['l2']),'L1 responses',len(result['l1']),'anchor',bool(result['anchor']),'errors',result['errors'],flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(max_workers=2) as ex:list(ex.map(collect,NETS))
