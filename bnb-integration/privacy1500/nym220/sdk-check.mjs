import assert from 'node:assert/strict'
import {createReader,networks} from '../../sdk.ts'
const chains=['bsc','bsc-testnet','opbnb','opbnb-testnet']
const actions=[r=>r.read('eth_blockNumber'),r=>r.read('eth_getBlockByNumber',['latest',false]),r=>r.observe('0x'+'00'.repeat(20))]
async function trial(chain,action,pad,cut=-1){
 let seen=0,bytes=0
 const transport=async body=>{
  const {method,id}=JSON.parse(body)
  if(seen++===cut) throw Error('transport stopped')
  const result=method==='eth_chainId'?'0x'+networks[chain].chainId.toString(16):method==='eth_getBlockByNumber'?{number:'0x1',hash:'0x'+'11'.repeat(32),stateRoot:'0x'+'22'.repeat(32)}:'0x1'
  const reply=JSON.stringify({jsonrpc:'2.0',id,result})
  bytes+=Buffer.byteLength(body)+Buffer.byteLength(reply)
  return reply
 }
 const read=createReader(chain,transport)
 let done=false
 try {
  await actions[action](read);done=true
  // mock only. Each extra reader.read would itself make two calls.
  if(pad==='exact'){
    while(seen<5){
      const id=seen+1
      const reply=JSON.parse(await transport(JSON.stringify({jsonrpc:'2.0',id,method:'eth_chainId',params:[]})))
      assert.equal(reply.id,id);assert.equal(Number(reply.result),networks[chain].chainId)
    }
  } else if(pad && seen===2){
    await read.read('eth_blockNumber')
    await read.read('eth_chainId')
  }
 } catch(e){assert.equal(e.message,'transport stopped')}
 return {seen,bytes,done}
}
const rows=[]
for(const chain of chains)for(let i=0;i<3;i++){
 const direct=await trial(chain,i,false)
 const naive=await trial(chain,i,true)
 assert.equal(direct.seen,[2,2,5][i]);assert.equal(naive.seen,[6,6,5][i])
 const exact=await trial(chain,i,'exact')
 assert.equal(exact.seen,5)
 const cuts=[]
 for(let cut=0;cut<5;cut++){
   const r=await trial(chain,i,'exact',cut)
   assert.equal(r.seen,cut+1)
   assert.equal(r.done,cut>=direct.seen)
   cuts.push(r.done)
 }
 rows.push({chain,i,direct,naive,exact,cuts})
}
console.log(JSON.stringify(rows,null,1))
