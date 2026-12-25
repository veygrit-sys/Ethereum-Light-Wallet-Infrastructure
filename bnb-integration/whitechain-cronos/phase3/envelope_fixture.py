"""Generate one local synthetic payment envelope for bridge test, not broadcast."""
import json,base64
from eip3009 import *
key=ec.derive_private_key(1,ec.SECP256K1());q=key.public_key().public_numbers()
agent='0x'+keccak(word(q.x)+word(q.y))[-20:].hex()
asset='0xf951ec28187d9e5ca673da8fe6757e6f0be5f77c';pay='0x'+'31'*20
domain={'chainId':25,'name':'Bridged USDC (Stargate)','version':'1','verifyingContract':asset}
a={'from':agent,'to':pay,'asset':asset,'value':'100','validAfter':1,'validBefore':180,'nonce':'0x'+word(7).hex()}
h=typed_digest(domain,a);r,s=utils.decode_dss_signature(key.sign(h,ec.ECDSA(utils.Prehashed(hashes.SHA256()))));s=min(s,N-s)
for v in (27,28):
 if recover(h,r,s,v)==agent:break
else:raise ValueError('recovery')
a['signature']='0x'+(word(r)+word(s)+bytes([v])).hex()
header=base64.b64encode(json.dumps({'x402Version':1,'scheme':'exact','network':'cronos-mainnet','payload':a},separators=(',',':')).encode()).decode()
print(json.dumps({'header':header,'requirements':{'scheme':'exact','network':'cronos-mainnet','asset':asset,'payTo':pay,'maxAmountRequired':'100','maxTimeoutSeconds':120},'policy':{'chain':25,'asset':asset,'agent':agent,'revision':'r1','recipients':[pay]},'domain':domain}))
