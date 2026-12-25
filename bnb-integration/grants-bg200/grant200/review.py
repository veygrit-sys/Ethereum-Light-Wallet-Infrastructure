from pathlib import Path
import csv,unicodedata,re,collections
P=Path(__file__).resolve().parent
def norm(s):return re.sub(r'\W','',unicodedata.normalize('NFKC',s).lower())
def grams(s):
 s=norm(s);return {s[i:i+2] for i in range(len(s)-1)}
parent=list(csv.DictReader(open(P.parent/'grant150/deliver/acceptance300.tsv'),delimiter='\t'))
old=[(x['id'],x['question']) for x in parent]
# Scope: previously audited research snapshots (see 150k source-check manifest).
for f in sorted((P.parent/'data').glob('*.tsv'))+[P.parent/'kb/catalog.tsv']:
 for x in csv.DictReader(open(f),delimiter='\t'):
  q=next((x.get(k) for k in ('question','statement','title','name') if x.get(k)),None)
  id=x.get('id') or x.get('model')
  if q and id:old.append((f.name+':'+id,q))
for f in sorted((P.parent/'data').glob('v*.md')):
 for id,s in re.findall(r'^\*\*(VCH-\d+-\d+)(.*?)(?=^\*\*VCH-|^#|\Z)',f.read_text(),re.M|re.S):old.append((f.name+':'+id,s))
g=[grams(q) for _,q in old];cnt=collections.Counter();r=[]
keys={x['parent'] for x in parent}
for l in (P/'tasks.txt').read_text().splitlines():
 theme,par,q,fixture,base,accept=l.split('|');assert par in keys
 cnt[theme]+=1;id=f'G200-{theme}{cnt[theme]:02}'
 a=grams(q);s,j=max((2*len(a&b)/max(1,len(a)+len(b)),i) for i,b in enumerate(g))
 r.append([id,theme,par,q,fixture,base,accept,old[j][0],round(s,4),'REUSE_OR_DELTA','Dev/Pay' if theme=='A' else 'Privacy/AI' if theme=='B' else 'RWA/Dev' if theme=='C' else 'Dev/Oracle','PENDING'])
assert cnt==dict.fromkeys('ABCD',20)
assert len({norm(x[3]) for x in r})==80
with (P/'tasks80.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow('id theme parent question fixture baseline acceptance nearest dice status wishlist verification'.split());w.writerows(r)
with (P/'peer.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['id','peer','dice','review'])
 for i,x in enumerate(r):
  a=grams(x[3]);s,j=max((2*len(a&grams(y[3]))/max(1,len(a)+len(grams(y[3]))),k) for k,y in enumerate(r) if k!=i)
  w.writerow([x[0],r[j][0],round(s,4),'SHARE_FIXTURE' if s>=.4 else 'PARENT_REUSE'])
print('prior rows',len(old),'tasks',len(r),cnt)
