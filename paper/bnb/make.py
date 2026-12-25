import itertools
from check import pipeline_trials,steady_trials
"""Render both supplement PDFs. Fonts are provided by the Debian Noto CJK package."""
from check import check, HERE, evidence, followup, components
from check import file_trials, ledger_evidence, PROFILES, AMOUNTS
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
import re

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
kernels=evidence()
timings,native,reuse=followup()
parts=components()
trials,manifest=file_trials()
ram,_=file_trials(memory=True)
suffix,_=file_trials(memory=True,accelerated=True)
disk_suffix,_=file_trials(accelerated=True)
cross=ledger_evidence()
pipe,target,transfer,rust_trial=pipeline_trials()
updated,gates=steady_trials()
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
 units=re.findall(r'[a-zA-Z0-9_.,/+#-]+|.',t) if ja else t.split()
 for v in units:
  b=(a+sep+v).strip() if not ja else a+v
  if pm.stringWidth(b,f,size)>w and a:
   if v[0] in '、。）に': pass
   else:txt(x,y,a,size,col,f);y+=lead;a='';b=v
  a=b
 if a:txt(x,y,a,size,col,f)
 return y
def start(page,heading,tag):
 txt(40,34,'BNB   /   PAYMENT EVIDENCE',10,teal,'H')
 txt(555,34,'RESEARCH SUPPLEMENT    '+('01' if page<=3 else '02' if page<=7 else '03' if page<=12 else '04' if page<=15 else '05')+'     /     25 DEC 2026',9,dim,'H','r')
 rule(40,46,515,teal,1.4)
 txt(40,78,tag,10,teal,'H')
 txt(40,112,heading,21 if ja else 22,ink,'H')
 rule(40,789,515);txt(40,811,'HUSKY    /    INTERNAL RESEARCH     +     OFFLINE MEASUREMENTS',8.2,dim,'H')
 txt(555,811,f'{page}   /   20',9,teal,'H','r')
def label(y,t):txt(40,y,t,14,teal,'H')
def either(a,b):return a if ja else b
def second():
 L=either
 start(4,L('全件受理の追試　入出力ごとの比較','All requests accepted across three interfaces'),'04    /    FOLLOW-UP')
 assert para(141,L('表1と同じ金額列を使用し、昇順の数字IDで10万件を全件受理する。比較のたびに既存SDKの予約処理と新実装を同じ入出力条件で測る。固定額・変動額とも処理時間を10分の1以下にすることを目標とした。','We replayed the two amount sequences from Table 1 with 100,000 ascending numeric IDs. Every request fit. The goal was a tenfold reduction in median time against the SDK within each interface, for both amount sequences.'),11,16)<184
 label(204,L('表2　既存SDKと新実装の比較','Table 2. SDK versus new implementation'))
 txt(40,224,L('時間は中央値 / p95（ms）。倍率は既存と新実装の中央値の比。最大RSSは既存 / 新実装（MiB）。','Median / p95 in ms. Speedup is SDK median divided by new median. Peak RSS in MiB, SDK / new.'),9.8,dim)
 rule(40,236,515,pale,24)
 headers=L(['入出力','金額','既存SDK','新実装','倍率','最大RSS','勝数'],['Interface','Amount','SDK','New','Speedup','Peak RSS','Wins'])
 positions=[45,126,265,368,424,502,551]
 for i,(x,t) in enumerate(zip(positions,headers)):
  txt(x,252,t,9.5,teal,'H','l' if i<2 else 'r')
 for j,(mode,method,interface) in enumerate([
   ('objects','new',L('直接呼出し','Objects')),('json','new','JSON'),
   ('json','bridge',L('JSON変換','JSON bridge')),('binary','new',L('バイナリ','Binary')),
   ('steady','new',L('バイナリ反復','Binary warm'))]):
  for k,kind in enumerate(['fixed','varied']):
   ref=timings[mode,kind,'sdk'];new=timings[mode,kind,method]
   y=276+45*j+21*k
   if k==0:txt(45,y,interface,10,ink,'H')
   txt(126,y,L('固定額','Fixed') if k==0 else L('変動額','Varying'),10)
   for x,z in zip(positions[2:4],[ref,new]):
    txt(x,y,f'{z[0]:.2f} / {z[1]:.2f}',10,ink,'R','r')
   speed=ref[0]/new[0]
   txt(424,y,f'{speed:.2f}x',10,teal if speed>1 else gold,'H','r')
   txt(502,y,f'{ref[2]/1024:.0f} / {new[2]/1024:.0f}',10,dim,'R','r')
   txt(551,y,f'{new[3]}/12',10,dim,'R','r')
  rule(40,y+8,515)
 assert para(508,L('各条件12組。勝数は新実装が速かった組数。p95は最大値。各プロセスで1,000件を3回予備実行し、バイナリ反復だけはさらに本番と同じ10万件を8回実行した。','Each condition used 12 pairs. Wins count faster new runs. Here p95 is the maximum. Each process warmed up on three batches of 1,000. Binary warm added eight runs of the full batch.'),10.2,14.7,col=dim)<551
 label(568,L('同じ表でも測定区間は異なる','What each comparison includes'))
 assert para(592,L('直接呼出しでは、既存SDKは予算の予約、新実装は詳細履歴の生成まで行い、双方の判定を1件1バイトで出力した。JSONでは双方が解析から詳細履歴と受理済み要求の書き出しまでを行う。JSON変換は途中でバイナリを経由する。','For objects, the SDK updates its local budget while the new method constructs detailed history. Both emit one byte per verdict. JSON includes parsing and writing detailed results and accepted rows. The bridge adds a round trip through the binary format.'),10.7,15.5)<641
 assert para(655,L('バイナリは両者ともBPE1を受け取り、元データ、各判定コード、各残額を含むBPR1を返す。初期変換とJSON展開は除く。JSONとバイナリでは既存SDKに出力処理を追加し、各条件で全出力のハッシュ一致を確認した。','Both binary paths read BPE1 and return BPR1 with the input, decision codes and balances. Initial packing and JSON expansion are excluded. For JSON and binary, an adapter adds output handling to the SDK. Output hashes matched within each condition.'),10.7,15.5)<705
 rule(40,716,515,pale,58)
 assert para(737,L('表2の最大倍率はバイナリの固定額9.14倍、変動額7.63倍で、目標の10倍には届かなかった。変動額ではJSON変換が既存SDKより遅かった。C++の追試は5・7頁に示す。','No row in Table 2 reached 10x. Binary led at 9.14x and 7.63x. With varying amounts, the JSON bridge took longer than the SDK. For C++ trials see pages 5 and 7.'),10.8,15.4,54,483)<769
 c.showPage()

