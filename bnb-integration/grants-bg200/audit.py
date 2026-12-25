import csv,glob,collections,re,sys
from kb.scan import grams,norm
meta={
'V':('Dev','viem/EIP1186','ヘッダ・口座・レシートの正常例と欠損例','根拠のない検証済み表示0、期待等級と一致'),
'C':('Dev','EthereumJS','同一証拠集合1/16/256件の無圧縮版','復元一致と全費用表。復元不能は拒否、増加も報告'),
'P':('Pay','Request/viem','整数請求台帳と手計算した正常・境界・取消履歴','割当先・残額・保留理由の期待値一致、二重確定0'),
'R':('Dev','BSC/Dataflow','中断しない逐次再生と各境界での中断','復帰状態一致または欠落明示、黙示的な消失0'),
'D':('Privacy','Nym','識別子を埋めた模擬注文1000件、対策なしと比較','指定観測者への漏出数と識別率、失敗経路を報告'),
'Q':('Dev','viem/EIP1898','3提供元の応答と1取得元のみの対照','誤った確定0、未判定数・待ち時間を併記'),
'A':('AI','Safe','模擬支出規則と許可・拒否・境界提案','規則表との不一致0、実送信なし'),
'X':('Pay','BSC/opBNB','56と204の模擬履歴を独立再生した台帳','誤帰属0、欠落時の保留と理由が一致'),
'F':('Dev','Mathlib/Lamport','有限2請求・3イベントから任意長へ、前提を明記','最小反例またはLean証明と公理監査、有限試験だけは保留'),
'B':('Dev','Node','素朴版と提案版、同一入力・同一環境3回以上','結果同一を先に確認し生値・中央値と退行を記録')}
old=[]
for p in sorted(glob.glob('data/*.tsv')+['kb/catalog.tsv']):
 if p=='data/23.tsv':continue
 for r in csv.DictReader(open(p),delimiter='\t'):
  q=' '.join(r.get(k,'') or '' for k in ['name','context','case','question','statement']).strip()
  if q:old.append((p,r.get('id') or r['theme']+'-'+r['model'],q))
for p in sorted(glob.glob('data/v*.md')):
 for v,z in re.findall(r'^\*\*(VCH-\d+-\d+)(.*?)(?=^\*\*VCH-|^#|\Z)',open(p).read(),re.M|re.S):
  old.append((p,v,z.strip()))
print(len(old))
idx=collections.defaultdict(list);sizes=[]
def add(i,s):
 g=grams(s);sizes.append(len(g))
 for t in g:idx[t].append(i)
for i,(_,_,q) in enumerate(old):add(i,q)
cnt=collections.Counter();rows=[]
for l in open('topics'):
 c,k,*qs=l.strip().split('|');assert len(qs)==5
 for s in qs:
  cnt[c]+=1;u='BG-'+c+'%02d'%cnt[c];w,o,b,a=meta[c]
  q=(s+'ことは可能か？' if c not in 'FB' else (s+'か？' if c=='F' else s+'際にどの条件で優劣が変わるか？'))
  if c=='B':q='評価項目「'+s+'」について、どの入力条件で優劣が変わるか？'
  rows.append((u,k,s,q,w,o,b,a))
assert list(cnt.values())==[25,20,30,20,25,15,15,15,20,15]
assert len({x[2] for x in rows})==200
for i,x in enumerate(rows):add(i+len(old),x[2])
with open('out/questions.tsv','w') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow('id case question wishlist overlap baseline acceptance nearest_file nearest dice peer peer_dice status'.split())
 for j,(u,k,s,q,wl,o,b,a) in enumerate(rows):
  gs=grams(s);hits=collections.Counter(i for t in gs for i in idx[t] if i!=len(old)+j)
  def best(local):
   return max([(2*h/(len(gs)+sizes[i]),i) for i,h in hits.items() if (i>=len(old))==local] or [(0,0)])
  d,i=best(False);e,h=best(True);p,v,z=old[i]
  assert d<1 and e<1
  state='REUSE_TEST'
  if u[3] in 'CDR' or u.startswith('BG-F'):state='REVIEW_DELTA'
  if k=='経路障害':state='REUSE_PW'
  w.writerow([u,k,q,wl,o,b,a,p,v,round(d,3),rows[h-len(old)][0] if e else '-',round(e,3),state])
  if e>.44 or d>.32:print(u,s,v,round(d,2),rows[h-len(old)][0],round(e,2))
