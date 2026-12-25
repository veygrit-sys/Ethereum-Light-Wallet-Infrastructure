const methods={sdk:'SDK reserve',ts:'TypeScript',wasm:'WebAssembly','sdk-detailed':'SDK + adapter',new:'Prior detailed',json:'Schema writer'}
function showRun(){
 const trials=sets[+el('session').value]
 el('contract').textContent=+el('session').value>=4?'V3 reads the exact canonical fixture grammar, emits the accepted rows in the original order and encodes the result as UTF-8. Input is a JSON string. Other schemas use the prior reviewer.':'V1 and V2 parse JSON and return a string without the extra UTF-8 step. Compare only within the selected run.'
 const table=el('latest')
 while(table.rows.length>1)table.deleteRow(-1)
 for(const k of ['unit','varied'])for(const method in methods){
 const a=trials.filter(r=>r.amountKind===k&&r.method===method)
 if(!a.length)continue
 const t=a.map(r=>r.ms)
 const tr=el('latest').insertRow()
 for(const x of [(a[0].includeIO==='core'?'Vector · ':'JSON · ')+methods[method],k==='unit'?'Fixed':'Variable',a.length,median(t).toFixed(3),Math.max(...t).toFixed(3),(Math.max(...a.map(r=>r.peakKiB))/1024).toFixed(1)])tr.insertCell().textContent=x
}
el('newRaw').onclick=()=>download('reserve-trials.json',JSON.stringify(trials))
}
el('session').onchange=showRun;showRun()
el('measure').onclick=async()=>{
 const out=el('bench')
 out.textContent='Measuring…';el('measure').disabled=true
 await new Promise(r=>setTimeout(r,40))
 try{
  let html=''
  for(const kind of ['unit','varied']){
   const {p,rows}=fixture(56,kind,100000),samples=[[],[]]
   for(let r=-2;r<8;r++){
    for(const i of r%2?[1,0]:[0,1]){
     const t=performance.now()
     const v=reserveBatch(p.asset,p.limit,rows,i?'wasm':'ts')
     const ms=performance.now()-t
     if(v.length!==100000||v.some(x=>x!==1))throw Error('Wrong decision')
     if(r>=0)samples[i].push(ms)
    }
   }
   html+='<h3>'+(kind==='unit'?'Fixed':'Variable')+' · median ms · 8 pairs</h3>'+bars([['TypeScript',median(samples[0])],['WebAssembly',median(samples[1])]])
  }
  out.innerHTML=html
 }catch(e){out.textContent='Benchmark stopped. '+e.message}finally{el('measure').disabled=false}
}
el('verify').onclick=async()=>{
 const out=el('restored')
 out.textContent='Recovering trie nodes…';el('verify').disabled=true
 await new Promise(r=>setTimeout(r,40))
 try{
  const start=performance.now(), result=await restore()
  const time=performance.now()-start
  out.innerHTML=stats([['Helios fields matched',result.result.reduce((s,x)=>s+x.heliosMatches,0)],['Invalid cases rejected',result.rejected+' / 5'],['Local time',Math.round(time)+' ms']])+
   '<div class="note">Verified blocks 26,682,736 and 26,682,808. Changed balances: '+result.changes[0]+'. Changed storage values: '+result.changes[1]+'.</div>'+
   bars([['Second checkpoint · cold bytes',result.cold[1]],['After reuse · missing bytes',result.sizes[1]]])
  const b=document.createElement('button');b.textContent='Export verification summary';b.onclick=()=>download('proofs.json',JSON.stringify(result));out.appendChild(b)
 }catch(e){out.textContent='Verification stopped. '+e.message}finally{el('verify').disabled=false}
}
function drawPrivacy(){
 const box=el('privateResult')
 try{
  const n=+el('slots').value
  if(!el('budget').value)throw Error('Enter a TV budget.')
  const x=privacy(+el('lo').value/100,+el('hi').value/100,n,+el('budget').value)
  const pct=v=>(100*v).toFixed(3)+'%'
  box.innerHTML=stats([['Cover on idle',pct(x.cover)],['Worst expected saving',pct(x.saved)],['Transcript TV',x.tv.toFixed(5)],['Identification',pct((1+x.tv)/2)]])
  const scale=Math.max(...x.low,...x.high)
  const step=760/(n+1)
  const graph=[x.low,x.high].map((v,k)=>Array.from(v,(y,i)=>'<rect x="'+(i*step+k*step/2)+'" y="'+(150-y/scale*144)+'" width="'+step*.45+'" height="'+y/scale*144+'" fill="'+(k?'#00856e':'#677f98')+'"/>').join('')).join('')
  box.innerHTML+='<p>Skip-count probabilities · lower demand in slate, higher demand in green. Peak '+pct(scale)+'.</p><svg viewBox="0 0 760 152" width="100%" role="img" aria-label="Probability of each skipped count">'+graph+'</svg><div class="line"><small>0 skips</small><small>'+n+' skips</small></div>'
 }catch(e){box.textContent=e.message}
}
for(const k of ['lo','hi','slots','budget'])el(k).oninput=drawPrivacy
drawPrivacy()
