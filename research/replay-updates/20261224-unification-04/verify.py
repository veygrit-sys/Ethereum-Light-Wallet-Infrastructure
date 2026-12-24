"""Offline unification check. Copy only pinned inputs into a temporary directory."""
from collections import Counter
from pathlib import Path
import argparse,csv,hashlib,json,os,subprocess,sys,tempfile

here=Path(__file__).resolve().parent

def check(ok,reason):
    if not ok:raise ValueError(reason)

def read_pins(src,temp):
    raw=(here/'pins.tsv').read_bytes()
    check(hashlib.sha256(raw).hexdigest()=='277796d2094ab75598621c1096501357aff22fedd3381fc7f8c08817461f7a36','pin table')
    rows=list(csv.DictReader(raw.decode().splitlines(),delimiter='\t'))
    hist=Counter()
    for row in rows:
        rel=Path(row['repository'])/row['path']
        check(not rel.is_absolute() and '..' not in rel.parts,'unsafe path')
        data=(src/rel).read_bytes()
        digest=hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()
        check(digest==row['blob'],'Git blob mismatch '+str(rel))
        dest=temp/rel
        check(not dest.exists(),'duplicate pin')
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
        hist[row['repository']]+=1
    check(len(rows)==68 and len(hist)==5,'coverage')
    print('verified before execution',len(rows),dict(hist),flush=True)
def invoke(cwd,*args):
    p=subprocess.run([sys.executable,'-B',*map(str,args)],cwd=cwd,
            env={k:v for k,v in os.environ.items() if k not in ('PYTHONPATH','PYTHONOPTIMIZE')},
            stdout=-1,stderr=-2,text=True,check=False)
    if p.returncode:raise RuntimeError(p.stdout)
    return p.stdout

def main():
    p=argparse.ArgumentParser()
    p.add_argument('parent',type=Path,nargs='?',default=here.parents[3])
    p.add_argument('--formal',action='store_true')
    a=p.parse_args()
    with tempfile.TemporaryDirectory() as d:
        base=Path(d)
        read_pins(a.parent,base)
        common=base/'Ethereum-research/research/ex1000/unification/04'
        prob=base/'Ethereum-Query-Privacy/reports/06-20261223/ex1000/unification-04'
        wallet=base/'Ethereum-Wallet-Recovery/research/ex1000/unification-04'
        proof=base/'Ethereum-State-Proof-Compression'
        exp=proof/'research/ex1000/unification-04'
        table=base/'Ethereum-Light-Wallet-Infrastructure/paper/data/cache.csv'
        print(invoke(common,'run.py',*(['--formal'] if a.formal else [])),end='',flush=True)
        sample=json.loads(invoke(prob,'policy.py','--cert',common/'latent/certificates.json'))
        saved=json.loads((prob/'results.json').read_text())
        for obj in (sample,saved):
            for key in ('python','arch','system','benchmark'):obj.pop(key)
        check(sample==saved,'policy')
        print('Query privacy: policy distribution and mutation controls PASS',flush=True)
        tests=invoke(wallet,'-m','unittest','-v')
        check('Ran 4 tests' in tests and tests.strip().endswith('OK'),'wallet tests')
        timing=invoke(wallet,'bench.py')
        check('PASS identical costs and lexicographic plans' in timing,'wallet plans')
        print('Wallet: allocation tests and plan equivalence PASS',flush=True)
        for script,log in [('robust','robust'),('replay','results')]:
            observed=invoke(exp,script+'.py',table,proof)
            check(observed==(exp/(log+'.txt')).read_text(),'replay differs '+script)
            print('State proof:',script,'exact replay PASS',flush=True)
if __name__=='__main__':main()
