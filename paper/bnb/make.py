"""Render both supplement PDFs. Fonts are provided by the Debian Noto CJK package."""
from check import check, HERE
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont as RLFont
from reportlab.lib.colors import HexColor
from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from io import BytesIO
from pathlib import Path
import math

def font():
 src=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',fontNumber=0)
 cmap=src.getBestCmap()
 chars=set(Path(__file__).read_text())|set('0123456789.%')
 assert all(ord(k) in cmap for k in chars if ord(k)>127),[k for k in chars if ord(k)>127 and ord(k) not in cmap]
 used={ord(k):cmap[ord(k)] for k in chars if ord(k) in cmap}
 names=['.notdef']+sorted(set(used.values()))
 fb=FontBuilder(1000,isTTF=True)
 fb.setupGlyphOrder(names);fb.setupCharacterMap(used)
 glyphs={}
 gs=src.getGlyphSet()
 for name in names:
  pen=TTGlyphPen(None);gs[name].draw(Cu2QuPen(pen,1,reverse_direction=True));glyphs[name]=pen.glyph()
 fb.setupGlyf(glyphs)
 fb.setupHorizontalMetrics({n:src['hmtx'][n] for n in names})
 fb.setupHorizontalHeader(ascent=1000,descent=-280)
 fb.setupNameTable({'familyName':'ResearchEmbedded','styleName':'Regular','psName':'ResearchEmbedded-Regular','licenseDescription':src['name'].getDebugName(13) or 'SIL Open Font License 1.1'})
 fb.setupOS2(sTypoAscender=1000,sTypoDescender=-280,usWinAscent=1170,usWinDescent=300)
 fb.setupPost()
 b=BytesIO();fb.save(b);b.seek(0)
 pm.registerFont(RLFont('JP',b))
font()
for name,file in [('R','Regular'),('H','Bold')]:
 pm.registerFont(RLFont(name,'/usr/share/fonts/truetype/liberation/LiberationSans-'+file+'.ttf'))
ink='#142D3A';dim='#425966';teal='#007560';gold='#9C4C16';pale='#E8F3EF';line='#D6E2E4'
W=595;H=842
rows=check()
def txt(x,y,t,size=11,col=ink,f='R',align='l'):
 if not t.isascii():f='JP'
 c.setFont(f,size);c.setFillColor(HexColor(col))
 w=pm.stringWidth(t,f,size)
 assert (x+w<=W-20 if align=='l' else x-w>=15),(x,y,t)
 (c.drawString if align=='l' else c.drawRightString)(x,H-y,t)
def rule(x,y,w,col=line,h=.65):
 c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def para(y,t,size=11.6,lead=18,x=40,w=515,col=ink):
 f='JP' if ja else 'R'; a='';sep='' if ja else ' '
 for v in list(t) if ja else t.split():
  b=(a+sep+v).strip() if not ja else a+v
  if pm.stringWidth(b,f,size)>w and a:
   if v[0] in '、。）に': pass
   else:txt(x,y,a,size,col,f);y+=lead;a='';b=v
  a=b
 if a:txt(x,y,a,size,col,f)
 return y
def start(page,heading,tag):
 txt(40,34,'BNB   /   PAYMENT EVIDENCE',10,teal,'H')
 txt(555,34,'RESEARCH SUPPLEMENT    01     /     25 DEC 2026',9,dim,'H','r')
 rule(40,46,515,teal,1.4)
 txt(40,78,tag,10,teal,'H')
 txt(40,112,heading,21 if ja else 22,ink,'H')
 rule(40,789,515);txt(40,811,'HUSKY    /    INTERNAL RESEARCH     +     OFFLINE MEASUREMENTS',8.2,dim,'H')
 txt(555,811,f'{page}   /   3',9,teal,'H','r')
