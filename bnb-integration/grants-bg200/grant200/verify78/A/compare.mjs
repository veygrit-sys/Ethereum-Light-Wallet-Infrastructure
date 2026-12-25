import {registerHooks} from 'node:module'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import {budgetReview} from '../../modules.mjs'

const stage=process.env.STAGE1_DIR||'../../../grant150/upstream'
const fixture=process.env.RECEIPT_DIR||stage
const sdk=process.env.G150_DIR||'../../../grant150/deliver'
const folder=process.env.BNB_BUDGET_SOURCE||'../../upstream-budget'
function pin(p,sha){
 const b=readFileSync(p)
 assert.equal(createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex'),sha)
 return pathToFileURL(resolve(p)).href
}
const {decode,compareProviders}=await import(pin(fixture+'/receipts.mjs','8b9e2848ad9362b43ea54de6433ceaa3c9589939'))
const {reconcile}=await import(pin(stage+'/reconcile.mjs','1e5a3ae5d9c996c0b04533df19706e6da0faeb42'))
const {addr,hash,receipt}=await import(pin(fixture+'/fixture.mjs','a4dc10801012de6c3387878c284c76bc1b6f8be2'))
const {createSDK}=await import(pin(sdk+'/sdk.mjs','e31a4365802cf7247d10882fd1a7d18d776b3cfc'))
const review=createSDK({decode,compareProviders,reconcile})
export function invoice(chain,amount,ids,fail=false){
 const bills=ids.map(id=>({chain,token:addr(14),to:addr(15),units:'100',id}))
 const samples=['G1','G2'].map((group,i)=>({group,receipt:receipt({id:1,logs:[{to:15,amount:amount+Number(fail&&i===1)}]})}))
 return review({bills,groups:['G1','G2'],requests:[{chain,tx:hash(1),samples}]})
}
const src=pin(folder+'/budget.ts','3854d0e7b717812cc5fbc95970fd7aeb53d229c0')
const err=pin(folder+'/errors.ts','0eaf98e250f8e1f001596f7a737d1270de4fcc01')
const shim='data:text/javascript,'+encodeURIComponent('export function getAddress(x){if(!/^0x[0-9]{40}$/.test(x))throw Error("non-fixture");return x}')
const hook=registerHooks({resolve(spec,ctx,next){
 if(ctx.parentURL===src&&['viem','./errors.js'].includes(spec))return {url:spec==='viem'?shim:err,shortCircuit:true}
 return next(spec,ctx)
}})
const {SessionBudgetTracker}=await import(src)
hook.deregister()
export function upstream(){
 const diffs=[]
 for(const asset of ['0x'+'1'.repeat(40),'0x'+'2'.repeat(40)])for(const units of ['-1','0','1','99','100','101'])for(const reserved of [0,60]){
  const tracker=new SessionBudgetTracker({[asset]:100n})
  tracker.reserve(asset,BigInt(reserved))
  let sdkAccept=true
  try{tracker.reserve(asset,BigInt(units))}
  catch(e){assert.equal(e.name,'X402BudgetExhaustedError');sdkAccept=false}
  const p={chain:56,asset,agent:'x',version:'v1',from:0,until:5,limit:'100',single:'100',revoked:false,recipients:['m']}
  const accepted=budgetReview(p,{...p,id:'r',units,recipient:'m'},[{...p,id:'old',units:String(reserved)}],1).state==='within_declared_budget'
  assert.equal(accepted,sdkAccept&&units!=='0')
  if(accepted!==sdkAccept)diffs.push({asset,units,reserved,accepted,sdkAccept})
 }
 assert.equal(diffs.length,4)
 return diffs
}
