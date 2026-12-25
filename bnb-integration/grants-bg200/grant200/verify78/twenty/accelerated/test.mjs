import {detailed} from '../../tenfold/sdk.mjs'
import {spawnSync} from 'node:child_process'
import {writeFileSync,readFileSync,mkdtempSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve} from 'node:path'
import assert from 'node:assert/strict'
const cli=resolve(process.argv[2]),dir=mkdtempSync(join(tmpdir(),'suffix-test-'))
const src=join(dir,'i'),dest=join(dir,'o')
const stats={batches:0,positions:0}
try{
 for(const prefix of ['','batch-','A 1Z']){
  for(const scale of [1n,(1n<<222n)+713n]){
   const scope={chain:204,asset:'x',agent:'a',version:'v'}
   const p={...scope,from:0,until:7,revoked:false,limit:String(9000n*scale),single:String(31n*scale),recipients:['a','bb','cd','zz']}
   const row=(key,u,who='a')=>({...scope,recipient:who,id:prefix+key,units:String(u)})
   const rows=Array.from({length:1607},(_,i)=>row((i*523)%907,scale*BigInt(i%35),i%8===0?'no':p.recipients[i%4]))
   rows.unshift(row(67108863,1,'no'),row(67108863,scale),row(67108863,1),row(1600,'01'),row(1600,scale))
   for(const suffix of [[],[row('012',1)],[row(67108864,1)],[row('else',scale)],[{...row(1,scale),chain:56}]]){
    const batch=[...rows,...suffix]
    writeFileSync(src,JSON.stringify({p,rows:batch}))
    const result=spawnSync(cli,[src,dest])
    assert.equal(result.status,0)
    assert(readFileSync(dest).equals(Buffer.from(JSON.stringify(detailed(p,batch,0)))))
    stats.batches++
    stats.positions+=batch.length
   }
  }
 }
 console.log(JSON.stringify(stats))
}finally{rmSync(dir,{recursive:true,force:true})}
