from pathlib import Path
import re,csv,json
assert __debug__
rows=list(csv.DictReader(open('milestones.tsv'),delimiter='\t'))
assert len(rows)==10
assert sum(int(r['USD']) for r in rows[:6])==150000
assert sum(int(r['USD']) for r in rows[6:])==50000
assert sum(int(r['hours']) for r in rows)==2000
tables={}
for lang in ['EN','JA']:
 text=Path(f'FORM_{lang}.md').read_text()
 fields=re.findall(r'^## (\d\d) (.+?)\n(.*?)(?=\n## |\Z)',text,re.M|re.S)
 assert [int(n) for n,_,_ in fields]==list(range(1,20))
 lengths=[len(v.strip().encode('utf-16-le'))//2 for n,name,v in fields]
 assert 0<lengths[0]<=255 and min(lengths)>0 and max(lengths)<=2000
 assert fields[4][2].strip()=='200000'
 assert all('[' in fields[i-1][2] or '［' in fields[i-1][2] for i in [4,11,12,13,14,15,16,17,18,19])
 tables[lang]=lengths
print(tables)
print('Source field list provided by applicant. No online validation or submission. Outstanding confirmations in 04 and 11–19.')
