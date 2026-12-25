// Adapt only byte operations and assertions. RLP and trie functions come from the pinned verifier.
class Hex extends Uint8Array{
 static from(s){return new Hex(s.match(/../g).map(x=>parseInt(x,16)))}
 readUIntBE(at,n){return this.slice(at,at+n).reduce((a,b)=>256*a+b,0)}
 equals(b){return b.length===this.length&&this.every((v,i)=>v===b[i])}
 toString(){return Array.from(this,v=>v.toString(16).padStart(2,'0')).join('')}
}
const Buffer=Hex
function assert(test,msg){if(!test)throw Error(msg||'Invalid proof structure')}
assert.equal=(a,b,msg)=>assert(a===b,msg)
assert.deepEqual=(a,b)=>assert(JSON.stringify(a)===JSON.stringify(b))
function digest(input){return new Hex(keccak256.array(input))}
const pinned='0xc8f38bc13c886ee7dbeaa370b9796cf88392f71109c19fc4559ffd2aa7b44a70'
/*VERIFIER*/
async function restore(){
 const panel=Uint8Array.from(atob('PANEL_BYTES'),c=>c.charCodeAt(0))
 const stream=new Blob([panel]).stream().pipeThrough(new DecompressionStream('gzip'))
 const {nodes,blocks}=await new Response(stream).json()
 assert.deepEqual(blocks.map(b=>b.height),[26682736,26682808])
 const keys=b=>b.accounts.map(a=>[a.address,...a.slots.map(s=>s.key)])
 assert.deepEqual(keys(blocks[0]),keys(blocks[1]))
 const seen=new Map(), cold=[], sizes=[]
 let retained=new Map()
 for(const block of blocks){
  const active=new Map()
  for(const a of block.accounts)for(const path of [a,...a.slots]){
   path.proof=path.proof.map(i=>{
    assert(Number.isSafeInteger(i)&&i>=0&&i<nodes.length)
    const value=retained.get(i)??nodes[i]
    seen.set(i,value);active.set(i,value)
    return value
   })
  }
  const bytesOf=map=>[...map.values()].reduce((a,x)=>a+(x.length-2)/2,0)
  cold.push(bytesOf(active))
  sizes.push(bytesOf(new Map([...active].filter(([i])=>!retained.has(i)))))
  retained=active
 }
 assert.equal(seen.size,nodes.length)
 const result=blocks.map(b=>evaluate(b,true))
 const diff=k=>result[0][k].filter((x,i)=>x!==result[1][k][i]).length
 const changes=[diff('balancesWei'),diff('storageValues')]
 assert.deepEqual(changes,[31,2])
 const attacks=[b=>b.stateRoot='0x'+'00'.repeat(32),b=>b.accounts[0].proof.pop(),b=>b.accounts[1].proof[0]='0x00',b=>b.accounts[0].heliosWei='-1',b=>b.accounts.flatMap(a=>a.slots)[0].heliosValue='-1']
 for(const mutate of attacks){
  const b=structuredClone(blocks[1]);mutate(b)
  let failed=false
  try{evaluate(b,true)}catch{failed=true}
  assert(failed,'Incorrectly accepted a modified proof')
 }
 return {cold,sizes,changes,result:result.map(({height,heliosMatches,visits,distinct})=>({height,heliosMatches,visits,distinct})),rejected:attacks.length}
}