def priorities():
 L=either
 start(5,L('12の改良項目と数値処理の測定','Twelve priorities and the numeric stage'),'05    /    IMPLEMENTATION')
 assert para(141,L('順序付きの要求を調べ、各金額と総額が上限に収まれば残額をまとめて求める。条件を満たさない場合は元の順で再判定し、重複や上限超過による保留を処理する。','The reviewer checks ordered requests and computes balances in bulk when all amounts and their total fit. If a guard fails, the general reviewer replays the original order to handle duplicates and holds.'),11.1,16.5)<193
 work=[
  ('バイナリSDK','Binary SDK','単一の規則と32ビットのID・金額を一括で読む。','Read one policy and two columns of 32-bit IDs and amounts.'),
  ('固定額の判定','Fixed amounts','同額を確認し、件数と単価の積を予算と比べる。','Check uniformity. Compare count times amount with the cap.'),
  ('変動額の累積和','Prefix sums','先頭からの累積支出を予算から引く。','Subtract cumulative spending from the starting balance.'),
  ('履歴の圧縮','History storage','固定額は式、変動額は64件ごとの累積額を保存。','Use a formula for fixed amounts or a checkpoint every 64 rows.'),
  ('遅延展開','Lazy expansion','指定行のみを読む。全件展開は別途処理する。','Read one row on demand or expand the entire result.'),
  ('SIMD並列演算','SIMD','AVX2で8件ずつ検査し、4件ずつ累積和を計算。','Check eight lanes and scan four widened amounts with AVX2.'),
  ('ゼロコピー','Borrowed input','整列済みの入力を借用する間は書き換えを禁じる。','Borrow aligned input only while the caller keeps it unchanged.'),
  ('実装の比較','Toolchains','C++とWASMを測定。Rustはコンパイラがなく未検証。','C++ and WASM ran. Rust lacked a compiler and remains untested.'),
  ('IDの重複','Duplicate IDs','長さ優先の厳密な昇順を確認し、崩れれば再判定。','Require strict length-first order or replay the original rows.'),
  ('作業領域の再利用','Scratch memory','再利用する作業領域を最大512 KiBに制限。','Cap the reusable checkpoint workspace at 512 KiB.'),
  ('差分更新','Append','前の履歴を保ち、新しい要求を追加する。','Append new requests while retaining earlier snapshots.'),
  ('Lean証明','Lean proofs','算術モデルの履歴一致を証明。範囲は次ページ参照。','Prove agreement of arithmetic histories within the stated domain.')]
 for i,(a,b,d,e) in enumerate(work):
  y=193+i*20
  rule(40,y-14,515)
  txt(45,y,f'{i+1:02}',9.7,teal,'H')
  txt(69,y,L(a,b),10.7,ink,'H')
  txt(203,y,L(d,e),10.3)
 rule(40,424,515)
 label(446,L('表3　数値処理のみの所要時間','Table 3. Time spent in the numeric stage alone'))
 txt(40,466,L('10万件を31回測定した中央値（ms）。各セルは固定額 / 変動額。','Median of 31 runs of 100,000 rows in ms. Each cell shows fixed / varying amounts.'),10,dim)
 rule(40,476,515,pale,22)
 for x,s in zip([46,302,484],L(['実装','配列を直接利用','入出力のコピー込み'],['Method','Resident arrays','Including I/O copies'])):
  txt(x,491,s,10,teal,'H','l' if x==46 else 'r')
 for j,(impl,title) in enumerate([('scalar','C++  /  scalar'),('avx2','C++  /  AVX2'),('wasm','WebAssembly')]):
  y=513+20*j
  txt(46,y,title,10.7)
  for x,io in [(302,'resident'),(484,'copy')]:
   txt(x,y,' / '.join(f'{kernels[impl,io,a]:.3f}' for a in ['fixed','varying']),10.8,ink,'R','r')
  rule(40,y+6,515)
 assert para(578,L('これらの数値処理はポリシー検証やJSON処理を除く。コピー込みでは入力80万バイトと出力90万バイトを追加転送した。実行順を固定したため、差を転送コストとはみなせない。','These routines exclude policy validation and JSON. Copy mode added 800,000 input bytes and 900,000 output bytes. Fixed test order limits interpretation of the differences.'),10.4,14.6,col=dim)<608
 txt(40,622,L('補足　バイナリ出力領域を双方に事前確保した場合','Matched binary tests with preallocated output on both sides'),12.7,teal,'H')
 rule(40,634,515,pale,21)
 xs=[46,315,514]
 for x,t in zip(xs,L(['実装・測定回','通常の予備実行','追加の予備実行後'],['Method / run','Standard warmup','Extra warmup'])):
  txt(x,648,t,10,teal,'H','l' if x==46 else 'r')
 for j,data in enumerate(reuse):
  y=669+18.5*j
  txt(46,y,['JavaScript','C++   /   1','C++   /   2'][j],10.2)
  for x,mode in zip(xs[1:],['binary','steady']):
   rates=[data[mode,k,'sdk'][0]/data[mode,k,'new'][0] for k in ('fixed','varied')]
   txt(x,y,' / '.join(f'{v:.2f}x' for v in rates),10.2,teal if j else ink,'H' if j else 'R','r')
  rule(40,y+5.3,515)
 assert para(731,L('各12組での既存SDKとの中央値の比を固定額 / 変動額で示す。両者ともBPE1入力を受け、BPR1全体を書き直す。C++で予算判定した両回で10倍を超えた。入力変換、出力領域の確保、JSONへの展開は含まない。','Each pair of ratios compares SDK and candidate medians for fixed / varying amounts across 12 trials. Both read BPE1 and rewrite all of BPR1. C++ exceeded 10x in both runs. Timings exclude input encoding, output allocation and JSON expansion.'),10.4,14.6)<775
 c.showPage()

def proofs():
 L=either
 start(6,L('何を証明し、何をテストしたか','What the proofs and tests establish'),'06    /    VALIDATION')
 label(149,L('全件受理時の残額','Balances when every request fits'))
 assert para(176,L('初期予算を B、1件の上限を S とする。各金額が正で S 以下、かつ総額が B 以下ならば、逐次判定と累積和は各行の受理判定、各残額、最終残額まで一致する。固定額 a では、先頭から k 件の支出は ka となる。','Let B be the initial budget and S the single-request cap. If every amount is positive and at most S, and the total fits B, a prefix scan reproduces each sequential decision, each remaining balance and the final balance. For fixed amount a, spending through row k is ka.'),11.1,16.5)<237
 rule(40,248,515,pale,55)
 txt(54,270,L('変動額','Varying amounts'),11,teal,'H')
 txt(219,270,'R(k) = B - (a(1) + ... + a(k))',11.8,ink,'H')
 txt(54,290,L('固定額','Fixed amounts'),11,teal,'H')
 txt(219,290,'R(k) = B - k a,     k <= floor(B / a)',11.8,ink,'H')
 assert para(328,L('Leanの9定理は自然数上の算術を扱う。途中に保留があっても、元の列と規則を維持し、分割時の残額から後半を再開すれば逐次処理の履歴と一致する。IDと適用範囲の検査は前提とする。','Nine Lean theorems cover natural-number arithmetic. Even with holds, a suffix starting at the saved balance reproduces the sequential history if the prefix and policy are unchanged. Identity and scope checks are assumed.'),11,16.3)<388
 label(404,L('最初の保留で止めると正しい要求を失う','Stopping at the first hold loses valid requests'))
 assert para(430,L('予算5、1件の上限10で、金額7、4、1をこの順に処理する。最初の要求は保留となり、予算は5のまま残る。続く2件は受理でき、残額は1、0となる。','With a budget of 5 and a single cap of 10, consider amounts 7, 4, 1 in order. Holding the first leaves 5. Both later requests fit, leaving 1 and then 0.'),11,16.4)<478
 label(480,L('有限の入力で確かめた範囲','Finite checks against executable references'))
 assert para(504,L('Pythonでは171,864系列で988,284通りの分割を検査。昇順IDの5,632系列、16,142件ではLeanとJavaScriptの判定と残額が一致した。','Python checked 988,284 splits of 171,864 batches. With unique, ordered IDs, Lean and JavaScript agreed on decisions and balances for 16,142 rows in 5,632 batches.'),10.7,15)<529
 assert para(548,L('ゼロ額と単発上限超過の7,740件を除き、既存SDKの予約処理を8,402回呼び出した。事前判定を含めてLeanと一致した。453系列がC++の直接処理を通り、5,626系列はバイナリでも照合した。','After filtering 7,740 zero or over-limit amounts, the adapter made 8,402 SDK reserve calls. Its combined decisions matched Lean. Direct C++ ran on 453 batches. Binary checks covered 5,626 batches.'),10.7,15)<573
 assert para(591,L('別のJavaScript試験では198系列、233,146件で多倍長整数による参照判定と一致した。うち99系列はバイナリでも確認した。数値処理は各実装1,301系列を検査し、有効な458系列を詳細版と照合した。','JavaScript matched an integer reference on 233,146 rows in 198 batches, including 99 binary tests. Each numeric implementation faced 1,301 batches. The 458 valid batches matched the prior detailed reviewer.'),10.7,15)<630
 rule(40,639,515,pale,118)
 txt(54,663,L('証明と実測の限界','Limits of the evidence'),12.3,teal,'H')
 assert para(685,L('Leanの証明は実装の数値表現、形式変換、重複検出や速度を保証しない。7頁のC++版は規則とJSON構文の双方に誤りがあると、規則のエラーを先に返す場合がある。全試験は単一環境で行い、第三者による追試、実利用や送金の実証は含まない。','The proofs do not verify machine arithmetic, codecs, duplicate detection or speed. When both policy and JSON syntax are invalid, the C++ path on page 7 can report the policy error first. All tests were local. Independent reproduction, adoption and live transfers remain untested.'),10.5,15,54,483)<750
 txt(40,776,'verify78/tenfold/    /    measurements.csv    /    qa.json    /    formal/History.lean    /    kernels/report.json',9.3,dim)
 c.showPage()

