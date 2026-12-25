import {ledger} from './sdk.ts'
import {performance} from 'node:perf_hooks'
const mode=process.argv[2],n=Number(process.argv[3]||1000000)
const common={chain:56,token:'0x'+'a'.repeat(40),to:'0x'+'b'.repeat(40),amount:100n}
const bills=Array.from({length:n},(_,i)=>({...common,id:String(i)}))
const t=performance.now(),f=ledger(bills,mode),u=performance.now()
let counts={}
for(let i=0;i<n;i++){
 const j=(i*7919)%n, b=bills[j]
 const r=f({...b,tx:'0x'+j.toString(16).padStart(64,'0'),log:0,status:'observed',amount:i%10?100n:99n})
 if(r!==(i%10?'candidate':'under'))throw Error(r)
 counts[r]=(counts[r]||0)+1
}
console.log(JSON.stringify({mode,n,counts,build_ms:Math.round(u-t),run_ms:Math.round(performance.now()-u),rssKiB:process.resourceUsage().maxRSS,node:process.version}))
