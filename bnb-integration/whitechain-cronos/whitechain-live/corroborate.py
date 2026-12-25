"""Secondary public RPC corroboration only, not a consensus or execution proof."""
from collect import *
from verify import header
URLS={'mainnet':'https://eth.llamarpc.com','testnet':'https://rpc.sepolia.org'}
for net,url in URLS.items():
 result={'network':net,'endpoint':url,'matches':False,'independent_consensus':False}
 try:
  a=json.loads((OUT/(net+'-super.json')).read_text())['anchor'];need(a,'missing super anchor')
  old=a['l1_header']['result'];expected=NETS[net][3]
  chain=rpc(url,'eth_chainId',[]);need(scalar(chain)==expected,'wrong L1')
  f=rpc(url,'eth_getBlockByNumber',['finalized',False]);b=rpc(url,'eth_getBlockByNumber',[old['number'],False])
  need(int(f['result']['number'],16)>=int(old['number'],16),'secondary finalized height too low')
  need(header(m,b['result'])==header(m,old),'L1 block hash disagreement')
  result.update(matches=True,chain=chain,finalized=f,block=b)
 except Exception as e:result['error']=str(e)
 (OUT/(net+'-secondary.json')).write_text(json.dumps(result,separators=(',',':'))+'\n');print(net,result['matches'],result.get('error'))
