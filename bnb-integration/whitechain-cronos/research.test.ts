import {test} from 'node:test';
import assert from 'node:assert/strict';
import {networks,createReader} from '../sdk.ts';
import {matchWhitechainCheckpoint} from './checkpoint.ts';
import {preflight} from './preflight.mjs';
const a='0x'+'11'.repeat(20), b='0x'+'22'.repeat(20), c='0x'+'33'.repeat(20);
const h='0x'+'11'.repeat(32), root='0x'+'22'.repeat(32);
const anchor={chainId:1875,number:'0x10',hash:h,stateRoot:root};
function rpc(id:number, block:unknown=anchor) {
 return async(body:string)=>{const q=JSON.parse(body);
 assert.ok(['eth_chainId','eth_getBlockByNumber','eth_getProof'].includes(q.method));
 return JSON.stringify({jsonrpc:'2.0',id:q.id,result:q.method==='eth_chainId'?'0x'+id.toString(16):q.method==='eth_getProof'?{accountProof:[]}:block});};
}
for(const network of ['whitechain','whitechain-sepolia'] as const){
 const chainId=networks[network].chainId;
 const trusted={...anchor,chainId};
 test(network+' checkpoint match never reports verified balance',async()=>{
  const r=await matchWhitechainCheckpoint(network,rpc(chainId),trusted);
  assert.equal(r.status,'checkpoint_matched');assert.equal(r.verifiedBalance,null);
 });
 test(network+' stale or wrong root and missing trust fail closed',async()=>{
  await assert.rejects(matchWhitechainCheckpoint(network,rpc(chainId,{...anchor,hash:root}),trusted),/checkpoint mismatch/);
  await assert.rejects(matchWhitechainCheckpoint(network,rpc(chainId,{...anchor,stateRoot:h}),trusted),/checkpoint mismatch/);
  await assert.rejects(matchWhitechainCheckpoint(network,rpc(chainId),null),/trusted checkpoint/);
  await assert.rejects(matchWhitechainCheckpoint(network,rpc(chainId+1),trusted),/chain mismatch/);
 });
 test(network+' raw proof payload is not cryptographically verified',async()=>{
  assert.deepEqual(await createReader(network,rpc(chainId)).read('eth_getProof',[a,[],anchor.number]),{accountProof:[]});
 });
}
const policy={chain:25,asset:a,agent:b,revision:'r1',recipients:[c],limit:'10',single:'8',from:100,until:200,revoked:false};
const row=(id:string,units:string,over={})=>({id,units,chain:25,asset:a,agent:b,revision:'r1',recipient:c,...over});
test('Cronos exact configured chains',()=>{
 assert.equal(networks.cronos.chainId,25);assert.equal(networks['cronos-testnet'].chainId,338);
});
test('mixed rows, duplicate ID, token, recipient, revision and agent binding',()=>{
 const rows=[row('a','6'),row('b','8'),row('c','4'),row('d','1',{chain:338}),row('e','1',{asset:b}),row('f','1',{recipient:b}),row('g','1',{revision:'r0'}),row('h','1',{agent:a}),row('dup','1'),row('dup','2')];
 const r=preflight(policy,rows,100);
 assert.deepEqual(r.results.map(x=>x.status),['within_declared_budget','batch_limit','within_declared_budget','scope_mismatch','scope_mismatch','scope_mismatch','scope_mismatch','scope_mismatch','duplicate_id','duplicate_id']);
 assert.ok(r.results.every(x=>x.action===false));assert.equal(r.remaining,'0');
});
test('testnet isolated from mainnet; zkEVM unsupported',()=>{
 assert.equal(preflight({...policy,chain:338},[row('a','1',{chain:338}),row('b','1')],100).results[1].status,'scope_mismatch');
 for(const chain of [1,56,388,240])assert.throws(()=>preflight({...policy,chain},[],100));
});
test('expiry, revoked, absent policy, invalid integer and uint256 overflow',()=>{
 for(const p of [{...policy,revoked:true},{...policy,limit:'01'},{...policy,single:String(1n<<256n)},null]) assert.throws(()=>preflight(p,[],100));
 for(const time of [99,200,NaN])assert.throws(()=>preflight(policy,[],time));
 const r=preflight(policy,['0','01','-1','1e2','1.1',String(1n<<256n),'9'].map((u,i)=>row('row'+i,u)),100);
 assert.deepEqual(r.results.map(x=>x.status),['single_limit','invalid_units','invalid_units','invalid_units','invalid_units','invalid_units','single_limit']);
});
test('large integer exactness and reject-then-continue',()=>{
 const max=(1n<<256n)-1n;
 const r=preflight({...policy,limit:String(max),single:String(max)},[row('a',String(max-1n)),row('b','2'),row('c','1')],150);
 assert.equal(r.kernel,'bigint');assert.equal(r.remaining,'0');
 assert.deepEqual(r.results.map(x=>x.status),['within_declared_budget','batch_limit','within_declared_budget']);
});
test('500 seeded batches / 50,000 rows: TS and WASM versus independent BigInt reference',()=>{
 let seed=8583;
 function next(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed;}
 for(let t=0;t<500;t++){
  const limit=next()%50000, single=next()%1000+1;
  const rows=Array.from({length:100},(_,i)=>row('r'+i,String(next()%1500),i%13===0?{chain:338}:{}));
  let left=BigInt(limit);
  const expected=rows.map(r=>{const n=BigInt(r.units);if(r.chain!==25)return 'scope_mismatch';if(n===0n||n>BigInt(single))return 'single_limit';if(n>left)return 'batch_limit';left-=n;return 'within_declared_budget';});
  for(const engine of ['ts','wasm']){const r=preflight({...policy,limit:String(limit),single:String(single)},rows,100,engine);assert.equal(r.kernel,engine);assert.deepEqual(r.results.map(x=>x.status),expected);assert.equal(r.remaining,String(left));assert.ok(r.results.every(x=>x.action===false));}
 }
});
test('100 seeded wide-uint256 batches / 10,000 rows versus independent reference',()=>{
 let seed=9423n;
 const mask=(1n<<256n)-1n;
 const next=()=>{seed=(seed*6364136223846793005n+1442695040888963407n)&mask;return seed;};
 for(let t=0;t<100;t++){
  const limit=next()>>1n,single=next()>>2n;
  const rows=Array.from({length:100},(_,i)=>row('wide'+i,String(next()>>5n),i%11===0?{recipient:b}:{}));
  let left=limit;
  const expected=rows.map(r=>{const n=BigInt(r.units);if(r.recipient!==c)return 'scope_mismatch';if(n===0n||n>single)return 'single_limit';if(n>left)return 'batch_limit';left-=n;return 'within_declared_budget';});
  const r=preflight({...policy,limit:String(limit),single:String(single)},rows,150);
  assert.equal(r.kernel,'bigint');assert.equal(r.remaining,String(left));
  assert.deepEqual(r.results.map(x=>x.status),expected);
 }
});
test('noncanonical text is rejected rather than silently normalized',()=>{
 assert.throws(()=>preflight({...policy,asset:a+'\n'},[],100));
 assert.equal(preflight(policy,[row('a','1\n'),row('b\n','1')],100).results[0].status,'invalid_units');
 assert.equal(preflight(policy,[row('a','1\n'),row('b\n','1')],100).results[1].status,'invalid_id');
});