def json_trials():
 L=either
 start(7,L('JSONの直接処理と履歴の出力コスト','Direct JSON processing and history costs'),'07    /    NATIVE JSON')
 assert para(138,L('同じ10万件を受け取り、全件の残額と受理済み要求を含む同一のJSONを返す。C++版は入力列を直接検査し、検査済みの行を応答にコピーする。対照版はこの処理に既存SDKの予約と支出総額の確認を加えた。','All four methods read the same 100,000 requests and returned identical JSON with each balance and all accepted rows. C++ scanned the input directly and copied validated rows to the output. The control added SDK reservations and a final spend check to that same path.'),10.7,15.1)<181
 label(196,L('表4　同一環境での初回測定と再測定','Table 4. Two runs on the same host'))
 txt(40,215,L('各12組、時間は中央値 / p95（ms）。右2列は固定額 / 変動額。倍率は各回のSDK＋JSON比。','12 pairs per run. Median / p95 in ms. Last two columns show fixed / varying. Each run uses its own SDK baseline.'),9.5,dim)
 xs=[45,249,352,438,550]
 def header(y,cols,positions):
  rule(40,y-15,515,pale,22)
  for i,(s,x) in enumerate(zip(cols,positions)):
   txt(x,y,s,9.8,teal,'H','l' if i==0 else 'r')
 header(240,L(['回・実装','固定額','変動額','最大RSS (MiB)','倍率'],['Run / method','Fixed','Varying','RSS (MiB)','Speedup']),xs)
 for j,data in enumerate(native):
  for i,(method,title) in enumerate([('sdk','SDK + JSON'),('new',L('詳細版JS','Detailed JS')),('control',L('C++とSDK','C++ plus SDK')),('fast',L('C++直接処理','Direct C++'))]):
   y=262+j*79+i*18.5
   txt(45,y,str(j+1)+'    '+title,10.1,ink,'H' if i==3 else 'R')
   values=[data['native',kind,method] for kind in ['fixed','varied']]
   for x,r in zip(xs[1:3],values):txt(x,y,f'{r[0]:.2f} / {r[1]:.2f}',10,ink,'R','r')
   txt(438,y,' / '.join(f'{r[2]/1024:.0f}' for r in values),10,dim,'R','r')
   rates=[data['native',kind,'sdk'][0]/data['native',kind,method][0] for kind in ['fixed','varied']]
   txt(550,y,' / '.join(f'{v:.2f}x' for v in rates),10,teal if i==3 else ink,'H' if i==3 else 'R','r')
  rule(40,y+7,515)
 control=[data['native',kind,'control'][0]/data['native',kind,'fast'][0] for data in native for kind in ['fixed','varied']]
 span=f'{min(control):.2f}–{max(control):.2f}'
 assert para(421,L('両回ともJSONの解析と書き出しを含む比較で10倍を超えた。同じC++処理にSDKを加えた対照版との比は'+span+'倍。単一宛先、昇順の数字ID、指定のキー順で全件が予算内に収まる場合の結果である。','Both runs exceeded 10x including JSON input and output. Against the C++ control the ratio was '+span+'x. All requests fit, with one recipient, ordered decimal IDs and a fixed key order.'),10.5,14.7)<464
 label(482,L('表5　履歴の生成、読み出し、更新を個別に測定','Table 5. Creating, reading and updating history'))
 txt(40,502,L('各8回。工程ごとの時間（ms）と最大RSS（MiB）。各列は固定額 / 変動額。','Eight runs per operation. Time in ms and maximum RSS in MiB. Each cell shows fixed / varying amounts.'),9.8,dim)
 xs=[45,303,428,550]
 header(526,L(['工程','中央値','p95','最大RSS'],['Operation','Median','p95','Peak RSS']),xs)
 ops=[('review','履歴生成','Create history'),('release','作業領域を解放して再生成','Release pool and rebuild'),('encode','バイナリへの変換','Encode input'),
      ('borrow','入力を借用して判定','Review borrowed input'),('copy','入力を複製して判定','Review copied input'),
      ('atAll','全行を順不同で取得','Read all in permuted order'),('materialize','全履歴を順に展開','Expand history in order'),
      ('append','末尾に1,000件追加','Append 1,000 requests')]
 for j,(key,a,b) in enumerate(ops):
  y=548+19.3*j
  txt(45,y,L(a,b),10.1)
  for i,x in enumerate(xs[1:]):
   v=[parts[key,k][i] for k in ['fixed','varied']]
   txt(x,y,' / '.join(f'{z/1024:.0f}' if i==2 else f'{z:.3f}' for z in v),10.2,dim if i==2 else ink,'R','r')
  rule(40,y+6,515)
 assert para(709,L('全件を読むなら順次展開が速かった。変動額での順不同の取得は1件あたり最大64件を再計算する。追加の測定は先頭99,000件の処理を除く。各工程の時間を足して全体の処理時間にはできない。','Sequential expansion was faster. Each varying-amount lookup can rescan 64 rows. Appending excludes the first 99,000 rows. These separate timings cannot be summed to estimate a full run.'),10.5,15)<757
 txt(40,775,'tenfold/    /    native-results.csv    /    native-repeat-results.csv    /    secondary/samples.csv',9.4,dim)
 c.showPage()

def trial_name(profile,kind):
 names=either(['基本','非連番','大整数','混合','複合'],['Base','Sparse','Wide','Mixed','Combined'])
 return names[PROFILES.index(profile)]+either('・',' / ')+either(['固定','変動'],['fixed','varied'])[AMOUNTS.index(kind)]
def section_row(y,xx,items,sz=10):
 rule(40,y-15,515,pale,22)
 for j,(x,t) in enumerate(zip(xx,items)):
  txt(x,y,t,sz,teal,'H','r' if j else 'l')
def trial_summary(data):
 L=either
 pairs=[(p,k) for p in PROFILES for k in AMOUNTS]
 def passes(f,k,key):return all(int(data[f,k,r][key]) for r in (1,2))
 n=sum(passes(*key,'stable') for key in pairs)
 m=sum(passes(*key,'memory') for key in pairs)
 both=sum(passes(*key,'stable') and passes(*key,'memory') for key in pairs)
 if data is trials:
  above=sum(all(float(data[f,k,r]['speed'])>=20 for r in (1,2)) for f,k in pairs)
  intro=L(f'各試験で10万件のJSONを処理した。2回とも中央値で20倍に達したのは10条件中{above}条件。最大RSSは{m}条件で半減した。個別の測定での安定性を含めると速度基準の達成は{n}条件で、両基準の達成は{both}条件だった。',f'Across batches of 100,000 requests, {above} of ten workloads reached 20x by median in both rounds. Peak resident memory fell by at least half in {m}. With pair consistency required, {n} met the speed target and {both} met both targets.')
  title=L('表6　C++版とSDKを使った比較実装の差','Table 6. C++ against the SDK adapter')
 else:
  intro=L(f'同じ入力をメモリに置き、Node.js上で既存SDKを使う処理とC++拡張を比べた。2回とも速度基準を満たしたのは10条件中{n}条件、最大RSSを半減できたのは{m}条件。両方を満たしたのは{both}条件だった。',f'With the same input already in memory, we compared the SDK adapter with a C++ extension inside Node.js. Of ten workloads, {n} met the speed target in both rounds, {m} halved peak resident memory in both, and {both} met both targets.')
  title=L('表8　メモリ上のJSON入力から応答の完成まで','Table 8. From JSON in memory to a complete response')
 assert para(140,intro,11.2,16.2)<186
 label(204,title)
 txt(40,224,L('初回 / 2回目。倍率はSDK側とC++版の中央値の比。各12組のうち20倍以上だった組数を示す。','Round 1 / round 2. Speedup divides SDK median by C++ median. Counts show pairs reaching 20x out of 12.'),9.9,dim)
 xs=[45,258,351,465,550]
 section_row(252,xs,L(['条件','速度比','20倍以上','最大RSS削減率','両基準'],['Workload','Speedup','Pairs at 20x','Peak RSS saved','Both targets']))
 for j,(f,k) in enumerate(pairs):
  y=275+21.5*j
  rows12=[data[f,k,r] for r in (1,2)]
  txt(45,y,trial_name(f,k),10.3,ink)
  speed=passes(f,k,'stable');mem=passes(f,k,'memory')
  vals=[' / '.join(f"{float(r['speed']):.2f}x" for r in rows12),
        ' / '.join(r['wins20'] for r in rows12),
        ' / '.join(f"{float(r['saved_pct']):.1f}%" for r in rows12),
        L('達成','Met') if speed and mem else L('未達','Missed')]
  for x,t,ok in zip(xs[1:],vals,[speed,speed,mem,speed and mem]):
   txt(x,y,t,10.5,teal if ok else gold,'H' if x==550 else 'R','r')
  rule(40,y+7,515,line,1.0 if j%2 else .4)

def file_comparison():
 L=either
 start(8,L('ファイル入出力を含む10条件の比較','Ten workloads with file input and output'),'08    /    FILE TRIALS')
 trial_summary(trials)
 assert para(496,L('速度基準は各回で中央値の比が20倍以上、かつ12組中11組以上が個別にも20倍以上であること。基本の固定額は2回目、変動額は初回が10組にとどまった。最大RSSは各回で比較実装の半分以下を求めた。','Each round requires a median ratio of at least 20x and 11 of 12 pairs at or above 20x. The base case fell one pair short in round 2 for fixed amounts and round 1 for varying amounts. Peak RSS must be at most half the adapter’s maximum in each round.'),10.6,15.5,col=dim)<547
 label(568,L('5種類の入力と2種類の金額列','Five input profiles with two amount sequences'))
 profiles=[
 ('基本','Base','宛先は1件。IDは0からの連番。全件を受理する。','One recipient, IDs from zero, all accepted.'),
 ('非連番','Sparse','宛先は8件。接頭辞付きの間隔の空いたIDを並べ替える。','Eight recipients and permuted, nonconsecutive IDs with a prefix.'),
 ('大整数','Wide','基本条件の金額と各上限を 2^231 + 11 倍にする。','Scale base amounts and caps by 2^231 + 11.'),
 ('混合','Mixed','非連番に再送と宛先違反を加え、予算を総額の71%にする。','Sparse IDs, retries, disallowed recipients and a cap of 71% of total.'),
 ('複合','Combined','大整数と混合を組み合わせ、保留の後も処理を続ける。','Apply the mixed pattern to wide amounts. Continue after each hold.')]
 for i,(a,b,d,e) in enumerate(profiles):
  y=594+23*i
  txt(45,y,L(a,b),10.9,teal,'H')
  txt(149,y,L(d,e),10.6)
  rule(40,y+7,515)
 assert para(718,L('固定額は1、変動額は 1 + (43i mod 97) を基準とした。混合・複合では10件ごとに1件が直前のIDを再利用し、別の1件が許可外の宛先を指定する。全条件でチェーンIDは56、資産は単一の模擬トークンとした。','The fixed amount was 1 and the varying amount was 1 + (43i mod 97) before scaling. In each mixed or combined group of ten, one row repeated the previous ID and another used an unlisted recipient. All workloads used chain ID 56 and one synthetic token.'),10.6,15.5)<771
 c.showPage()

