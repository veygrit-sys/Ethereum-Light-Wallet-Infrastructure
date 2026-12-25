import csv,re,collections,sys
from pathlib import Path
R=Path(__file__).resolve().parent
out=R
# CLI: BG200 question TSV, directory containing bg24.md, Ethereum-research.md, Veygrit-Research.md
if len(sys.argv)!=3: raise SystemExit('usage: python extract.py BG200.tsv BG24_INPUT_DIR')
question_path=Path(sys.argv[1]); inputs=Path(sys.argv[2])
rows=[]
def add(parent,domain,question,case,baseline,accept,source,wishlist,classification):
 rows.append([f'G150-{len(rows)+1:03}',parent,domain,question,case,baseline,accept,source,wishlist,classification,'PENDING'])
mapping={'V':'integration','C':'memory','P':'safety','R':'integration','D':'safety','Q':'chain','A':'adoption','X':'chain','F':'formal','B':'speed'}
for r in csv.DictReader(open(question_path),delimiter='\t'):
 add('BG200:'+r['id'][3:],mapping[r['id'][3]],r['question'],r['case'],r['baseline'],r['acceptance'],'questions.tsv; '+r['nearest_file']+':'+r['nearest'],r['wishlist'],r['status'])
for p in [inputs/'bg24.md',inputs/'Ethereum-research.md',inputs/'Veygrit-Research.md']:
 s=p.read_text()
 for m in re.finditer(r'^### (BG-[ABCD]\d+)　([^\n]+)(.*?)(?=^### |^## |\Z)',s,re.M|re.S):
  id,q,body=m.groups()
  def value(k):return re.search(r'^- '+k+'　([^\n]+)',body,re.M).group(1)
  add('BG24:'+id[3:], {'A':'safety','B':'integration','C':'adoption','D':'formal'}[id[3]],q,value('入力'),value('対照'),value('判定・記録'),p.name+':'+id,{'A':'Dev','B':'Dev','C':'Pay','D':'DeFi'}[id[3]],'REUSE_BG24')
assert len(rows)==224,len(rows)
parents={r[1] for r in rows}
for line in (R/'extras.txt').read_text().splitlines():
 domain,parent,case,*qs=line.split('|')
 assert len(qs)==4
 assert parent in parents or parent.startswith('BFR-GRANT-'), parent
 for q in qs:
  baseline='親IDの固定入力・既存参照計算と比較'
  accept={'formal':'仮定・命題・反例を明記しLeanコンパイルと公理監査または未確認を記録','speed':'同一入力・正解一致を前提に時間とRSSを冷温別に3回以上記録','memory':'全送受信量・最大保持量と復元一致を記録、退行も報告','oss':'対象版・同一入力・出力差と適用範囲を記録、未対応を明示','adoption':'再現コマンド、入力・期待値、失敗時の扱いを記録'}.get(domain,'正常例・負例・境界例と期待値を固定、誤確定0、保留数と理由を報告')
  add(parent,domain,q,case,baseline,accept,'parent reference','Dev' if domain!='adoption' else 'Pay','ACCEPTANCE_SUBTASK')
assert len(rows)==300 and len({x[3] for x in rows})==300
assert all(all(x for x in r) for r in rows)
with (out/'acceptance300.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow('id parent domain question case baseline acceptance source wishlist classification status'.split());w.writerows(rows)
print(collections.Counter(r[2] for r in rows),collections.Counter(r[8] for r in rows))
