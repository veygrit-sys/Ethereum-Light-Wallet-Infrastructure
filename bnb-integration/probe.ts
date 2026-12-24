import { networks, createReader, curlTransport } from './sdk.ts';
import { performance } from 'node:perf_hooks';
const [name, mode, flag] = process.argv.slice(2);
const available = Object.entries(networks).filter(([, cfg]) => cfg.rpc).map(([key]) => key);
if (!name || !available.includes(name) || !['direct','nym-socks'].includes(mode) || flag !== '--live-read-only')
  throw new Error('usage: node probe.ts ' + available.join('|') + ' direct|nym-socks --live-read-only');
const network = name as keyof typeof networks;
const underlying = curlTransport(network, mode as 'direct'|'nym-socks', Number(process.env.NYM_SOCKS_PORT ?? '1080'));
let calls=0, requestBytes=0, responseBytes=0;
const latency: number[] = [];
const reader = createReader(network, async body => {
  calls++; requestBytes += Buffer.byteLength(body);
  const t=performance.now();
  try { const raw=await underlying(body); responseBytes+=Buffer.byteLength(raw); return raw; }
  finally { latency.push(performance.now()-t); }
});
try {
  const result=await reader.observe('0x'+'00'.repeat(20));
  console.log(JSON.stringify({network,mode, calls, requestBytes,responseBytes,latencyMs:latency,result,
    routeVerified:false, note:'JSON body bytes only; no TLS or mixnet overhead; not a consensus verification'},null,2));
} catch (e) {
  console.log(JSON.stringify({network,mode,calls,requestBytes,responseBytes,latencyMs:latency,error:(e as Error).message,routeVerified:false}));
  process.exitCode=1;
}