def label(y,t):txt(40,y,t,14,teal,'H')
def either(a,b):return a if ja else b
def render(lang):
 global c,ja
 ja=lang=='JA';L=either
 c=canvas.Canvas(str(HERE/('BNB_Payment_Evidence_'+lang+'.pdf')),pagesize=(W,H),invariant=True,pageCompression=1)
 c.setTitle(L('決済予算の一括判定における処理時間の比較','Batch budget review for agent payments'))
 c.setAuthor('Husky | Internal research')
 start(1,L('決済予算の一括判定における処理時間の比較','Batch budget review for agent payments'),'01    /    RESULTS')
 assert para(148,L('AIエージェントの支出要求を10万件ずつ処理し、既存SDKと履歴を残す最適化版を比較した。金額を固定しても変えても、すべて予算内に収まると既存SDKが速く、後半の半数が上限を超えると最適化版が速かった。','We compared a session budget tracker with a batch reviewer that retains decision history. At 100,000 requests, the upstream SDK was faster when all requests fit. The optimized reviewer was faster when the second half exceeded the budget. Both patterns held with constant and varying amounts.'))<228
 label(241,L('図1　受理条件ごとの処理時間','Figure 1. Time by acceptance pattern'))
 txt(40,263,L('各12回の中央値、単位はミリ秒。短いほど速い。','Median of 12 runs in milliseconds. Shorter is faster.'),10,dim)
 for x,t,color in [(40,L('既存SDK','Upstream SDK'),gold),(196,L('最適化版','Optimized reviewer'),teal)]:
  rule(x,281,15,color,8);txt(x+21,289,t,10,ink,'H')
 for j in range(4):
  r=rows[4+j];y=309+j*62
  rule(40,y,515)
  txt(40,y+20,L('固定額' if j<2 else '変動額','Fixed' if j<2 else 'Varying'),11.5,ink,'H')
  txt(40,y+40,L('全件受理' if j%2==0 else '後半50%拒否','All accepted' if j%2==0 else 'Last 50% held'),10,dim)
  for k,(v,col) in enumerate([(r[4],gold),(r[6],teal)]):
   w=v*2.31;rule(154,y+11+20*k,w,col,10);txt(161+w,y+20+20*k,f'{v:.2f}',10,col,'H')
 rule(40,557,515)
 assert para(579,L('比較対象はBNB Agent SDKの予約処理と、本研究の索引付き予算判定。全実装は同じ入力順を使う。大小の差は実装全体の処理時間で、拒否操作だけの費用ではない。','The reference is the reserve operation in BNB Agent SDK. All implementations receive the same request order. The bars include the complete timed batch, so they cannot isolate the cost of handling a rejection.'),10,15,col=dim)<632
 rule(40,641,515,pale,118)
 txt(54,669,L('運用への示唆','Implication for integration'),13,teal,'H')
 assert para(694,L('少額の決済がすべて受理されるサービスでは、照合結果を残す処理の負担を見積もる必要がある。導入時は実際の受理率、金額分布、再送順序に合わせて再測定する。今回の結果だけでは、処理時間が逆転する拒否率は求められない。','A service in which most requests fit should budget for the extra work of retaining decisions. Repeat the measurement with the intended acceptance rate, amount distribution and retry order. Two acceptance levels cannot locate the crossover point.'),11,17,54,483)<750
 c.showPage()
 start(2,L('金額と受理条件を分けて比較する','Separating amounts from acceptance'),'02    /    EXPERIMENT')
 assert para(145,L('前回の試験では金額の分布と受理件数が同時に変化した。そこで、固定額と変動額の両方を全件受理と半数拒否の条件で再測定した。各条件で同じデータを既存SDK、従来の索引版、最適化版に与えた。','The earlier comparison changed both the amount distribution and the number of requests accepted. We tested all four combinations. The upstream SDK, the previous indexed reviewer and its optimized version processed identical data within each condition.'))<214
 label(229,L('表1　10万件の一括処理','Table 1. Processing 100,000 requests'))
 txt(40,250,L('時間は中央値 / p95（ms）。右端は最適化版が既存SDKより速かった組数。','Times are median / p95 in ms. Last column counts pairs in which the optimized reviewer beat the SDK.'),10,dim)
 positions=[40,248,374,487,550]
 headers=L(['金額・受理率','既存SDK','従来の索引版','最適化版','組数'],['Amount / rate','Upstream SDK','Previous index','Optimized','Pairs'])
 rule(40,264,515,pale,27)
 for i,(x,s) in enumerate(zip(positions,headers)):
  txt(x+5 if i==0 else x,282,s,10,teal,'H','r' if i else 'l')
 for j,r in enumerate(rows[4:]):
  y=310+29*j
  txt(45,y,(L('固定額','Fixed') if j<2 else L('変動額','Varying'))+ ('   100%' if j%2==0 else '   50%'),10.8)
  for i in range(3):
   txt(positions[i+1],y,f'{r[4+i]:.2f} / {r[7+i]:.2f}',10.6,ink,'R','r')
  txt(550,y,str(r[-1])+' / 12',10.6,dim,'H','r')
  rule(40,y+10,515)
 assert para(435,L('各条件につき12回。p95は順位法で求めたため、この標本では最大値に等しい。実運用の遅延分布は推定できない。','Each condition has 12 observations per method. The nearest-rank p95 is the maximum here. These samples do not estimate production tail latency.'),10,15,col=dim)<470
 label(491,L('試験設計と判定基準','Design and reference decisions'))
 assert para(518,L('要求番号 i は0から始め、金額は固定額で1、変動額で 1 + (43i mod 97) とした。1件あたりの上限は97。累積予算を先頭の10万件または5万件の金額合計とした。全額が正であるため、期待される受理範囲は指定した先頭部分に限られる。全144測定で判定列はこの期待値と一致した。','For index i starting at zero, the amount was 1 or 1 + (43i mod 97). The local single-request limit was 97. The budget equaled the total for the first 100,000 or 50,000 requests. All amounts were positive, so exactly this prefix should fit. All 144 measured decision sequences matched that reference.'),11.2,17)<607
 label(634,L('測定範囲','Timing boundary'))
 assert para(660,L('Node.js 24.24.0の新規プロセスで毎回1,000件を3回予備実行した。3実装の全6順列を各2回使い、条件の実行順も交代させた。計測区間は予算初期化から判定列の生成まで。入力生成と外部通信を除外し、単一の数値アドレスに限って正規化を代替した。','Each Node.js 24.24.0 process ran three untimed batches of 1,000. Each of the six method orders occurred twice, with rotating condition order. Timing covered budget initialization through decision-vector creation. Inputs were prepared ahead of time. A numeric-address shim replaced normalization for one token. No network calls ran.'),11.2,17)<766
 c.showPage()
 start(3,L('判定の一致と性能目標','Correctness and performance targets'),'03    /    INTERPRETATION')
 label(149,L('比較できること','What the comparison measures'))
 assert para(176,L('既存SDKの予約処理は上限超過時に例外を送出する。自作の索引版は要求IDの再利用や規則の適用範囲を確認し、受理済み要求と各判定を保持する。これらの実装差が混在するため、順位の逆転を例外やキャッシュの効果だけで説明できない。','The upstream reserve method throws an exception when a request exceeds the cap. The local reviewers check policy scope and reused request IDs, and retain accepted rows and decisions. These differences prevent attributing the ranking reversal solely to exception handling or caching.'),11.35,17)<265
 label(278,L('既存の検査記録との関係','Relation to the archived checks'))
 assert para(305,L('従来の索引版と最適化版は、先行する混合試験39,229件で判定、保留理由、残予算が一致した。別の全走査方式とは39,212件で受理と保留が一致したが、再利用を先に調べるかどうかで6,103件の保留理由が異なった。既存SDKとの境界試験24件では、ゼロ額の4件のみ既存側が受理し、自作側が保留した。','In the prior mixed test, 39,229 local results matched the indexed baseline, including reasons and remaining amounts. A separate full scan agreed on 39,212 accept or hold decisions. It used a different replay-check priority, yielding 6,103 different hold reasons. In 24 upstream edge cases, four zero amounts were accepted by the SDK and held locally. The other 20 agreed.'),11.25,17)<416
 rule(40,428,515,pale,153)
 txt(54,455,L('次の目標　全件受理でも既存SDKより短時間で処理する','Faster review when every request fits is the next target'),13,teal,'H')
 assert para(482,L('固定額・変動額の両方で、10万件の処理時間の中央値を既存SDKより短くする。各判定の理由、残予算、受理済み要求を従来どおり返し、基準実装との一致を確認する。判定のみを返す軽量版は別に測る。順位と合わせてp95と最大メモリ使用量を示す。','For both fixed and varying amounts, target lower median time than upstream for 100,000 fully accepted requests. Preserve the full output, including reasons, remaining balances and accepted rows. Require exact agreement with the indexed reference. Measure any compact interface separately. Report p95 and peak memory alongside the median.'),11.1,16.5,54,483)<574
 label(615,L('追試と対象範囲','Reproduction and scope'))
 assert para(641,L('研究用リポジトリの paper/bnb で下記を実行すると、固定した結果を再集計できる。試験の再実行には別途SDKの固定ソースが必要。実資金、署名、チェーンの確定性、実ネットワークでの性能は対象外。','Run the command below in paper/bnb to check the archived tables. Repeating the benchmark also requires the pinned SDK sources. No funds, signing, chain finality or live network performance were tested.'),10.8,15.8)<711
 txt(40,728,'python3 -B check.py',11,teal,'H')
 txt(40,750,'trials.csv   /   summary.csv   /   pins.json   /   measure.py',10,dim)
 txt(40,770,'BNB Agent SDK   ·   bnb-chain/bnbagent-sdk   ·   9ccb752beeaabe699810aac748e028dac965d247'.replace('·','/'),9.4,dim)
 c.showPage()
 c.save()
for lang in ('EN','JA'):render(lang)
