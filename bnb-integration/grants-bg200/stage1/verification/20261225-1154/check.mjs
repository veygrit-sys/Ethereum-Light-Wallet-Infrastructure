import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {decode,compareProviders} from './receipts.mjs';
import {addr,hash,receipt} from './fixture.mjs';

const {reconcile}=await import(pathToFileURL(resolve(process.argv[2])).href);
const counts={X01:0,X02:0,X04:0,Q01:0,Q02:0,Q03:0,Q04:0,Q05:0,V04:0,shape:0};
function check(id,actual,expect){assert.deepEqual(actual,expect);counts[id]++}
const a=[56,204].map(chain=>({id:String(chain),chain,token:addr(14),to:addr(15),units:'100'}));
const original=receipt();
const envelope=(chain,r,tx=hash(5))=>({chain,tx,receipt:r});

const b=[decode(envelope(56,{...original,effectiveGasPrice:'0x2'})),
         decode(envelope(204,{...original,l1Fee:'0x2',l1GasUsed:'0x5'}))];
for(const [i,out] of b.entries()){
  check('X01',out.events,[{chain:a[i].chain,tx:hash(5),log:0,status:'observed',token:addr(14),from:addr(11),to:addr(15),units:'100'}]);
}
check('X02',reconcile(a,b.flatMap(x=>x.events)),[{state:'candidate',invoice:'56'},{state:'candidate',invoice:'204'}]);
check('X02',reconcile(a,b.toReversed().flatMap(x=>x.events)),[{state:'candidate',invoice:'204'},{state:'candidate',invoice:'56'}]);
for(const chain of [97,5611,1])check('X04',decode(envelope(chain,original)),{state:'invalid',reason:'scope'});

for(const chain of [56,204]){
  const d=r=>decode(envelope(chain,r));
  check('shape',d(null),{state:'pending',reason:'missing_receipt'});
  check('shape',d({...original,status:'0x0',logs:[]}).state,'failed');
  check('shape',d({...original,status:'0x0'}).state,'invalid');
  for(const r of [
    {...original,status:'0x01'}, {...original,transactionHash:hash(8)},
    {...original,blockNumber:'0x07'}, {...original,logs:undefined},
    {...original,logs:[{...original.logs[0],blockHash:hash(10)}]},
    {...original,logs:[{...original.logs[0],transactionIndex:'0x1'}]},
    {...original,logs:[{...original.logs[0],removed:undefined}]},
    {...original,logs:[{...original.logs[0],data:'0x01'}]},
    {...original,logs:[{...original.logs[0],topics:[original.logs[0].topics[0],hash(11),hash(2n**160n)]}]},
    {...original,logs:[original.logs[0],original.logs[0]]},
  ])check('shape',d(r).state,'invalid');
  check('shape',d(receipt({logs:[{to:15,amount:0}]})).events,[]);
  check('shape',d({...original,logs:[{...original.logs[0],topics:[...original.logs[0].topics,hash(2)],data:'0x'}]}).events,[]);
  check('shape',d(receipt({logs:[{to:15,amount:2n**256n-1n}]})).events[0].units,String(2n**256n-1n));
  const revoked=d(receipt({logs:[{to:15,amount:100,removed:true}]}));
  check('shape',reconcile(a,revoked.events),[{state:'removed'}]);
  const double=receipt({logs:[{to:15,amount:100,index:2},{to:17,amount:2,index:1}]});
  check('shape',d(double),d({...double,logs:double.logs.toReversed()}));

  const groups=['a','b','c'], sample=(g,r)=>({group:g,receipt:r});
  const q=rows=>compareProviders(chain,hash(5),groups,rows);
  const all=groups.map(g=>sample(g,original));
  check('Q01',q([all[0],all[1],sample('c',null)]),{state:'hold',reason:'missing_receipt'});
  check('Q02',q([all[0],all[1],sample('b',original)]),{state:'hold',reason:'missing_independent_group'});
  check('Q02',q([all[0],all[1],sample('b',receipt({block:8})),all[2]]),{state:'hold',reason:'source_conflict'});
  check('Q03',q([all[0],all[1],sample('c',receipt({height:8}))]),{state:'hold',reason:'height_mismatch'});
  check('Q04',q([all[0],all[1],sample('c',receipt({block:8}))]),{state:'hold',reason:'block_mismatch'});
  check('Q04',q([all[0],all[1],sample('c',receipt({logs:[{to:15,amount:99}]}))]),{state:'hold',reason:'content_mismatch'});
  check('Q04',q([all[0],all[1],sample('c',receipt({logs:[{from:12,to:15,amount:100}]}))]),{state:'hold',reason:'content_mismatch'});
  const pass={state:'observed_agreement',evidence:'rpc_observed',eventCount:1,verified:false};
  check('Q05',q(all),pass);
  check('Q05',q(all.toReversed()),pass);
  check('V04',q(all).verified,false);
}
console.log(JSON.stringify({counts,total:Object.values(counts).reduce((a,b)=>a+b,0),confirmed:0},null,2));
