from collect import *
from verify import verify_set,header
# Tag-based proof query and adjacent headers. Try only once; no arbitrary account data.
net='testnet';url=NETS[net][0];data={'network':net,'latest':[],'errors':[]}
try:
 h1=rpc(url,'eth_getBlockByNumber',['latest',False]);data['latest'].append(h1)
 p=rpc(url,'eth_getProof',[PASSER,[],'latest'])
 h2=rpc(url,'eth_getBlockByNumber',['latest',False]);data['latest']+=[p,h2]
 # A tag is not a block binding: try only observed headers and require cryptographic path match.
 for h in (h1['result'],h2['result']):
  try:
   p2={**p,'params':[PASSER,[],h['number']]}
   v,e=verify_set(m,h,[p2])
   if v and not e:data['matched_header']=h;data['verified_paths']=v;break
  except Exception as e:data['errors'].append(str(e))
except Exception as e:data['errors'].append(str(e))
(OUT/'testnet-latest-proof.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
print(data.get('verified_paths',[]),data['errors'])
