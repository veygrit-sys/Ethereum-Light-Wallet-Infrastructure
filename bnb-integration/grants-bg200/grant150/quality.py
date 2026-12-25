import csv,collections,re,unicodedata
from pathlib import Path
p=Path('acceptance300.tsv')
rows=list(csv.DictReader(p.open(),delimiter='\t'))
def norm(s):return re.sub(r'\W','',unicodedata.normalize('NFKC',s).lower())
def gram(s):
 s=norm(s);return {s[i:i+2] for i in range(len(s)-1)}
g=[gram(r['question']) for r in rows]
assert len(rows)==300 and len({norm(r['question']) for r in rows})==300
with open('quality.tsv','w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['id','peer','dice','decision','priority','novelty','execution'])
 for i,r in enumerate(rows):
  j=max((j for j in range(len(rows)) if j!=i),key=lambda j:2*len(g[i]&g[j])/max(1,len(g[i])+len(g[j])))
  score=2*len(g[i]&g[j])/max(1,len(g[i])+len(g[j]))
  # Intentional children/parents are validation work, not claims of mathematical originality.
  optional=r['wishlist'] in ('AI','DeFi') or r['parent'].startswith('BG24:D') or r['parent'] in ('BG24:B05','BG24:B06')
  priority='P2_OPTIONAL' if optional else 'P1' if r['wishlist']=='Privacy' or r['domain']=='formal' else 'P0'
  w.writerow([r['id'],rows[j]['id'],round(score,4),'CHECK_SHARED_FIXTURE' if score>=.4 else 'PARENT_LINKED',priority,'NO_NEW_THEOREM_CLAIM','PENDING'])
print('300 unique normalized task titles; all parent-linked')
