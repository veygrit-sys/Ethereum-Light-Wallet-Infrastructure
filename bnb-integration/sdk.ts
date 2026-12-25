import { execFile } from 'node:child_process';

export const networks = Object.freeze({
  'ethereum': { chainId: 1, rpc: null },
  'sepolia': { chainId: 11155111, rpc: null },
  'bsc': { chainId: 56, rpc: 'https://bsc-dataseed.bnbchain.org' },
  'bsc-testnet': { chainId: 97, rpc: 'https://bsc-testnet-dataseed.bnbchain.org' },
  'opbnb': { chainId: 204, rpc: 'https://opbnb-mainnet-rpc.bnbchain.org' },
  'opbnb-testnet': { chainId: 5611, rpc: 'https://opbnb-testnet-rpc.bnbchain.org' },
  'base': { chainId: 8453, rpc: 'https://mainnet.base.org' },
  'base-sepolia': { chainId: 84532, rpc: 'https://sepolia.base.org' },
  'xlayer': { chainId: 196, rpc: 'https://rpc.xlayer.tech' },
  'xlayer-testnet': { chainId: 1952, rpc: 'https://testrpc.xlayer.tech/terigon' },
  'morph': { chainId: 2818, rpc: 'https://rpc-bgw.morph.network' },
  'morph-hoodi': { chainId: 2910, rpc: 'https://rpc-hoodi-bgw.morph.network' },
  'whitechain': { chainId: 1875, rpc: 'https://rpc.whitechain.io' },
  'whitechain-sepolia': { chainId: 1874, rpc: 'https://rpc.testnet.whitechain.io' },
  'cronos': { chainId: 25, rpc: 'https://evm.cronos.com' },
  'cronos-testnet': { chainId: 338, rpc: 'https://evm-t3.cronos.com' },
} as const);
for (const cfg of Object.values(networks)) Object.freeze(cfg);
export type Network = keyof typeof networks;
export type Transport = (body: string) => Promise<string>;
const methods = new Set(['eth_chainId', 'eth_blockNumber', 'eth_getBlockByNumber', 'eth_getBalance', 'eth_getProof']);
const quantity = (x: unknown): x is string => typeof x === 'string' && /^0x(?:0|[1-9a-f][0-9a-f]*)$/i.test(x);
const address = (x: unknown) => typeof x === 'string' && /^0x[0-9a-f]{40}$/i.test(x);
const hash = (x: unknown) => typeof x === 'string' && /^0x[0-9a-f]{64}$/i.test(x);
const block = (x: unknown) => quantity(x) || x === 'latest' || x === 'finalized';
const LIMIT = 2 * 1024 * 1024;
function allowed(method: string, p: unknown[]) {
  if (!methods.has(method)) return false;
  if (method === 'eth_chainId' || method === 'eth_blockNumber') return p.length === 0;
  if (method === 'eth_getBlockByNumber') return p.length === 2 && block(p[0]) && p[1] === false;
  if (method === 'eth_getBalance') return p.length === 2 && address(p[0]) && block(p[1]);
  return p.length === 3 && address(p[0]) && Array.isArray(p[1]) &&
    p[1].length <= 8 && p[1].every(hash) && block(p[2]);
}

