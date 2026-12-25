// Cronos facilitator documented v1 payload over /v2/x402/verify.
// Strict subset, no network, signing, settlement, or authenticated verification.
const tokens={25:'0xf951ec28187d9e5ca673da8fe6757e6f0be5f77c',338:'0xc01efaaf7c5c61bebfaeb358e1161b537b8bc0e0'}
const chains={'cronos-mainnet':25,'cronos-testnet':338}
const hex=(x,n)=>typeof x==='string'&&x.length===2+2*n&&/^0x[0-9a-fA-F]+$/.test(x)
const qty=x=>typeof x==='string'&&x.trim()===x&&/^[1-9][0-9]{0,77}$/.test(x)&&BigInt(x)<(1n<<256n)
export function makeVerifyRequest(header,requirements,policy,now){
 if(typeof header!=='string'||header.length>16384||! /^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(header))throw Error('base64')
 const decoded=Buffer.from(header,'base64');if(decoded.toString('base64')!==header)throw Error('base64 canonical')
 const raw=new TextDecoder('utf-8',{fatal:true}).decode(decoded),h=JSON.parse(raw),r=requirements,a=h?.payload
 if(JSON.stringify(h)!==raw)throw Error('noncanonical JSON (duplicate keys or formatting)')
 if(!r||!a||h.x402Version!==1||h.scheme!=='exact'||r.scheme!=='exact'||h.network!==r.network||!Object.hasOwn(chains,r.network))throw Error('network/version/scheme')
 const chain=chains[r.network]
 if(!hex(r.asset,20)||r.asset.toLowerCase()!==tokens[chain]||!hex(a.asset,20)||a.asset.toLowerCase()!==tokens[chain]||!hex(r.payTo,20)||!hex(a.from,20)||!hex(a.to,20)||a.to.toLowerCase()!==r.payTo.toLowerCase()||!hex(a.nonce,32)||!hex(a.signature,65)||!qty(a.value)||!qty(r.maxAmountRequired)||a.value!==r.maxAmountRequired)throw Error('payment fields')
 if(!Number.isSafeInteger(now)||!Number.isSafeInteger(a.validAfter)||!Number.isSafeInteger(a.validBefore)||!Number.isSafeInteger(r.maxTimeoutSeconds)||r.maxTimeoutSeconds<=0||a.validAfter<0||now<=a.validAfter||now>=a.validBefore||a.validBefore-now>r.maxTimeoutSeconds)throw Error('time')
 if(!policy||policy.chain!==chain||policy.asset!==tokens[chain]||policy.agent!==a.from.toLowerCase()||!policy.recipients?.includes(a.to.toLowerCase()))throw Error('local policy scope')
 const row={chain,asset:tokens[chain],agent:a.from.toLowerCase(),revision:policy.revision,recipient:a.to.toLowerCase(),units:a.value,nonce:a.nonce.toLowerCase()}
 // The original validated header is preserved. Caller must authenticate the remote verifier and validate signature.
 return {row,verification:'not_verified',action:false,request:{path:'/v2/x402/verify',headers:{'Content-Type':'application/json','X402-Version':'1'},body:{x402Version:1,paymentHeader:header,paymentRequirements:r}}}
}
