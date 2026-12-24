import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import assert from 'node:assert/strict';
import { networks } from './sdk.ts';
const path = process.argv[2];
if (!path) throw new Error('provide pinned wallet/recovery.mjs path');
const src=readFileSync(path);
const digest=createHash('sha1').update('blob '+src.length+'\0').update(src).digest('hex');
assert.equal(digest,'c1199c78218bf912dfd36a1336e1059fb1a9ab9a');
const {createRecovery}=await import('data:text/javascript;base64,'+src.toString('base64'));
const addr='0x'+'00'.repeat(20), h='0x'+'11'.repeat(32);
for(const {chainId} of Object.values(networks)){
  const anchor={chainId,blockNumber:1,blockHash:h,stateRoot:h,scheme:'test-only',revision:1};
  const query={address:addr,slot:null};
  const noTrust=createRecovery({chainId,readTrust:()=>null,verifiers:new Map()});
  assert.equal(noTrust.begin(query).status,'withheld');
  let trust={finalized:anchor,committed:anchor};
  const check=createRecovery({chainId,readTrust:()=>trust,
    verifiers:new Map([['test-only',()=>({ok:true,value:0n})]])});
  const t=check.begin(query,false);
  assert.equal(t.status,'fetch');
  const bad={...t.ticket.context,chainId:chainId+1};
  assert.equal((await check.accept(t.ticket,{context:bad,proof:Uint8Array.of(1)})).status,'withheld');
  const good=check.begin(query,false);
  assert.equal((await check.accept(good.ticket,{context:good.ticket.context,proof:Uint8Array.of(1)})).status,'verified');
  assert.equal(check.read().value,0n);
  trust={finalized:{...anchor,revision:2},committed:anchor};
  assert.equal(check.read(),null);
}
console.log('PASS: pinned upstream recovery policy, ' + Object.keys(networks).length + ' synthetic chain contexts; mock verifier only');
