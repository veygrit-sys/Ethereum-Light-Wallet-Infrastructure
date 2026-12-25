"""Build million-row deterministic replay from real pinned archived Ethereum proofs.
Values repeat; they are not unique blockchain events or payment authorizations.
"""
import sys,pathlib,json,gzip,hashlib,struct
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'phase3'))
from proof_batch import PINS,records,load,need
def main():
 root,src,out=map(pathlib.Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=True)
 m=load(root);values=[];heights=[];proofs=0
 for n,h in PINS.items():
  p=src/(n+'.json.gz');b=p.read_bytes();need(hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==h,'archive hash')
  for row in records(p):
   heights.append(m.check_header(row));proofs+=m.verify_each(m.binary(row['header']['stateRoot'],32),row['accounts'])
   for a in row['accounts']:
    values.append(int(a['balance'],16));values.extend(int(s['value'],16) for s in a['storageProof'])
 need(proofs==len(values)==357,'proof count')
 n=1_000_000;mask=(1<<256)-1
 # Exact balance/slot uint256 replay; narrow workload explicitly transforms the same values.
 need(all(0<=x<=mask for x in values),'range')
 q,r=divmod(n,len(values));total=q*sum(values)+sum(values[:r]);wide_budget=min(mask,total//2)
 narrow=[x%1001 for x in values];narrow_budget=(q*sum(narrow)+sum(narrow[:r]))//2
 for mode,vals,sz,limit in [('wide',values,32,wide_budget),('narrow',narrow,4,narrow_budget)]:
  p=out/(mode+'.bin');arr=[x.to_bytes(sz,'little') for x in vals]
  with p.open('wb') as f:
   block=b''.join(arr)
   for _ in range(q):f.write(block)
   f.write(b''.join(arr[:r]))
  left=limit;h=hashlib.sha256();accepted=0;buf=bytearray()
  for i in range(n):
   a=vals[i%len(vals)];ok=a<=left
   if ok:left-=a;accepted+=1
   buf.append(ok)
   if len(buf)==65536:h.update(buf);buf.clear()
  h.update(buf)
  print(json.dumps({'mode':mode,'rows':n,'archived_blocks':len(heights),'verified_paths':proofs,'distinct_source_values':len(set(values)),'budget_hex':format(limit,'x'),'data_sha256':hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),'expected_flags_sha256':h.hexdigest(),'accepted':accepted,'remaining_hex':format(left,'x'),'derivation':'exact archived values repeated' if mode=='wide' else 'archived values modulo 1001, repeated'}))
if __name__=='__main__':main()
