import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {performance} from 'node:perf_hooks';
import {createHash} from 'node:crypto';
import {addr,hash} from './fixture.mjs';
const {reconcile}=await import(pathToFileURL(resolve(process.argv[2])).href);
const n=Number(process.argv[3]??1000000), linear=process.argv[4]==='linear';
assert.ok(Number.isSafeInteger(n)&&n>0&&n%20===0);
const token=addr(99999999), otherToken=addr(99999998);
const counts={},bills=[],events=[];
const labels=['candidate','under','over','unmatched','candidate','duplicate','removed','removed',
  'conflict','conflict','multiple','multiple','ambiguous','ambiguous','pending','unmatched',
  'unmatched','candidate','candidate','candidate'];
const created=performance.now();
for(let start=0;start<n;start+=20){
  const chain=start%40===0?56:204;
  for(let slot=0;slot<20;slot++){
    const i=start+slot;
    const bbase=slot===13?i-1:i;
    const ebase=[5,7,9,11,13].includes(slot)?i-1:i;
    bills.push({id:String(i),chain,token,to:addr(bbase+1),units:'100'});
    events.push({tx:hash(ebase+1),log:slot===11?1:0,chain:slot===15?260-chain:chain,
      token:slot===16?otherToken:token,to:addr((slot===3?n+i:ebase)+1),
      units:slot===1||slot===9?'99':slot===2?'101':'100',
      status:slot===7?'removed':slot===14?'pending':'observed'});
  }
}
const generated=performance.now();
const cpu=process.cpuUsage(), start=performance.now(), rows=reconcile(bills,events,linear), stop=performance.now();
const used=process.cpuUsage(cpu),digest=createHash('sha256');
let mismatch=0, falseAttribution=0;
for(let i=0;i<n;i++){
 const r=rows[i], expected=labels[i%20], expectedInvoice=expected==='candidate'?String(i):undefined;
 if(r.state!==expected||r.invoice!==expectedInvoice)mismatch++;
 if(r.state==='candidate' && (r.invoice!==expectedInvoice||expected!=='candidate'))falseAttribution++;
 counts[r.state]=(counts[r.state]||0)+1;
 digest.update(r.state+'|'+(r.invoice??'')+'\n');
}
assert.equal(mismatch,0);assert.equal(falseAttribution,0);
const held=['removed','conflict','multiple','ambiguous','pending'].reduce((sum,key)=>sum+counts[key],0);
console.log(JSON.stringify({n,algorithm:linear?'linear':'index',dataset:'normalized mock stage1; fixed blocks of twenty',
  counts,mismatch,falseAttribution,held,heldDenominator:n,result_sha256:digest.digest('hex'),
  generate_ms:Math.round(generated-created),reconcile_ms:Math.round((stop-start)*1000)/1000,
  cpu_us:used.user+used.system,max_rss_KiB:process.resourceUsage().maxRSS,
  node:process.version,platform:process.platform,arch:process.arch}));
