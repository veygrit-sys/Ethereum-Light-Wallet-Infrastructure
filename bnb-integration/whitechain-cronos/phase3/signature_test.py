"""Locally generated synthetic authorizations; no production keys or actual transaction."""
from eip3009 import *
import json
from cryptography.hazmat.primitives.asymmetric import ec,utils
from cryptography.hazmat.primitives import hashes
# Fixed public test key, never funded or used to submit transactions.
k=ec.derive_private_key(1,ec.SECP256K1())
pub=k.public_key().public_numbers()
addr='0x'+keccak(word(pub.x)+word(pub.y))[-20:].hex()
need(addr=='0x7e5f4552091a69125d5dfcb7b8c2659029395bdf','known key address')
tokens={25:'0xf951ec28187d9e5ca673da8fe6757e6f0be5f77c',338:'0xc01efaaf7c5c61bebfaeb358e1161b537b8bc0e0'}
valid=invalid=0
for chain,token in tokens.items():
 d={'name':'Bridged USDC (Stargate)','version':'1','chainId':chain,'verifyingContract':token}
 for i in range(8):
  a={'from':addr,'to':'0x'+'31'*20,'value':str(10**18+i),'validAfter':1,'validBefore':180,'nonce':'0x'+word(i).hex(),'asset':token}
  h=typed_digest(d,a);r,s=utils.decode_dss_signature(k.sign(h,ec.ECDSA(utils.Prehashed(hashes.SHA256()))));s=min(s,N-s)
  for v in (27,28):
   try:
    if recover(h,r,s,v)==addr:break
   except ValueError:pass
  else:raise AssertionError('no recovery')
  a['signature']='0x'+(word(r)+word(s)+bytes([v])).hex()
  need(verify(d,a,100)['signer']==addr,'valid');valid+=1
  cases=[({**d,'chainId':338 if chain==25 else 25},a,100),({**d,'name':'WrongDomain'},a,100),({**d,'version':'2'},a,100),(d,{**a,'to':'0x'+'42'*20},100),(d,{**a,'value':str(10**18+i+1)},100),(d,{**a,'nonce':'0x'+word(i+1).hex()},100),(d,a,180),(d,{**a,'from':'0x'+'42'*20},100),(d,{**a,'signature':'0x'+(word(r)+word(N-s)+bytes([55-v])).hex()},100),(d,{**a,'signature':'0x'+(word(r)+word(s)+bytes([55-v])).hex()},100)]
  for dd,aa,now in cases:
   try:verify(dd,aa,now)
   except ValueError:invalid+=1
   else:raise AssertionError('modification accepted')
print(json.dumps({'valid_signatures':valid,'negative_cases':invalid,'source':'synthetic messages, native cryptography signs prehashed digest; known EIP typehash and test-key address checked','domain_authentication':'not performed','onchain_nonce':'not checked','settlement':False}))
