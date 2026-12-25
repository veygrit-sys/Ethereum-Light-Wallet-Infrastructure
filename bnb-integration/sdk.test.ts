import { test } from 'node:test';
import assert from 'node:assert/strict';
import net from 'node:net';
import { networks, createReader, curlTransport, coverSlot } from './sdk.ts';

const addr = '0x' + '00'.repeat(20), h = '0x' + '11'.repeat(32), root = '0x' + '22'.repeat(32);
const head = { number: '0x10', hash: h, stateRoot: root };
function fixture(chainId: number, mutate = false) {
  let blocks = 0;
  return async (body: string) => {
    const q = JSON.parse(body);
    let result: unknown;
    switch (q.method) {
      case 'eth_chainId': result = '0x' + chainId.toString(16); break;
      case 'eth_getBlockByNumber': result = mutate && ++blocks > 1 ? {...head, hash: root} : head; break;
      case 'eth_getBalance': result = '0x0'; break;
      default: result = '0x10';
    }
    return JSON.stringify({jsonrpc:'2.0',id:q.id,result});
  };
}
for (const [name, cfg] of Object.entries(networks)) {
  test('read-only unverified balance: ' + name, async () => {
    const reader = createReader(name as keyof typeof networks, fixture(cfg.chainId));
    const r = await reader.observe(addr);
    assert.equal(r.chainId, cfg.chainId);
    assert.equal(r.observedBalance, '0x0');
    assert.equal(r.status, 'unverified');
    assert.equal(r.verifiedBalance, null);
  });
}
test('wrong chain and reorg rejected', async () => {
  await assert.rejects(createReader('bsc', fixture(1)).observe(addr), /chain mismatch/);
  await assert.rejects(createReader('bsc', fixture(56,true)).observe(addr), /block changed/);
});
test('unique chain IDs and immutable HTTPS endpoint registry', () => {
  const all = Object.values(networks);
  assert.equal(new Set(all.map(c => c.chainId)).size, all.length);
  assert.ok(Object.isFrozen(networks));
  for (const cfg of all) {
    assert.ok(Object.isFrozen(cfg));
    if (cfg.rpc) {
      const u = new URL(cfg.rpc);
      assert.equal(u.protocol, 'https:');
      assert.equal(u.username + u.password + u.search + u.hash, '');
    }
  }
  assert.equal(networks['xlayer-testnet'].rpc, 'https://testrpc.xlayer.tech/terigon');
  assert.equal(networks['morph-hoodi'].chainId, 2910);
  assert.equal(networks['base-sepolia'].chainId, 84532);
});
for (const [name, cfg] of Object.entries(networks)) {
  if (!cfg.rpc) continue;
  test('strict wrong-chain rejection and raw transaction denial: ' + name, async () => {
    const key = name as keyof typeof networks;
    let chainCalls = 0;
    const wrong = fixture(cfg.chainId + 1);
    await assert.rejects(createReader(key, async body => {
      chainCalls++;
      return wrong(body);
    }).observe(addr), /chain mismatch/);
    assert.equal(chainCalls, 1);
    await assert.rejects(curlTransport(key,'direct')(JSON.stringify({
      jsonrpc:'2.0',id:1,method:'eth_sendRawTransaction',params:['0x00']
    })), /read-only/);
  });
}
test('forbidden call rejected before transport', async () => {
  let called = 0;
  const reader = createReader('bsc', async () => { called++; return ''; });
  for (const m of ['eth_sendRawTransaction','eth_sendTransaction','personal_sign','eth_sign','eth_getLogs'])
    await assert.rejects(reader.read(m), /read-only/);
  await assert.rejects(reader.read('eth_getBalance',['invalid','latest']), /read-only/);
  assert.equal(called, 0);
  await assert.rejects(curlTransport('bsc','direct')(JSON.stringify({jsonrpc:'2.0',id:1,method:'eth_sendRawTransaction',params:[]})), /read-only/);
});
test('incorrect response identity, error and oversized response rejected', async () => {
  for (const raw of ['{"jsonrpc":"2.0","id":999,"result":"0x38"}','{"jsonrpc":"2.0","id":1,"error":{}}','x'.repeat(2*1024*1024+1)])
    await assert.rejects(createReader('bsc', async () => raw).observe(addr));
});
test('cover baseline never skips real requests over bounded grid', () => {
  for (let q = 0; q <= 100; q++) for (let c=0;c<100;c++) assert.equal(coverSlot(true,q/100,c/100),true);
  assert.equal(coverSlot(false,0,0),false);
  assert.equal(coverSlot(false,1,0.999),true);
  assert.throws(()=>coverSlot(false,NaN,0));
});
for (const [name, cfg] of Object.entries(networks)) {
  if (!cfg.rpc) continue;
  test('SOCKS5 hostname forwarded and failure closed: ' + name, async () => {
  let received = '';
  const server = net.createServer(socket => {
    let state = 0;
    let pending = Buffer.alloc(0);
    socket.on('data', chunk => {
      pending = Buffer.concat([pending,chunk]);
      if (state === 0 && pending.length >= 2 && pending.length >= 2+pending[1]) {
        pending = pending.subarray(2+pending[1]); state = 1; socket.write(Buffer.from([5,0]));
      }
      if (state === 1 && pending.length >= 5 && pending.length >= 7+pending[4]) {
        if (pending[3] === 3) received = pending.subarray(5,5+pending[4]).toString();
        state=2; socket.end(Buffer.from([5,2,0,1,0,0,0,0,0,0]));
      }
    });
  });
  await new Promise<void>(resolve=>server.listen(0,'127.0.0.1',resolve));
  try {
    const port = (server.address() as net.AddressInfo).port;
    const key = name as keyof typeof networks;
    await assert.rejects(createReader(key,curlTransport(key,'nym-socks',port)).observe(addr), /transport failed/);
    assert.equal(received,new URL(cfg.rpc!).hostname);
  } finally { await new Promise<void>((resolve,reject)=>server.close(e=>e?reject(e):resolve())); }
  });
}