def file_times():
 L=either
 start(9,L('試験ごとの所要時間とメモリ','Timings and memory by round'),'09    /    MEASUREMENT')
 label(144,L('表7　10万件のファイル処理','Table 7. File processing for 100,000 requests'))
 assert para(165,L('各回12組。時間は中央値 / p95（ms）。最大RSS（MiB）と起動込みの中央値（ms）はSDK側 / C++版。','12 pairs per round. Time is median / p95 in ms. Peak RSS in MiB and median wall time in ms show SDK / C++.'),9.9,14,col=dim)<187
 xs=[45,157,255,348,437,550]
 section_row(194,xs,L(['条件','回','SDK側','C++版','最大RSS','起動込み'],['Workload','Run','SDK adapter','C++','Peak RSS','Wall time']),9.8)
 for j,f in enumerate(PROFILES):
  for k,a in enumerate(AMOUNTS):
   for round_no in (1,2):
    q=trials[f,a,round_no]
    y=215+(j*2+k)*38.6+17.5*(round_no-1)
    if round_no==1:txt(xs[0],y,trial_name(f,a),9.95)
    vals=[str(round_no)]+[f"{float(q[z+'_ms']):.2f} / {float(q[z+'_p95']):.2f}" for z in ['sdk','cpp']]
    vals+=[' / '.join(f"{int(q[z+'_KiB'])/1024:.0f}" for z in ['sdk','cpp']),
           ' / '.join(f"{float(q[z+'_wall']):.2f}" for z in ['sdk','cpp'])]
    for x,t in zip(xs[1:],vals):txt(x,y,t,9.9,dim if x in (157,437) else ink,'R','r')
   rule(40,y+6,515)
 label(615,L('計測区間と比較の前提','What the clock includes'))
 assert para(638,L('予備実行なしで毎回プロセスを起動し、順番を交互に変えた。読込開始からJSON処理、書込み、ファイルのクローズ、改名までを測る。起動込みの列はプロセスの起動から終了まで。12標本の順位法p95は最大値に等しい。','Each observation used a fresh process without warmup, alternating method order. Timing started before reading and included JSON processing, writing, closing and renaming. Wall time also includes process startup and exit. With 12 samples, nearest-rank p95 is the maximum.'),10.7,15.5)<682
 assert para(695,L('比較実装はNode.jsで規則、受理済みID、残額を照合し、受理時にSDKの予約処理を呼ぶ。C++版は入力をメモリにマップし、各判定と連続する受理行をまとめて書く。倍率には言語処理系と入出力処理の差も含まれる。','The Node.js adapter checks policy, accepted IDs and a separate balance before calling SDK reserve on accepted rows. C++ maps the input and writes decisions and contiguous accepted rows in groups. Ratios include runtime and file handling differences.'),10.7,15.5)<739
 assert para(751,L('Linuxのメモリ上の /dev/shm を使用。ディスク同期、外部通信、実際の決済は含まない。','The files were on Linux /dev/shm backed by RAM. Tests excluded fsync, networking and real settlement.'),10.1,14,col=dim)<778
 c.showPage()

def memory_comparison():
 L=either
 start(10,L('メモリ上で処理した場合の比較','Processing the same requests in memory'),'10    /    IN-MEMORY TRIALS')
 trial_summary(ram)
 speed=[float(q['speed']) for q in ram.values()]
 saved=[float(q['saved_pct']) for q in ram.values()]
 a=f'{min(speed):.2f}–{max(speed):.2f}'
 b=f'{min(saved):.1f}%–{max(saved):.1f}%'
 peak=lambda f,k,r:f"{float(ram[f,k,r]['cpp_p95']):.2f}"
 pv=peak('base','varied',2)
 pc=peak('combined','fixed',1)
 assert para(495,L(f'表6と同じ基準で速度比は{a}倍、最大RSS削減率は{b}。混合の固定額は約49.1%減で半減に届かなかった。C++版の最も遅い回は基本・変動の2回目が{pv} ms、複合・固定の初回が{pc} msだった。',f'Ratios were {a}x and peak RSS savings were {b}. Mixed fixed amounts saved only 49.1%. The slowest C++ samples reached {pv} ms for base varying amounts in round 2 and {pc} ms for combined fixed amounts in round 1.'),10.5,14.5,col=dim)<535
 label(546,L('出力領域の準備と測定の境界','Output preparation and timing'))
 assert para(569,L('双方とも入力長の3倍に64バイトを加えた出力領域を用意し、先頭の入力長2倍分を書き込んだ。計測はJSON解析から全判定と受理履歴の出力まで。入出力の準備と検査用のファイル保存は時間に含めず、最大RSSは準備分を含む。表6とはプロセス構成も異なる。','Both methods reserved three times the input length plus 64 bytes and touched the first two input lengths. Timing covered JSON parsing through writing all decisions and accepted rows. Setup and file export were excluded. Peak RSS includes setup. Process architecture also differs from Table 6.'),10.7,15.2)<621
 label(642,L('追加試験　ID末尾の数字を使った重複検出','Additional trial using the decimal suffix of each ID'))
 assert para(666,L('8つの宛先を使う3種類の入力で別に測定した。共通接頭辞に続く十進数が先頭に余分なゼロのない 2^26 未満の値なら、ビットマップで受理済みIDを照合する。','A separate trial covered the three profiles with eight recipients. For IDs with one shared prefix and a canonical decimal suffix below 2^26, a bitmap records accepted IDs.'),10.6,15.2)<700
 skeys={(f,k) for f,k,r in suffix}
 passed=lambda f,k,field:all(int(suffix[f,k,r][field]) for r in (1,2))
 s=sum(passed(f,k,'stable') for f,k in skeys)
 m=sum(passed(f,k,'memory') for f,k in skeys)
 z=sum(passed(f,k,'stable') and passed(f,k,'memory') for f,k in skeys)
 first,second=[f"{float(suffix['combined','varied',r]['speed']):.2f}" for r in (1,2)]
 rule(40,697,515,pale,65)
 assert para(716,L(f'追加の6条件中、両回で速度基準を満たしたのは{s}条件、最大RSSを半減したのは{m}条件。複合・変動は同時測定のSDK側に対し{first}倍と{second}倍だったが、20倍に達したのは12組中9組と10組だった。',f'Of six workloads, {s} met the speed target twice and {m} halved peak RSS twice. Combined varying amounts reached {first}x and {second}x against the matched SDK. Only 9 and 10 of 12 pairs reached 20x.'),10.2,14.7,54,483)<755
 txt(40,778,'verify78/twenty/    /    memory/results.csv    /    accelerated/results.csv    /    accelerated/fast.h',9.4,dim)
 c.showPage()

def file_checks():
 L=either
 start(11,L('保留と再送がある場合の検証','Validation with holds and retries'),'11    /    VALIDATION')
 label(148,L('表9　混合条件と複合条件での判定件数','Table 9. Outcomes for mixed and combined workloads'))
 assert para(172,L('各行は1条件10万件の内訳。混合と複合の件数は一致した。すべての保留で予算と受理済みIDを維持する。','Each row describes one 100,000-request workload. Mixed and combined counts agreed. A hold changes neither the remaining balance nor the set of accepted IDs.'),10.7,15.4)<206
 xs=[45,186,289,411,550]
 section_row(225,xs,L(['金額','受理','ID再利用','規則違反','予算超過'],['Amounts','Accepted','Replay','Policy','Budget']))
 for j,k in enumerate(AMOUNTS):
  counts=manifest['mixed-'+k]['counts'];y=250+25*j
  txt(45,y,L('固定額','Fixed') if j==0 else L('変動額','Varying'),11.1)
  for x,key in zip(xs[1:],['accept','replay','policy','budget']):
   txt(x,y,f'{counts[key]:,}',11.1,ink,'R','r')
  rule(40,y+8,515)
 assert para(309,L('先に保留されたIDは再度使える。例えば同じIDで宛先を訂正した場合、最初の要求が保留なら再送分を改めて審査する。先に受理されたIDは、宛先や適用範囲が変わっても重複として扱う。','Only accepted IDs block reuse. A request held for an invalid recipient can be reviewed again under the same ID after correction. A previously accepted ID takes priority even when the recipient or scope changes.'),10.9,16)<352
 label(368,L('Leanで示した19定理と追加試験の11定理','Nineteen Lean theorems plus eleven for the index'))
 assert para(392,L('台帳に関する12定理では、規則と時刻が一定で初期支出が上限以内なら、支出累計と受理済みIDリストを持つモデルと、残額とID照会関数を持つモデルで、判定理由、各残額、最終状態が一致する。途中再開にも対応する。','Twelve ledger theorems assume a fixed policy and clock and initial spending within budget. Tracking spend and accepted IDs or using a balance and a membership function yields the same decision reasons, balances and final state, even after a split.'),10.8,15.5)<440
 assert para(450,L('減算の7定理は繰り下がりと非負の差の正確性を扱う。追加の11定理では、共通接頭辞と十進数の読取りが正しければ、10頁のビットマップの照会結果と受理履歴の完全なIDによる照合が一致する。','Seven theorems cover borrowing and exact nonnegative differences. Eleven more show that the bitmap on page 10 agrees with full ID membership in accepted history, assuming a verified prefix and correctly decoded decimal digits.'),10.6,15)<499
 label(516,L('実装との照合','Checks against running implementations'))
 assert para(541,L('44,325系列で173,895通りの分割を検査した。別の494系列、3,489件では、LeanとJavaScriptの判定理由と残額が一致し、C++のJSON応答がJavaScriptと一致した。ファイル480測定、メモリ480測定、追加288測定の全応答をPythonの整数演算を基準にバイト数とSHA-256で照合した。','Checks covered 173,895 splits of 44,325 batches. In 494 other batches with 3,489 rows, Lean and JavaScript agreed on reasons and balances. C++ matched the JavaScript JSON. Output sizes and SHA-256 digests matched a Python integer reference for all 480 file, 480 in-memory and 288 suffix-index runs.'),10.8,15.7)<605
 rule(40,622,515,pale,125)
 txt(54,647,L('適用上の制約','Limits for integration'),12.6,teal,'H')
 assert para(671,L('C++版はキー順が固定されたJSONと印字可能なASCII文字列を想定する。入力検査とラベルを前提とし、解析処理、機械語、ファイル操作、速度は証明の対象外。別の数値処理試験はC++で4条件を確認し、Rustはコンパイラがなく未検証。第三者の追試と実ネットワーク性能は未確認。','C++ expects fixed JSON key order and unescaped printable ASCII. Proofs assume valid labels and prior checks, excluding parsing, machine code, file operations and speed. Four separate numeric tests ran in C++. Rust lacked a compiler. Independent reproduction and network performance remain untested.'),10.5,15.1,54,483)<737
 txt(40,773,'verify78/twenty/    /    observations.csv    /    results.csv    /    manifest.json    /    formal/Review.lean',9.5,dim)
 c.showPage()

