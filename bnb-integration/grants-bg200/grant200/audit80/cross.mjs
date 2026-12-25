import {spawnSync} from 'node:child_process'
import {budgetReview} from '../modules.mjs'
import {model,visible} from '../round1/core.mjs'
import {scaled,projectBalance} from './cas.mjs'
import assert from 'node:assert/strict'
const inputs=[],expect=[]
for(let x=0;x<256;x++)for(const [l,r] of [[0,0],[100,0],[100,99],[100,101],[x,x],[x,255-x],[255,1]]){
 let p={chain:56,asset:'t',agent:'a',version:'v',from:0,until:2,revoked:false,limit:String(l),single:'255',recipients:['m']}
 let req={...p,recipient:'m',units:String(x),id:'x'}
 const ok=budgetReview(p,req,r?[{...req,id:'prior',units:String(r)}]:[],1).state==='within_declared_budget'
 const v=l<=r&&visible([{known:r,effective:l,key:'k'}],x).length===1
 inputs.push([l,r,x]);expect.push([ok,model(x),scaled(BigInt(l),BigInt(r||1)),v].join(' '))
}
const max=(1n<<128n)-1n
for(const a of [0n,1n,1000000000000000000n,max])for(const b of [1n,10n**18n,max]){
 inputs.push([a,b,0]);expect.push([false,0,scaled(a,b),false].join(' '))
}
const out=spawnSync(process.env.LEAN||'lean',['-j2','--run','Verified.lean'],{input:inputs.map(x=>x.join(' ')).join('\n')+'\n',encoding:'utf8'})
assert.equal(out.status,0,out.stdout+out.stderr)
const lines=out.stdout.trim().split('\n').filter(x=>!x.startsWith("'Audit."))
assert.equal(lines.length,expect.length)
lines.forEach((s,i)=>assert.equal(s,expect[i],String(inputs[i])))
const block='0x'+'a'.repeat(64),rec={chain:56,variant:'Asset',registryActive:true,raw:3n,multiplier:15n*10n**17n,block,multiplierBlock:block}
assert.equal(projectBalance(rec).ui,'4')
for(const patch of [{chain:204},{variant:'Stablecoin'},{registryActive:false},{multiplierBlock:''},{raw:1n<<255n},{multiplier:0n}])assert.equal(projectBalance({...rec,...patch}).state,'hold')
console.log({triples:lines.length,casFixtures:7})
