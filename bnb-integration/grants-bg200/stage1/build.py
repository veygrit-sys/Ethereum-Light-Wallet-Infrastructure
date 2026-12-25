from pathlib import Path
Path('BNB_Review.html').write_text('''<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Payment Review · BNB Chain</title>
<style>*{box-sizing:border-box}body{background:#f4f5f1;color:#142a30;font:16px/1.6 system-ui;margin:0}main{max-width:850px;margin:auto;padding:5vw 20px}header{display:flex;justify-content:space-between;font:bold 12px monospace;letter-spacing:1px}h1{font-size:clamp(26px,5vw,42px);line-height:1.2}section{padding:24px;background:white;border-radius:15px;margin:18px 0}label{display:block;font-weight:600}select,input{font:inherit;padding:10px;width:100%;background:#f7f9fa;border:1px solid #bcc9cb;border-radius:8px;margin:5px 0 14px}article{background:#102e34;color:white;padding:24px;border-radius:15px}strong{color:#ffda63;font-size:25px}small{color:#49646b}code{overflow-wrap:anywhere}button{padding:8px 15px;border:none;background:#ffda63;border-radius:8px;font-weight:bold}summary,button{cursor:pointer}</style>
<main><header>VEYGRIT RESEARCH · 01 <button id="lang">English</button></header>
<h1 id="title"></h1><p id="intro"></p><section>
<label id="a" for="chain"></label><select id="chain"><option value="56">BSC · 56</option><option value="204">opBNB · 204</option></select>
<label id="b" for="scenario"></label><select id="scenario"></select>
<label id="c" for="amount"></label><input id="amount" value="100" inputmode="numeric"><small id="bill"></small></section>
<article aria-live="polite"><strong id="result"></strong><p id="why"></p><code id="data"></code></article><p id="foot"></p>
<details><summary>Benchmark · Node 24.24.0</summary>1,000 synthetic invoices × 1,000 events · 3 runs per mode · median wall time including index build. Linear 194.88 ms / indexed 6.64 ms. Shared process, synthetic inputs, no RPC. Independent expected labels, shared decision logic.</details></main><script>
'''+Path('reconcile.mjs').read_text().replace('export function','function')+'''
const $=id=>document.getElementById(id)
let en=false
function paint(){
 const pick=(ja,eg)=>en?eg:ja
 const t=(id,j,e)=>$(id).textContent=pick(j,e)
 t('lang','English','日本語');t('title','入金をどの請求に結び付けるか','Which invoice matches?')
 t('intro','合成データで、入金候補と要確認の境界を試せます。','Explore the boundary between a candidate and manual review.')
 t('a','請求先ネットワーク','Invoice network');t('b','検証ケース','Scenario');t('c','観測金額（最小単位）','Observed amount in base units')
 t('bill','請求 A · 100単位 ／ 申告されたIDは無視','Invoice A · 100 units / Self-reported ID ignored')
 t('foot','オフライン試作。候補は入金確定や出荷許可を意味しません。実際の送金や外部通信はありません。','Offline simulation. A candidate is not settlement or shipment authorization. No transfers or external requests.')
 const s=$('scenario'),i=Math.max(0,s.selectedIndex)
 s.replaceChildren(...pick(['単一請求','同じ宛先に請求が2件','同一ログを再受信','取消ログが到着','異なるネットワーク','異なるトークン','別の送金も到着','承認待ち','同一ログの内容が矛盾'],['Single invoice','Two invoices share recipient','Duplicate event','Removed event','Wrong network','Wrong token','Second transfer','Pending','Conflicting event']).map(x=>new Option(x)))
 s.selectedIndex=i;run()
}
function run(){
 const b={id:'A',chain:+$('chain').value,to:'0x'+'1'.repeat(40),token:'0x'+'2'.repeat(40),units:'100'}
 const e={...b,id:'B',units:$('amount').value,tx:'0x'+'a'.repeat(64),log:0,status:'observed'}
 const i=$('scenario').selectedIndex,bs=[b],es=[e]
 if(i===1)bs.push({...b,id:'B'})
 if(i===2)es.push(e)
 if(i===3)es.push({...e,status:'removed'})
 if(i===4)e.chain=260-e.chain
 if(i===5)e.token=b.to
 if(i===6)es.push({...e,log:1})
 if(i===7)e.status='pending'
 if(i===8)es.push({...e,to:b.token})
 let a;try{a=reconcile(bs,es)}catch{a=[{state:'invalid'}]}
 const k=a[0].state
 $('result').textContent=en?k.toUpperCase():({candidate:'照合候補 A',ambiguous:'保留 · 請求を特定できません',under:'不足',over:'過払い',unmatched:'対象外',multiple:'保留 · 複数の入金',pending:'観測待ち',conflict:'保留 · 内容が矛盾',removed:'取消 · 再確認',invalid:'正の整数を入力してください'})[k]
 $('why').textContent=(en?'Invoices / events / candidates':'請求数 ／ ログ数 ／ 候補数')+'　'+[bs.length,es.length,a.filter(x=>x.state==='candidate').length].join(' / ')
 $('data').textContent=a.map(x=>x.state).join(' · ')
}
$('lang').onclick=()=>{en=!en;paint()};document.oninput=run;paint()
</script></html>''')