def indexed_file_io():
 L=either
 start(12,L('非連番IDの索引とファイル入出力','Indexed IDs with file input and output'),'12    /    END-TO-END FILE REPLAY')
 pairs=[(f,k) for f in ('sparse','mixed','combined') for k in AMOUNTS]
 def passed(f,k,key):return all(int(disk_suffix[f,k,r][key]) for r in (1,2))
 n=sum(passed(f,k,'stable') for f,k in pairs)
 m=sum(passed(f,k,'memory') for f,k in pairs)
 a=sum(all(float(disk_suffix[f,k,r]['speed'])>=20 for r in (1,2)) for f,k in pairs)
 assert para(148,L(f'8受取先の6条件に絞り、10ページのID索引をファイル入出力でも検査した。2回とも中央値が20倍以上だったのは{a}条件。個別の組を含む速度基準を{n}条件が満たし、最大RSSは{m}条件で半減した。',f'We retested the ID index from page 10 on all six workloads with eight recipients. Median speedup reached 20x in both rounds for {a} workloads. Of the six, {n} passed the consistency test and {m} halved peak resident memory.'),11.5,17)<214
 label(233,L('1条件あたり10万件、各12組を2回測定','100,000 requests per run, two rounds of 12 pairs'))
 txt(40,257,L('左が初回、右が追試。最大RSS削減率は各回の両実装の最大値から算出した。','Round 1 / round 2. Peak RSS savings compare the two process maxima within each round.'),10,dim)
 xs=[45,255,351,477,545]
 section_row(288,xs,L(['条件','速度比','20倍以上の組数','最大RSS削減率','両基準'],['Workload','Speedup','20x wins R1 / R2','Peak RSS saved','Both']))
 for i,(f,k) in enumerate(pairs):
  y=316+25*i
  def twin(field,fmt):return ' / '.join(format(float(disk_suffix[f,k,r][field]),fmt) for r in (1,2))
  ok=passed(f,k,'stable') and passed(f,k,'memory')
  row=[trial_name(f,k),twin('speed','.2f'),twin('wins20','.0f'),twin('saved_pct','.2f')+'%',L('合格','Pass') if ok else L('未達','Miss')]
  for j,(x,t) in enumerate(zip(xs,row)):
   txt(x,y,t,10.5,(teal if ok else gold) if j==4 else ink,'R','r' if j else 'l')
  rule(40,y+8,515)
 label(488,L('測定範囲と対照','What is included'))
 assert para(516,L('入力ファイルを開き、全判定と受理履歴をJSONで一時ファイルに書き出し、名前変更が完了するまでを測った。RAM上のファイルを用い、起動と永続化の待ち時間は除いた。全288測定で出力の長さとハッシュが独立計算に一致した。', 'Timing ran from opening the input to renaming the completed temporary file. The output includes every decision and the ordered list of accepted requests. Files were on a RAM filesystem. Timing excludes startup and durable sync. Output size and digest matched the independent reference in all 288 measurements.'),10.9,16)<599
 rule(40,610,515,pale,131)
 txt(54,635,L('倍率を比較するときの注意','Interpreting the speedup'),12.5,teal,'H')
 assert para(660,L('各行の比較対象は同じ回に測ったSDKと検査用アダプター。IDには共通の接頭辞と正規の十進数の末尾が必要になる。一般の文字列に同じ速度は保証できない。8ページの一般処理や10ページのメモリ上の測定と今回の差から、ファイル書き込みだけの時間は特定できない。','Each ratio uses the SDK adapter timed in that round. The index requires a common prefix and a canonical decimal suffix. Results do not extend to arbitrary strings. The trials on pages 8 and 10 were separate measurements. Differences between their ratios and these results cannot isolate file write time.'),10.6,15.7,54,483)<733
 txt(40,771,'verify78/twenty/accelerated/files/    /    compare.py    /    observations.csv    /    results.csv',9.6,dim)
 c.showPage()

def pipeline_comparison():
 L=either
 start(13,L('ファイル出力と予算判定の並行化','Overlapping file writes and budget checks'),'13    /    ORDERED FILE OUTPUT')
 assert para(147,L('10条件の全てで、既存SDKと検査処理を合わせた時間の中央値は新版の20倍を超えた。2回とも12組中11組以上が20倍に達したのは4条件。非連番IDの全件受理と単一受取先の大整数で、固定額・変動額とも安定基準を満たした。','Median ratios against the SDK adapter exceeded 20x in both rounds for all ten workloads. Four met the stability test of 11 or more wins out of 12 in each round. All-accepted sparse IDs and single-recipient wide amounts passed with both fixed and varying payments.'),11.3,16.8)<210
 xs=[44,225,337,438,550]
 section_row(238,xs,L(['条件','新版の時間 (ms)','対SDK倍率','20倍以上の組数','最大RSS削減'],['Workload','Time (ms)','vs SDK','Wins at 20x','Peak RSS saved']))
 for i,(f,k) in enumerate(itertools.product(PROFILES,AMOUNTS)):
  key=f+'-'+k
  a,b=[pipe[key,r,'review'] for r in (1,2)]
  both=a['stable']==b['stable']=='1'
  def twin(metric,fmt='.2f'):return ' / '.join(format(float(z[metric]),fmt) for z in (a,b))
  items=[trial_name(f,k),twin('ms'),twin('sdk_ratio'),twin('wins20','.0f'),twin('saved_pct','.1f')+'%']
  y=264+23*i
  for j,(x,t) in enumerate(zip(xs,items)):
   txt(x,y,t,10.2,(teal if both else gold) if j==3 else ink,'R','r' if j else 'l')
  rule(40,y+6,515)
 txt(40,500,L('各列は初回 / 追試。1回につき10万件を12組測定。速度比は各実装の中央値の比。','Round 1 / round 2. Each round had 12 pairs of 100,000 requests. Speedups use ratios of medians.'),10,dim)
 label(538,L('同じ入力と出力を保った比較','Matched inputs and complete outputs'))
 assert para(565,L('8〜9ページと同じ入力で、SDK、12ページの旧版、新しい索引の逐次版、新版の4方式を測った。24通りの実行順を1度ずつ使った。RAM上のファイルを開いてから全件の判定・残高・受理履歴を出力し、ファイル名を確定するまでを測定した。起動、永続化の待ち時間、通信は含まない。','We used the same files as on pages 8–9. All 24 orders of four implementations ran once per workload. They were the SDK adapter, the prior indexed executable, a serial control with the new ID router, and the new writer. Timing includes file open, decisions, balances, accepted history and final rename on a RAM filesystem. Startup, durable sync and network operations are excluded.'),10.9,15.7)<661
 assert para(691,L('新版は2,048件ごとに判定結果を渡す。最大8ブロックの待ち行列で出力順を保ち、1本の書き込み処理が384 KiBずつ出力する。大整数の十進変換には16桁単位で並列演算を使う。全入力の検証が終わるまで一時ファイルを出力先に移さない。','The reviewer hands off groups of 2,048 decisions through an eight-block queue. One writer emits ordered chunks of 384 KiB. A vectorized conversion formats 16 decimal places at a time. Only a fully validated batch can replace the target file.'),10.7,15.7,col=dim)<758
 txt(40,777,'verify78/twenty/pipeline/    /    study.py    /    results.csv    /    observations.csv',9.5,dim)
 c.showPage()

