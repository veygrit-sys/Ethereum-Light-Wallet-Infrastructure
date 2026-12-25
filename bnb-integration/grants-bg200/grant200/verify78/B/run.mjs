import {readFileSync} from 'node:fs'
import * as b from './evidence.mjs'
import {model} from '../../round1/core.mjs'
const items=JSON.parse(readFileSync(0,'utf8'))
const ans=items.map(({kind,c,e,p,t,spent=[],data})=>{
 const s=new Set(spent)
 switch(kind){
 case 'model':return model(data)
 case 'expire':return b.expiring(data,t)
 case 'diagnostic':return b.diagnostic(()=>{if(data==='timeout')throw Error(p.input); return p},c,e,t)
 case 'consensus':return b.consensus(c,e,p,t,s)
 case 'sequence':return p.map((r,i)=>b.recordOnce(c,e[i],r,t,s).state)
 default:return b.observe(c,e,p,t,s)
 }
})
console.log(JSON.stringify(ans))
