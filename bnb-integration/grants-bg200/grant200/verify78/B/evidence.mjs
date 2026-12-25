// Offline metadata only. All decisions assume an authenticated configuration and clock.
import {metadata,publicDiagnostic} from '../../round1/core.mjs'
const valid=v=>typeof v==='string'&&v.length>0&&v.length<=256
const ts=n=>Number.isSafeInteger(n)&&n>=0
const blocked={state:'hold',cryptographicVerification:false,action:false}
export function observe(config,expected,report,t,spent){
 try{
  if(!report||!valid(expected.root)||report.root!==expected.root||
     config.roots[expected.chain]!==report.root||!(spent instanceof Set)||spent.has(report.nonce)||
     !valid(config.current)||!valid(report.source)||!config.sources.includes(report.source))return blocked
  const checks={tee:['measurement'],zk:['vk'],'tee+zk':['measurement','vk']}
  if(!Object.hasOwn(checks,report.kind)||checks[report.kind].some(k=>!valid(config[k])||config[k]!==report[k]))return blocked
  const match=metadata(expected,report,t,[config.current],[])
  return match.state==='metadata_match'?match:blocked
 }catch{return blocked}
}
export function recordOnce(c,e,p,t,spent){
 const state=observe(c,e,p,t,spent)
 if(state.state==='metadata_match')spent.add(p.nonce)
 return state
}
export function consensus(c,e,rows,t,spent){
 if(!Array.isArray(rows)||rows.length<2||rows.some(p=>observe(c,e,p,t,spent).state==='hold'))return blocked
 if(new Set(rows.map(p=>p.source)).size!==rows.length||new Set(rows.map(p=>p.kind)).size!==1)return blocked
 return {state:'metadata_agree',cryptographicVerification:false,action:false}
}
export function diagnostic(load,c,e,t){
 try{return publicDiagnostic(observe(c,e,load(),t,new Set()).state==='metadata_match')}
 catch{return publicDiagnostic(false)}
}
export function expiring(records,t){
 if(!ts(t))throw Error('clock')
 return records.filter(r=>!ts(r.until)||r.until<=t).map(x=>x.id).sort()
}