def latency_and_transfer():
 L=either
 start(14,L('遅延のばらつきと追加の書き込み試験','Latency variation and a second queue'),'14    /    REPEATED MIXED WORKLOADS')
 assert para(146,L('13ページの10条件を2回ずつ比較した。旧版より新版の中央値が短かったのは20回中18回、絶対偏差の中央値が小さかったのは15回、p95が短かったのは12回。各12組のため、p95は最大値に等しい。','In 20 comparisons against the prior executable on page 13, the new writer lowered the median in 18, median absolute deviation in 15 and p95 in 12. With 12 observations per round, the nearest-rank p95 is the maximum.'),11.1,16)<198
 label(219,L('複合・変動額の遅延  (ms)','Combined varying amounts in milliseconds'))
 xs=[45,250,397,545]
 section_row(251,xs,L(['実装','中央値','絶対偏差の中央値','p95'],['Implementation','Median','Median abs. deviation','p95']))
 def twin(data,key,method,field,digits=2):
  return ' / '.join(format(float(data[key,r,method][field]),f'.{digits}f') for r in (1,2))
 for j,(m,t) in enumerate(zip(['previous','serial','review'],L(['旧版','新版の逐次処理','並行処理'],['Prior','Serial control','Overlapped']))):
  y=277+j*22
  for i,(x,v) in enumerate(zip(xs,[t]+[twin(pipe,'combined-varied',m,f) for f in ('ms','mad','p95')])):
   txt(x,y,v,10.2,ink,'R','r' if i else 'l')
  rule(40,y+6,515)
 label(361,L('追加試験　固定額と変動額の比較','Follow-up trials on both amount patterns'))
 assert para(388,L('8受取先、大整数、拒否混在のまま、金額とIDを変えた。試験Aでは出力を待ち行列にコピーし、試験Bではバッファーを渡す。両試験は別測定で、各行は同じ回のSDKとの比較。各セルは初回 / 追試。','Both trials use eight recipients, wide amounts and mixed decisions. Trial A copies output into a second queue. Trial B transfers buffer ownership. Each row compares against the SDK adapter in its own round. Cells show round 1 / round 2.'),10.5,15.2)<444
 xs=[45,253,365,455,549]
 section_row(472,xs,L(['試験 / ID / 金額','時間 (ms)','倍率','20倍の組数','両基準'],['Trial / IDs / amount','Time (ms)','vs SDK','20x wins','Both']))
 idx=0
 for data,mode,name in [(target,'queued','A'),(transfer,'pool','B')]:
  for profile,k in itertools.product(['combined','utf8'],AMOUNTS):
   key=profile+'-'+k
   ok=all(int(data[key,r,mode][f]) for r in (1,2) for f in ('stable','half'))
   title=name+' / '+('UTF8' if profile=='utf8' else L('数値末尾','Suffix'))+' / '+L('固定' if k=='fixed' else '変動',k)
   items=[title,twin(data,key,mode,'ms'),twin(data,key,mode,'sdk_ratio'),twin(data,key,mode,'wins20',0),L('合格','Pass') if ok else L('未達','Miss')]
   y=497+idx*20
   for i,(x,v) in enumerate(zip(xs,items)):txt(x,y,v,10,(teal if ok else gold) if i==4 else ink,'R','r' if i else 'l')
   rule(40,y+6,515)
   idx+=1
 assert para(678,L('UTF8は日本語や記号などを含む。順序の偏った予備試験は別にし、A・Bで全24順列を使った。Aのコピー方式は固定額・数値末尾で合格したが、Bで同方式を再測定すると8組・11組で未達だった。各試験の合格数は合算しない。','UTF8 includes Japanese and punctuation. The pilot had unbalanced order and stays separate. A and B used all 24 permutations. Retesting the copy method from A in B gave only 8 and 11 wins on fixed suffix IDs. Its earlier pass did not repeat. Counts cannot be pooled.'),10.6,15.2,col=dim)<749
 txt(40,774,'pipeline/    /    audit.csv    /    target/results.csv    /    pool/results.csv',9.5,dim)
 c.showPage()

def extensions():
 L=either
 start(15,L('索引の正しさと検証範囲','Identifier equality and verification scope'),'15    /    CORRECTNESS AND LIMITS')
 label(151,L('文字列を比較して重複を判定','Full-string replay checks'))
 assert para(180,L('共通接頭辞と規定の数値末尾を持つIDにはビットマップを使い、その他は8枠のバケットで管理する。短いタグが一致したら長さと文字列全体を比較し、満杯なら別の集合に記録する。受理時だけIDを登録する。表記が非標準なら一括で既存のJSON処理に戻す。','A fixed classifier uses the bitmap for canonical numeric suffixes. Other IDs go through eight-slot buckets. Matching tags require a full length and byte comparison. A full bucket spills into a separate set. Only accepted IDs enter the index. Noncanonical spelling returns the batch to the original JSON parser.'),11,16.5)<264
 label(287,L('Leanによる追加の39定理','39 additional Lean theorems'))
 assert para(316,L('22定理がバイト列の識別、衝突処理、履歴、順序を保つ分割出力を扱う。10定理が索引の併用を扱う。残る7定理は十進16桁の算術を検証する。数値キーは異なるIDを区別し、振り分けはバッチ内で固定し、出力の順序を保つと仮定する。JSON解析、機械命令、スレッド制御やOSの書き込みは証明対象外。','There are 22 theorems on byte labels, overflow, histories and ordered output, 10 on combining the two indexes and 7 on decimal arithmetic. Proofs assume a fixed classifier, injectivity on numeric hits, and ordered blocks with the same encoders. They do not certify JSON parsing, machine instructions, thread synchronization or OS writes.'),10.9,16.3)<422
 assert para(430,L('索引の照合1,494件でLean、C++、Pythonの結果は一致した。IDの文字列70,157件と、強制衝突を含む445,170回の検索を検査した。独立した統合試験では200,511行が一致した。検証終盤の入力異常12件で出力先は変化しなかった。','All 1,494 index queries agreed across Lean, C++ and Python. The ID helper covered 70,157 strings and 445,170 probes including forced collisions. Integration checks matched on 200,511 rows. Twelve late input failures left the destination unchanged.'),10.6,15.5,col=dim)<505
 label(536,L('RustとC++の同条件試験','Matched Rust and C++ harness'))
 assert para(565,L('同じ入力・出力配列と独立整数計算を使う。ローカル環境にRustコンパイラがないため、下記はC++だけの測定である。10万件、予備4回、実測24回。入力は展開済みでファイルとJSONを含まず、20倍の合否から除外した。','Both kernels have the same buffers and integer oracle. Only C++ was measured because no local Rust compiler was available. Each case used 100,000 decoded requests, four warmups and 24 samples. These timings exclude files and JSON and do not count toward the 20x target.'),10.7,15.5)<633
 xs=[45,283,422,547]
 section_row(657,xs,L(['C++の条件','受理数','中央値 (ms)','p95 (ms)'],['C++ case','Accepted','Median (ms)','p95 (ms)']))
 for i,(key,row) in enumerate(rust_trial['cases'].items()):
  title=L(['固定・全件受理','固定・拒否混在','変動・全件受理','変動・拒否混在'][i],['Fixed, all fit','Fixed, mixed','Varied, all fit','Varied, mixed'][i])
  y=682+i*21
  for j,(x,v) in enumerate(zip(xs,[title,f"{row['counts'][0]:,}"]+[f"{row['ns']['cpp'][f]/1e6:.3f}" for f in ('median','p95')])):
   txt(x,y,v,10.2,ink,'R','r' if j else 'l')
  rule(40,y+6,515)
 txt(40,774,'pipeline/    /    formal/    /    id/    /    rust/    /    replay.sh',9.5,dim)
 c.showPage()

def updated_rows():
 L=either
 start(16,L('試験Aの全12条件で最大RSSを90%以上削減','Peak memory fell by over 90% in all 12 cases'),'16    /    FULL OUTPUT     /     STUDY A')
 assert para(146,L('各回の中央値比は全条件で20倍以上だった。しかし、両回で12組中11組以上が20倍に達する条件はなかった。13頁で合格した非連番と大整数の4条件も、この新版の試験では安定性を確認できなかった。','Every median ratio exceeded 20x in both rounds. No workload reached 20x in at least 11 of 12 pairs in both rounds. This includes the four sparse and wide cases that passed on page 13 with an earlier implementation.'),11.3,16.8)<210
 xs=[44,223,333,435,549]
 section_row(222,xs,L(['条件','中央値 (ms)','対SDK倍率','20倍以上の組数','最大RSS削減'],['Workload','Median (ms)','vs SDK','Wins at 20x','Peak RSS saved']),9.8)
 for i,(f,k) in enumerate(itertools.product(PROFILES+('utf8',),AMOUNTS)):
  key=f+'-'+k
  title=trial_name(f,k) if f!='utf8' else L('混在ID・'+('固定' if k=='fixed' else '変動'),'UTF-8 / '+k)
  data=[updated['A',key,r,'steady'] for r in (1,2)]
  def twin(metric,fmt='.2f'):return ' / '.join(format(float(z[metric]),fmt) for z in data)
  items=[title,twin('ms'),twin('sdk_ratio'),twin('wins20','.0f'),twin('saved_pct','.2f')+'%']
  y=248+22*i
  for j,(x,t) in enumerate(zip(xs,items)):
   txt(x,y,t,9.9,gold if j==3 else teal if j==4 else ink,'R','r' if j else 'l')
  rule(40,y+6,515)
 txt(40,518,L('左が初回、右が2回目。各組10万件。最大RSSは各回12回の最大値どうしを比較。','Round 1 / round 2. Each pair has 100,000 rows. Savings use each process type\'s round maximum.'),9.8,dim)
 label(552,L('メモリを抑えながら全履歴を返す','Returning the full history with less memory'))
 assert para(581,L('受理が続く範囲の両端を32ビットで記録する。入力は最大512 MiBで、10万行なら使用中の区間データは最大400,000バイト。連続した長い区間は入力から一時ファイルに転送する。読み終えたページには解放を勧告し、必要時には同じ不変の入力から読み直す。','We store two 32-bit offsets for each accepted run. At 100,000 rows, live endpoints use at most 400,000 bytes for inputs up to 512 MiB. Long contiguous runs can move directly to the staging file. The OS may release clean input pages and reload them later from the same immutable file.'),10.8,15.5)<666
 assert para(685,L('各条件で4方式の全24順列を実行した。SDK側は予約処理に判定と全履歴出力を加えた参照実装。RAM上で入力を開いてからファイル名の確定までを計測し、起動と検算は除外した。プロセスの最大RSSにはOS全体のページキャッシュを含めない。','Each workload used all 24 orders of four methods. The reference adds checks and full history to SDK reservations. Timing runs from file open to final rename on a RAM filesystem. It excludes startup and verification. Process peak RSS does not measure the system page cache.'),10.7,15.5,col=dim)<754
 txt(40,775,'pipeline/steady/    /    observations.csv    /    results.csv    /    audit.csv',9.5,dim)
 c.showPage()

