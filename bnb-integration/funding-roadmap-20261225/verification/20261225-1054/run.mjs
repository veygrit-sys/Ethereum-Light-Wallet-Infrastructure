import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {performance} from 'node:perf_hooks';

const pin = 'c2aee63ddc464de78a5e39174786fc9477da7b46';
if (!process.argv[2]) throw new Error('usage: node run.mjs /path/to/sdk.ts [--timing]');
const sdkPath = resolve(process.argv[2]);
const raw = readFileSync(sdkPath);
assert.equal(createHash('sha1').update('blob ' + raw.length + '\0').update(raw).digest('hex'), pin);
const {createReader} = await import(pathToFileURL(sdkPath).href);

const NETWORKS = {'bsc':56, 'bsc-testnet':97, 'opbnb':204, 'opbnb-testnet':5611};
const HEAD = {number:'0x35', hash:'0x'+'12'.repeat(32), stateRoot:'0x'+'34'.repeat(32)};
const ADDRESS = '0x'+'ab'.repeat(20);
const BALANCE = '0x2710';
const traces = {
  height:['eth_chainId','eth_blockNumber'],
  header:['eth_chainId','eth_getBlockByNumber'],
  balance:['eth_chainId','eth_getBlockByNumber','eth_getBalance','eth_getBlockByNumber','eth_chainId']
};
const Q = /^0x(?:0|[1-9a-f][0-9a-f]*)$/i;
const HASH = /^0x[0-9a-f]{64}$/i;

function heightView(x) {
  if (typeof x !== 'string' || !Q.test(x)) throw new Error('invalid height value');
  return x;
}

function headerView(x) {
  if (!x || ![x.hash,x.stateRoot].every(v=>typeof v==='string' && HASH.test(v)))
    throw new Error('invalid header value');
  return {number:heightView(x.number), hash:x.hash, stateRoot:x.stateRoot};
}

async function invoke(name, sdk) {
  if (name === 'height') return heightView(await sdk.read('eth_blockNumber'));
  if (name === 'header') return headerView(await sdk.read('eth_getBlockByNumber',['latest',false]));
  return sdk.observe(ADDRESS);
}

async function trial(network,flow,scenario={}) {
  const methods=[];
  let requestBytes=0,responseBytes=0;
  const id=NETWORKS[network];
  const reader = createReader(network, async body=>{
    const q=JSON.parse(body);
    methods.push(q.method);
    requestBytes+=Buffer.byteLength(body);
    if (scenario.stop===methods.length) throw new Error('synthetic transport stopped');
    let value;
    switch (q.method) {
      case 'eth_chainId':
        value='0x'+(id+(scenario.badChain ? 1:0)).toString(16);
        break;
      case 'eth_blockNumber':
        value=scenario.badShape ? '0x00':HEAD.number;
        break;
      case 'eth_getBlockByNumber':
        assert.equal(q.params[1],false);
        assert.ok(q.params[0]==='latest' || q.params[0]===HEAD.number);
        value=scenario.badShape ? {...HEAD,hash:'0x1'} : HEAD;
        if (scenario.changedHead && q.params[0]===HEAD.number) value={...HEAD,hash:'0x'+'56'.repeat(32)};
        break;
      case 'eth_getBalance':
        assert.deepEqual(q.params,[ADDRESS,HEAD.number]);
        value=BALANCE;
        break;
      default: assert.fail('unexpected SDK request '+q.method);
    }
    const reply=JSON.stringify({jsonrpc:'2.0', id:q.id+(scenario.badId ? 1:0), result:value});
    responseBytes+=Buffer.byteLength(reply);
    return reply;
  });
  try {return {value:await invoke(flow,reader),methods,requestBytes,responseBytes};}
  catch(e){return {error:e.message,methods,requestBytes,responseBytes};}
}

function expected(network,flow) {
  if (flow==='height') return HEAD.number;
  if (flow==='header') return HEAD;
  return {chainId:NETWORKS[network],block:HEAD.number,blockHash:HEAD.hash,stateRoot:HEAD.stateRoot,
    observedBalance:BALANCE,status:'unverified',verifiedBalance:null};
}

const outcome={sdkBlob:pin, data:'synthetic injected transport only', evidence:[],
  totals:{success:0,stop:0,badChain:0,badId:0,badShape:0,changedHead:0}};
for (const network of Object.keys(NETWORKS)) {
  for (const flow of Object.keys(traces)) {
    const trace=traces[flow];
    const good=await trial(network,flow);
    assert.deepEqual(good.value,expected(network,flow));
    assert.deepEqual(good.methods, trace);
    outcome.totals.success++;
    const n=trial=>assert.ok(Object.hasOwn(trial,'error') && !Object.hasOwn(trial,'value'));
    for(let i=1;i<=trace.length;i++){
      const cut=await trial(network,flow,{stop:i});n(cut);
      assert.deepEqual(cut.methods,trace.slice(0,i));
      outcome.totals.stop++;
    }
    for(const key of ['badChain','badId','badShape']){
      const bad=await trial(network,flow,{[key]:true});n(bad);
      assert.deepEqual(bad.methods,key==='badShape'?trace.slice(0,2):trace.slice(0,1));
      outcome.totals[key]++;
    }
    if(flow==='balance'){
      const changed=await trial(network,flow,{changedHead:true});n(changed);
      assert.equal(changed.error,'block changed');outcome.totals.changedHead++;
    }
    outcome.evidence.push({network,flow,mockValue:good.value,mockTrace:trace,
      requestBytes:good.requestBytes,responseBytes:good.responseBytes,
      routeAttested:false});
  }
}
assert.deepEqual(outcome.totals,{success:12,stop:36,badChain:12,badId:12,badShape:12,changedHead:4});
if(process.argv.includes('--timing')){
  const bench=[];
  for(const {network,flow} of outcome.evidence){
    for(let i=0;i<5;i++) await trial(network,flow);
    const times=[];
    for(let i=0;i<30;i++){
      const start=performance.now();
      const result=await trial(network,flow);
      times.push(performance.now()-start);
      assert.deepEqual(result.value,expected(network,flow));
      assert.deepEqual(result.methods,traces[flow]);
    }
    times.sort((a,b)=>a-b);
    const pct=x=>Math.round(times[Math.ceil(x*times.length)-1]*1e6);
    bench.push({network,flow,n:30,p50_ns:pct(.50),p95_ns:pct(.95),failures:0});
  }
  console.log(JSON.stringify({node:process.version,platform:process.platform,arch:process.arch,
    scope:'local fixture + SDK + response checks; excludes network, routing and rendering',bench},null,2));
}else{
  console.log(JSON.stringify(outcome,null,2));
}
