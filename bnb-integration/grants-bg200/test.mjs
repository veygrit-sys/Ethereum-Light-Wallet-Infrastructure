import {ledger} from './sdk.ts'
import assert from 'node:assert/strict'
const b={id:'a',chain:56,token:'0x'+'a'.repeat(40),to:'0x'+'b'.repeat(40),amount:2n**100n}
const e={...b,tx:'0x'+'c'.repeat(64),log:0,status:'observed'}
for(const m of ['map','sorted']){
 assert.throws(()=>ledger([b,b],m))
 const f=ledger([b,{...b,id:'z'}],m)
 for(const [p,y] of [[{id:'x'},'unknown'],[{chain:204},'mismatch'],[{token:b.to},'mismatch'],[{to:b.token},'mismatch'],[{amount:1n},'under'],[{amount:b.amount+1n},'over'],[{status:'pending'},'pending'],[{log:-1},'invalid'],[{},'candidate'],[{},'duplicate'],[{id:'z'},'conflict'],[{log:2},'review'],[{status:'removed'},'review'],[{},'review']])assert.equal(f({...e,...p}),y)
}
console.log('30 assertions passed')