def updated_tail():
 L=either
 start(17,L('大整数と拒否が混在する変動額決済','Variable amounts with wide balances and holds'),'17    /    LATENCY AND REPLICATION     /     STUDIES A-C')
 assert para(146,L('1バッチ10万件、受理71,005件。重複8,876件、方針違反10,000件、予算超過10,119件を区別した。全件で理由、残額と受理履歴を出力した。表中のp95は各回12標本の最大値。測定の遅い回も含む。','Each batch has 71,005 admissions, 8,876 replays, 10,000 policy holds and 10,119 budget holds. We retained every decision and all accepted entries. The nearest-rank p95 is the maximum of 12 samples per round. No slow sample was removed.'),11.1,16.5)<215
 xs=[44,222,347,456,550]
 section_row(229,xs,L(['試験・方式','中央値 (ms)','p95 (ms)','対SDK倍率','20倍以上'],['Test / method','Median (ms)','p95 (ms)','vs SDK','20x wins']),9.6)
 tests=[('A','combined','pool'),('A','combined','steady'),('A','utf8','pool'),('A','utf8','steady'),('B','combined','steady'),('B','combined','pace'),('B','utf8','steady'),('B','utf8','pace'),('C','opaque','pool'),('C','opaque','steady')]
 for i,(tag,key,m) in enumerate(tests):
  title=tag+'   '+{'combined':L('複合','Prefix'),'utf8':L('混在ID','UTF-8'),'opaque':L('数字なし','No digits')}[key]+' / '+m
  data=[updated[tag,key+'-varied',r,m] for r in (1,2)]
  def twin(metric,fmt='.2f'):return ' / '.join(format(float(z[metric]),fmt) for z in data)
  items=[title,twin('ms'),twin('p95'),twin('sdk_ratio'),twin('wins20','.0f')]
  y=256+23*i
  for j,(x,t) in enumerate(zip(xs,items)):
   txt(x,y,t,9.7,teal if j==0 else ink,'R','r' if j else 'l')
  rule(40,y+6,515,line,1.15 if i%2 else .45)
 label(507,L('3つの実験を別々に評価','Three separate comparisons'))
 assert para(534,L('Aでは前版のpoolと新版のsteadyを比較した。混在IDで中央値は両回とも短くなった。複合・変動額は初回の中央値がわずかに悪化し、2回目のp95も悪化した。改善は負荷により異なる。','A compares the prior pool with steady. Both UTF-8 medians fell. For the common prefix, the first median and the second p95 rose slightly. The improvement depends on the workload.'),10.8,15.5)<602
 assert para(613,L('Bはsteadyを再測定し、検証済みの受取先と金額を再利用するpaceを比較した。出力ページも192 KiBから256 KiBに変えたため、差を再利用の効果だけに帰属させない。Cは数字を含まない多言語IDで文字列全体の照合を測った。','B repeats steady against pace, which reuses validated recipients and amounts. Its output pages also change from 192 to 256 KiB, so the effect of reuse is not isolated. C measures full-key lookup on multilingual identifiers without digits.'),10.7,15.5)<680
 def count(tag,method,metric):return sum(int(a[metric]) for a in gates if (a['study'],a['method'])==(tag,method))
 items=[f'{tag} {m}   {count(tag,m,"stable20")}/{n}    {count(tag,m,"rss90")}/{n}' for tag,m,n in [('A','steady',12),('B','steady',12),('B','pace',12),('C','steady',2)]]
 txt(40,704,L('各方式の安定20倍合格数と最大RSS 90%削減合格数を順に示す。','Per implementation, the first count is stable 20x and the second is peak RSS savings of at least 90%.'),10,dim)
 rule(40,718,515,pale,31)
 for j,item in enumerate(items):txt(45+j*128,738,item,9.3,teal,'H')
 txt(40,775,'pipeline/steady/    /    pace/results.csv    /    opaque/results.csv    /    audit.csv',9.5,dim)
 c.showPage()

def updated_scope():
 L=either
 start(18,L('ID照合と出力の同値性','Equivalence of lookup and output'),'18    /    LEAN AND IMPLEMENTATION CHECKS')
 label(153,L('任意のIDで一致を判断する条件','What makes two identifiers equal'))
 assert para(182,L('共通の末尾形式に当てはまらないIDは、最初の数字列の前後と先頭ゼロの数で最大8種類に分ける。数値が2の22乗以上、数字がない、64バイトを超える、登録枠が足りない場合には完全一致索引を使う。タグだけでは判定しない。受理したIDだけが重複になる。','Outside the existing suffix index we group keys by the bytes before and after the first digit run and the number of leading zeroes. Up to eight shapes use separate bits. A value of at least 2^22, no digits, more than 64 raw bytes or a full shape table routes new shapes to exact lookup. Tags alone cannot decide equality. Only admissions count as replays.'),10.8,15.8)<279
 label(304,L('追加した57定理の適用範囲','Scope of the 57 new Lean theorems'))
 items=[
  ('20',L('連続区間と履歴の復元','Run boundaries and history'),L('受理した行を順序通りに選んだバイト列と区間の再生結果が一致する。','Packed intervals replay the bytes of accepted rows in order.')),
  ('19',L('IDの復元と索引の安定性','Key recovery and stable addresses'),L('先頭ゼロを復元し、枠が埋まった後の退避先や再試行時の一致を示す。','Leading zeroes survive recovery. Overflow and retries keep a stable address.')),
  ('09',L('完全一致索引','Exact membership'),L('衝突時に最大32枠を調べ、退避集合を含めて受理履歴の所属と照合する。','A probe of up to 32 slots plus spill lookup recovers committed membership.')),
  ('09',L('検証した文字列の再利用','Validated token reuse'),L('固定方針の下で、衝突や上書きがあっても再解析の結果と消費位置に一致する。','With a fixed policy, collisions and overwrites preserve results and the cursor.'))]
 for i,(n,t,b) in enumerate(items):
  y=340+50*i
  txt(43,y,n,14,teal,'H')
  txt(81,y,t,11.2,ink,'H')
  txt(81,y+18,b,10.1,dim)
  rule(40,y+28,515)
 assert para(557,L('決定的に復元できる分割、文字列全体の照合、後続の入力に依存しないトークン、同じ符号化を仮定した。C++の構文解析・機械語・スレッド制御・OS全体の証明は含まない。523バッチでLeanとC++の5,468区間が一致した。','Assumptions include deterministic reversible splitting, exact comparisons, self-contained tokens and identical encoders. These proofs do not certify the C++ parser, machine code, threads or OS. Lean and C++ agreed on 5,468 spans across 523 batches.'),10.7,15.5)<633
 label(655,L('再現性と残る制約','Reproduction and remaining limits'))
 assert para(683,L('5試験の4,416出力で、独立に計算した長さとSHA-256を照合した。実験は単一環境の合成入力による。Rustのローカル検査はコンパイラ不在を報告した。両言語を同条件で測る手順を追加し、Rustは未測定のまま扱う。','All 4,416 outputs matched independently calculated lengths and SHA-256 digests. These are synthetic workloads on one host. A local probe found no Rust compiler. The paired harness now checks the native toolchain before measurement. Rust remains unmeasured.'),10.7,15.5)<760
 txt(40,775,'pipeline/steady/    /    formal/    /    shape/    /    key/    /    pace/formal/    /    rust/',9.5,dim)
 c.showPage()