// Does not follow redirects or retry. SOCKS5 hostname resolution happens at the
// proxy. A listening SOCKS server alone does not establish that it is Nym.
export function curlTransport(network: Network, mode: 'direct' | 'nym-socks', port = 1080): Transport {
  if (!Object.hasOwn(networks, network)) throw new Error('unknown network');
  const url = networks[network].rpc;
  if (!url) throw new Error('Ethereum endpoints are intentionally not configured in this module');
  if (mode !== 'direct' && mode !== 'nym-socks') throw new Error('invalid transport mode');
  if (!Number.isInteger(port) || port < 1 || port > 65535) throw new Error('invalid proxy port');
  return async body => {
    if (Buffer.byteLength(body) > 8192) throw new Error('request too large');
    // Also validate raw transport calls, even when SDK is bypassed.
    const req = JSON.parse(body);
    if (!req || req.jsonrpc !== '2.0' || !Number.isSafeInteger(req.id) ||
        !Array.isArray(req.params) || !allowed(req.method, req.params)) throw new Error('read-only request rejected');
    const proxy = mode === 'nym-socks'
      ? ['--proxy', 'socks5h://127.0.0.1:' + port, '--noproxy', '']
      : ['--proxy', '', '--noproxy', '*'];
    return new Promise<string>((resolve, reject) => {
      const child = execFile('curl', ['-q', '--silent', '--show-error', '--fail',
        '--proto', '=https', '--connect-timeout', '5', '--max-time', '20',
        '--max-filesize', String(LIMIT), ...proxy,
        '-H', 'Content-Type: application/json', '--data-binary', '@-', url],
        { timeout: 22000, maxBuffer: LIMIT, encoding: 'utf8' },
        (err, stdout) => err ? reject(new Error('transport failed: ' + (err.code ?? 'unknown'))) : resolve(stdout));
      child.stdin?.on('error', () => {});
      child.stdin?.end(body);
    });
  };
}

export function createReader(network: Network, transport: Transport) {
  if (!Object.hasOwn(networks, network)) throw new Error('unknown network');
  let id = 0;
  async function request(method: string, params: unknown[] = []): Promise<unknown> {
    if (!allowed(method, params)) throw new Error('read-only request rejected');
    const callId = ++id;
    const raw = await transport(JSON.stringify({ jsonrpc: '2.0', id: callId, method, params }));
    if (Buffer.byteLength(raw) > LIMIT) throw new Error('response too large');
    const reply = JSON.parse(raw);
    if (!reply || reply.jsonrpc !== '2.0' || reply.id !== callId ||
        Object.hasOwn(reply, 'error') || !Object.hasOwn(reply, 'result')) throw new Error('invalid RPC response');
    return reply.result;
  }
  async function checkChain() {
    const got = await request('eth_chainId');
    if (!quantity(got) || BigInt(got) !== BigInt(networks[network].chainId))
      throw new Error('chain mismatch');
  }
  return {
    async read(method: string, params: unknown[] = []) {
      if (!allowed(method, params)) throw new Error('read-only request rejected');
      await checkChain();
      return request(method, params);
    },
    async observe(publicAddress: string) {
      if (!address(publicAddress)) throw new Error('invalid public address');
      await checkChain();
      const head = await request('eth_getBlockByNumber', ['latest', false]) as Record<string, unknown> | null;
      if (!head || !quantity(head.number) || !hash(head.hash) || !hash(head.stateRoot))
        throw new Error('invalid block');
      const balance = await request('eth_getBalance', [publicAddress, head.number]);
      if (!quantity(balance)) throw new Error('invalid balance');
      const after = await request('eth_getBlockByNumber', [head.number, false]) as Record<string, unknown> | null;
      await checkChain();
      if (!after || after.number !== head.number || after.hash !== head.hash || after.stateRoot !== head.stateRoot)
        throw new Error('block changed');
      // RPC is untrusted; a chain ID, repeated header and balance are not proofs.
      return { chainId: networks[network].chainId, block: head.number, blockHash: head.hash,
        stateRoot: head.stateRoot, observedBalance: balance, status: 'unverified', verifiedBalance: null } as const;
    }
  };
}

// One-slot causal cover baseline. Real requests are never skipped. Uniform
// random coins are required for probabilistic claims. This is not the optimized
// policy from Report 6, and does not hide payloads, endpoints, or timing.
export function coverSlot(real: boolean, idleCover: number, coin: number): boolean {
  if (!Number.isFinite(idleCover) || idleCover < 0 || idleCover > 1 ||
      !Number.isFinite(coin) || coin < 0 || coin >= 1) throw new Error('invalid probability');
  return real || coin < idleCover;
}
