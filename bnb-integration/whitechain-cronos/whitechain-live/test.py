import pathlib,json,copy,sys
from verify import *
root=pathlib.Path(sys.argv[1]);m=load(root);work=pathlib.Path(sys.argv[2])
d=json.loads((work/'mainnet.json').read_text());h=next(r['result'] for r in d['l2'] if r['method']=='eth_getBlockByNumber');proofs=[r for r in d['l2'] if r['method']=='eth_getProof']
good,err=verify_set(m,h,proofs);assert sum(x['paths'] for x in good)==7 and not err
for f in ('hash','stateRoot','withdrawalsRoot'):
 bad={**h,f:'0x'+'00'*32}
 try:header(m,bad)
 except ValueError:pass
 else:raise AssertionError('changed header accepted')
for key,value in [('balance','0x1234'),('storageHash','0x'+'00'*32),('address','0x'+'00'*20),('accountProof',[])]:
 p=copy.deepcopy(proofs[0]);p['result'][key]=value
 good,err=verify_set(m,h,[p]);assert not good and err
p=copy.deepcopy(proofs[1]);p['result']['storageProof'][0]['value']='0x1234';good,err=verify_set(m,h,[p]);assert not good and err
p=copy.deepcopy(proofs[1]);p['params'][2]='0x1';good,err=verify_set(m,h,[p]);assert not good and err
print('9 mutation checks passed; mainnet 7 paths')