def complete_panel():
 L=either
 start(19,L('先読み版の全14条件を再測定','Testing one implementation on all 14 cases'),'19    /    COMPLETE PANEL    /    STUDY E')
 measures=[row for row in gates if row['study']=='E' and row['method']=='ahead']
 assert len(measures)==14
 wins,rf,med=[sum(int(r[k]) for r in measures) for k in ['stable20','rss90','median20']]
 assert para(145,L(f'先読み版を全14条件で試した。両回の中央値が20倍以上だったのは{med}条件、各回12組中11組以上も満たしたのは{wins}条件。ピークRSSを両回で90%以上減らしたのは{rf}条件。固定額と変動額は別々に判定した。',f'The same executable reached a median ratio of at least 20x in both rounds in {med} of 14 cases. Of these, {wins} also had at least 11 wins in each round. Peak RSS fell by at least 90% in both rounds in {rf} cases. Fixed and variable amounts count separately.'),11,16.3)<210
 xs=[43,220,331,436,550]
 section_row(222,xs,L(['条件','中央値 (ms)','対SDK倍率','20倍以上の組数','最大RSS削減'],['Workload','Median (ms)','vs SDK','Wins at 20x','Peak RSS saved']),9.8)
 for i,g in enumerate(measures):
  key=g['case']
  f,k=key.split('-')
  if f in PROFILES:title=trial_name(f,k)
  else:title={'utf8':L('混在ID','UTF-8'),'opaque':L('数字なし','No digits')}[f]+L('・'+('固定' if k=='fixed' else '変動'),' / '+k)
  data=[updated['E',key,r,'ahead'] for r in (1,2)]
  def twin(metric,fmt='.2f'):return ' / '.join(format(float(z[metric]),fmt) for z in data)
  items=[title,twin('ms'),twin('sdk_ratio'),twin('wins20','.0f'),twin('saved_pct','.2f')+'%']
  y=248+21*i
  for j,(x,t) in enumerate(zip(xs,items)):
   col=ink
   if j in (3,4):col=teal if int(g['stable20' if j==3 else 'rss90']) else gold
   txt(x,y,t,9.9,col,'R','r' if j else 'l')
  rule(40,y+6,515)
 txt(40,554,L('初回 / 2回目。各回12組のうち20倍以上の組数と、最大RSSどうしで計算した削減率を表示。','Round 1 / round 2. Wins are out of 12. Memory savings compare the maximum RSS values in each round.'),9.6,dim)
 label(591,L('ファイルの内容から処理方式を決定','Dispatch by input properties'))
 assert para(619,L('ポリシーの金額上限が18桁を超え、残りの入力が1 MiB以上なら先読みする。最大4ブロックに各1,024件の解析結果を保持する。受理済みIDと残額の書き換えは、入力順に処理する1本のスレッドに限定した。','The reviewer reads ahead when a policy bound exceeds 18 digits and at least 1 MiB remains. Up to four blocks hold 1,024 parsed rows each. One consumer updates the accepted ID set and balance in the original order.'),10.8,15.7)<684
 assert para(707,L('小さい金額ではsteadyと同じ経路を使う。基準は各回の丸め前の値で判定し、過去の最良値は混ぜない。SDK側も含めて入力、出力項目、実行順の設計は16頁と同じ。','Small amounts follow the steady path. Gates use unrounded values within each round. No earlier best result carries forward. Both sides follow the file and ordering protocol on page 16.'),10.6,15.5,col=dim)<762
 txt(40,776,'pipeline/steady/confirm/    /    trial_final.py    /    panel.csv    /    observations.csv',9.5,dim)
 c.showPage()

def replication():
 L=either
 start(20,L('先読みと遅い回の再現性','Read-ahead and slow batches'),'20    /    REPEATABILITY    /    STUDIES D AND E')
 assert para(146,L('複合、混在ID、数字なしは金額と受理パターンを共通にした。下表は変動額のみ。Dの後に消費側のメモリ確保が失敗した場合の停止処理を追加し、Eで再測定した。各回のp95は最大値で、実運用での上限を表さない。','The three cases share the same amounts and decisions. Only varying payments are shown. After D, we added a stop on consumer allocation failure and repeated the test as E. The p95 is the maximum here and does not bound production latency.'),11,16.5)<205
 xs=[44,228,345,455,549]
 section_row(224,xs,L(['試験・方式','中央値 (ms)','p95 (ms)','対SDK倍率','20倍以上'],['Test / method','Median (ms)','p95 (ms)','vs SDK','20x wins']),9.5)
 for i,(key,tag,m) in enumerate(itertools.product(('combined','utf8','opaque'),('D','E'),('steady','ahead'))):
  title=tag+'   '+{'combined':L('複合','Prefix'),'utf8':L('混在ID','UTF-8'),'opaque':L('数字なし','No digits')}[key]+' / '+m
  data=[updated[tag,key+'-varied',r,m] for r in (1,2)]
  def twin(metric,fmt='.2f'):return ' / '.join(format(float(z[metric]),fmt) for z in data)
  items=[title,twin('ms'),twin('p95'),twin('sdk_ratio'),twin('wins20','.0f')]
  y=249+21*i
  for j,(x,t) in enumerate(zip(xs,items)):
   txt(x,y,t,9.7,teal if j==0 else ink,'R','r' if j else 'l')
  rule(40,y+6,515,line,1.2 if i%4==3 else .45)
 label(529,L('再現性の判定','Did the result repeat?'))
 gu=[next(x for x in gates if (x['study'],x['case'],x['method'])==(tag,'utf8-varied','ahead')) for tag in ('D','E')]
 assert gu[0]['stable20']=='1'
 g=gu[1]
 terms=(g['wins1'],g['wins2'])
 assert para(556,L(f'混在ID・変動額が20倍を超えたのはDで11 / 11組、Eで{terms[0]} / {terms[1]}組。'+('両試験で安定基準を満たした。' if g['stable20']=='1' else 'Dの安定基準合格はEで再現しなかった。')+'任意の文字列分布で20倍とは結論できない。',f'UTF-8 with varying amounts reached 20x in 11 / 11 pairs in D and {terms[0]} / {terms[1]} in E. '+('It passed in both studies.' if g['stable20']=='1' else 'The stability result in D did not repeat in E.')+' The evidence does not support a 20x guarantee for arbitrary strings.'),10.9,15.5)<626
 label(649,L('処理順序についての追加8定理','Eight more theorems on ordering'))
 assert para(679,L('Leanで逐次処理と先行検査の一致を示した。同じ解析済み行を1度ずつ順に渡す前提で、重複の判定を最優先し、残額・保留理由・受理履歴・応答順序を維持する。共通の57定理と合わせて65定理。メモリ確保失敗時の出力保護は実装試験で確認した。','Lean proves agreement with serial review if the same parsed rows arrive once in order. Replay takes precedence. Balances, hold reasons, history and response order agree. Together with page 18, this adds 65 theorems. A separate fault-injection test checked that allocation failure preserved the destination.'),10.7,15.5)<758
 txt(40,777,'pipeline/steady/    /    overlap/formal/    /    overlap/check.sh    /    confirm/panel.py',9.5,dim)
 c.showPage()

def render(lang):
 global c,ja
 ja=lang=='JA';L=either
 c=canvas.Canvas(str(HERE/('BNB_Payment_Evidence_'+lang+'.pdf')),pagesize=(W,H),invariant=True,pageCompression=1)
 c.setTitle(L('決済予算の一括判定における処理時間の比較','Batch budget review for agent payments'))
 c.setAuthor('Husky | Internal research')
 start(1,L('決済予算の一括判定における処理時間の比較','Batch budget review for agent payments'),'01    /    RESULTS')
 txt(555,78,L('最新の結果は19–20頁','Latest results on pp. 19-20.'),9.5,teal,'H','r')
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
 txt(541,455,L('追試は4・5・7頁','See pp. 4, 5, 7'),9.5,teal,'H','r')
 assert para(482,L('固定額・変動額の両方で、10万件の処理時間の中央値を既存SDKより短くする。各判定の理由、残予算、受理済み要求を従来どおり返し、基準実装との一致を確認する。判定のみを返す軽量版は別に測る。順位と合わせてp95と最大メモリ使用量を示す。','For both fixed and varying amounts, target lower median time than upstream for 100,000 fully accepted requests. Preserve the full output, including reasons, remaining balances and accepted rows. Require exact agreement with the indexed reference. Measure any compact interface separately. Report p95 and peak memory alongside the median.'),11.1,16.5,54,483)<574
 label(615,L('追試と対象範囲','Reproduction and scope'))
 assert para(641,L('研究用リポジトリの paper/bnb で下記を実行すると、固定した結果を再集計できる。試験の再実行には別途SDKの固定ソースが必要。実資金、署名、チェーンの確定性、実ネットワークでの性能は対象外。','Run the command below in paper/bnb to check the archived tables. Repeating the benchmark also requires the pinned SDK sources. No funds, signing, chain finality or live network performance were tested.'),10.8,15.8)<711
 txt(40,728,'python3 -B check.py',11,teal,'H')
 txt(40,750,'trials.csv   /   summary.csv   /   pins.json   /   measure.py',10,dim)
 txt(40,770,'BNB Agent SDK   ·   bnb-chain/bnbagent-sdk   ·   9ccb752beeaabe699810aac748e028dac965d247'.replace('·','/'),9.4,dim)
 c.showPage()
 second()
 priorities()
 proofs()
 json_trials()
 file_comparison()
 file_times()
 memory_comparison()
 file_checks()
 indexed_file_io()
 pipeline_comparison()
 latency_and_transfer()
 extensions()
 updated_rows()
 updated_tail()
 updated_scope()
 complete_panel()
 replication()
 c.save()
for lang in ('EN','JA'):render(lang)
