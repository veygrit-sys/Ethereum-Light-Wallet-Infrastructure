from collect import *
from verify import verify_set,header
p=OUT/'testnet-latest-proof.json';d=json.loads(p.read_text());url=NETS['testnet'][0]
a=[r for r in d['latest'] if r['method']=='eth_getBlockByNumber'];proof=next(r for r in d['latest'] if r['method']=='eth_getProof')
lo,hi=(int(r['result']['number'],16) for r in a);need(0<=hi-lo<=32,'bounded search')
target=m.digest(m.binary(proof['result']['accountProof'][0]))
with cf.ThreadPoolExecutor(max_workers=4) as pool:
 fs=[pool.submit(rpc,url,'eth_getBlockByNumber',[hex(n),False]) for n in range(lo,hi+1)]
 headers=[]
 for f in fs:
  try:headers.append(f.result())
  except Exception as e:d['errors'].append(str(e))
d['searched_headers']=headers
for b in headers:
 h=b['result']
 if m.binary(h['stateRoot'],32)!=target:continue
 try:
  header(m,h);q={**proof,'params':[PASSER,[],h['number']]}
  results,errors=verify_set(m,h,[q]);need(results and not errors,'path mismatch')
  d['matched_header']=h;d['verified_paths']=results;break
 except Exception as e:d['errors'].append(str(e))
p.write_text(json.dumps(d,separators=(',',':'))+'\n')
print(d.get('verified_paths'),d['errors'])
