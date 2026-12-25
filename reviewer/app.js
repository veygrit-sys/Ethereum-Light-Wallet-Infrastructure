const el=id=>document.getElementById(id)
const buttons=[...document.querySelectorAll('nav button')]
buttons.forEach((b,i)=>b.onclick=()=>buttons.forEach((a,j)=>{
 a.setAttribute('aria-pressed',String(i===j))
 document.querySelectorAll('section')[j].hidden=i!==j
}))
const fmt=x=>x.toLocaleString('en-US')
const stats=items=>'<div class="stats">'+items.map(([k,v])=>'<div><small>'+k+'</small><b>'+v+'</b></div>').join('')+'</div>'
function bars(rows){
 const max=Math.max(...rows.map(x=>x[1]),0.0001)
 return rows.map(([k,v],i)=>'<div class="line">'+k+'<strong>'+fmt(v)+'</strong></div><div class="track"><div class="fill '+(i?'':'gray')+'" style="width:'+v*100/max+'%"></div></div>').join('')
}
function download(f,data){
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([data],{type:f.endsWith('csv')?'text/csv':'application/json'}))
 a.download=f;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
let last=null,version=0
function reset(){
 version++;last=null;el('save').disabled=el('csv').disabled=true
 el('status').textContent='Ready';el('output').textContent='Run to refresh results.'
 el('fileBox').hidden=el('kind').value!=='custom';el('count').disabled=!el('fileBox').hidden
}
document.querySelectorAll('aside input,aside select').forEach(x=>x.onchange=reset)
const ordered=v=>v.slice().sort((a,b)=>a-b)
const median=v=>(ordered(v)[v.length/2-1]+ordered(v)[v.length/2])/2
async function runLocal(){
 reset()
 const ticket=version
 el('run').disabled=true;el('status').textContent='Running'
 try{
  await new Promise(r=>setTimeout(r,25))
  const kind=el('kind').value,chain=+el('chain').value,fault=el('fault').value,ids=el('ids').value
  let custom=null
  if(kind==='custom'){
   const f=el('file').files[0]
   if(!f||f.size>1000000)throw Error('Select a JSON file up to 1 MB.')
   try{custom=JSON.parse(await f.text())}catch{throw Error('Invalid JSON. Use an array such as [1,2,3].')}
   if(!Array.isArray(custom))throw Error('Expected a JSON array.')
  }
  if(ticket!==version)return
  const n=custom?custom.length:+el('count').value
  const {p,rows}=fixture(chain,kind,n,ids,fault,custom)
  const expected=reference(p,rows)
  compare(expected,candidate(p,rows,0))
  const samples=[[],[]]
  for(let i=0;i<6;i++){
   const seen=[]
   for(const j of i%2?[1,0]:[0,1]){
    const fn=j?candidate:reference,t=performance.now()
    seen[j]=fn(p,rows,0)
    samples[j].push(performance.now()-t)
   }
   compare(seen[0],seen[1])
  }
  const accepted=expected.reserved.length
  if(fault==='all'&&accepted!==n)throw Error('Unexpected rejection')
  const times=samples.map(median)
  last={chain,kind,n,fault,ids,accepted,held:n-accepted,samplesMs:{reference:samples[0],candidate:samples[1]},mismatches:0,commit:report.sdk.source.commit,measuredUTC:new Date().toISOString(),browser:navigator.userAgent,customValuesIncluded:false}
  el('output').innerHTML=stats([['Accepted',fmt(accepted)],['Held',fmt(n-accepted)],['Differences',0]])+'<h2>Median time · ms</h2>'+bars([['BigInt reference',times[0]],['Review candidate',times[1]]])+
  '<div class="note">'+fmt(n)+' decisions checked per pair. '+(n>accepted?'Final decision: '+(expected.results.at(-1).reason||'accepted')+'.':'All rows accepted.')+' No signing or RPC calls.</div><p>Device timings · 6 pairs. See SDK comparison for the separate Node benchmark.</p>'
  el('status').textContent='Outputs match';el('save').disabled=el('csv').disabled=false
 }catch(err){if(ticket===version){el('status').textContent='Not verified';el('output').textContent=err.message}}
 finally{el('run').disabled=false}
}
el('run').onclick=runLocal
el('save').onclick=()=>download('local.json',JSON.stringify(last,null,2))
el('csv').onclick=()=>download('local.csv','chain,amount,rows,scenario,ids,accepted,held,pair,reference_ms,candidate_ms\n'+last.samplesMs.reference.map((v,i)=>[last.chain,last.kind,last.n,last.fault,last.ids,last.accepted,last.held,i+1,v,last.samplesMs.candidate[i]].join(',')).join('\n'))
el('raw').onclick=()=>download('sdk.json',JSON.stringify(report.sdk,null,2))
for(const timing of ['core','io']){
 let h='<h2>'+(timing==='core'?'In memory':'JSON input and output')+'</h2><div class="scroll"><table><tr><th>Amount / method</th><th>Runs</th><th>Median ms</th><th>p95 ms</th><th>Peak MiB</th></tr>'
 for(const kind of ['unit','varied'])for(const m of ['sdk','sdk-detailed','new']){
  const a=report.sdk.raw.filter(x=>x.includeIO===timing&&x.method===m&&x.amountKind===kind)
  if(!a.length)continue
  const t=a.map(x=>x.ms)
  h+='<tr><td>'+(kind==='unit'?'Fixed':'Variable')+' · '+({sdk:'SDK reserve','sdk-detailed':'SDK + adapter',new:'Candidate'})[m]+'</td><td>'+t.length+'</td><td>'+median(t).toFixed(3)+'</td><td>'+Math.max(...t).toFixed(3)+'</td><td>'+(Math.max(...a.map(x=>x.peakKiB))/1024).toFixed(1)+'</td></tr>'
 }
 el('sdk').innerHTML+=h+'</table></div><p></p>'
}
el('sdk').innerHTML+='<div class="note">The candidate lost to reserve alone for both workloads. Against the detailed adapter it won both in-memory cases and fixed JSON, but lost variable JSON. No 10× result.</div>'
function proof(){
 const q=+el('retry').value,a=report.cases[el('block').value],F=191843
 el('prob').textContent=q+'%'
 const wins=[0,1].map(i=>a.filter(r=>r[i]*100+q*F<100*F).length)
 el('proof').innerHTML=stats([['Raw wins',wins[0]+' / 64'],['Padded wins',wins[1]+' / 64']])+bars([['Full · bytes',F],...[0,1].map(i=>[i?'Padded · expected bytes':'Raw · expected bytes',Math.round(a.reduce((s,r)=>s+r[i],0)/64+q*F/100)])])
}
el('retry').oninput=el('block').onchange=proof;proof()
const s=report.sdk.source,base='https://github.com/veygrit-sys/Ethereum-Light-Wallet-Infrastructure/blob/'+s.commit+'/'
el('record').innerHTML=stats([['Batches',report.tests.batches],['Rows verified',fmt(report.tests.total)],['SDK trials',report.sdk.raw.length]])+'<p>Node '+report.sdk.node+' · '+report.sdk.os+' '+report.sdk.arch+' · one synthetic token. The SDK address helper accepts only this fixture.</p><code>'+s.commit+'</code>'
el('links').innerHTML=[['Review source',base+Object.keys(s.objects)[4]],['Lean arithmetic',base+Object.keys(s.objects)[4].replace('review.mjs','Proof.lean')],['SDK source','https://github.com/bnb-chain/bnbagent-sdk/tree/'+s.sdk+'/typescript/src/x402'],['Proof data',base+'paper/data/cache.csv']].map(([k,u])=>'<a target="_blank" rel="noreferrer" href="'+u+'">'+k+'</a>').join(' · ')
runLocal()
