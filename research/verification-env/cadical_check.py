"""Independent direct CNF cardinality encoding; enumerate truth assignments separately."""
from itertools import combinations, product
from pathlib import Path
import hashlib, json, subprocess, tempfile

def lower(n,k):
    if k<=0:return []
    if k>n:return [()]
    return [tuple(c) for c in combinations(range(1,n+1),n-k+1)]
def upper(n,k):
    if k<0:return [()]
    if k>=n:return []
    return [tuple(-v for v in c) for c in combinations(range(1,n+1),k+1)]
def solve(n,clauses,expected,root):
    path=root/'case.cnf'
    data=f'p cnf {n} {len(clauses)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses)
    path.write_text(data)
    r=subprocess.run(['cadical',str(path)],capture_output=True,text=True,timeout=30)
    if r.returncode not in (10,20):raise RuntimeError(r.stdout+r.stderr)
    sat=r.returncode==10
    # Independent finite truth table, not a substitute for arbitrary-size UNSAT certificates.
    possible=any(all(any(bits[abs(l)-1]==(l>0) for l in c) for c in clauses) for bits in product((False,True),repeat=n))
    assert sat==possible==expected
    if sat:
        lits=[int(v) for s in r.stdout.splitlines() if s.startswith('v ') for v in s[2:].split() if v!='0']
        model={abs(v):v>0 for v in lits}
        assert len(model)==n and all(any(model[abs(l)]==(l>0) for l in c) for c in clauses)
    return {"sha256":hashlib.sha256(data.encode()).hexdigest(),"sat":sat}
def main():
    out=[]
    with tempfile.TemporaryDirectory() as d:
        for n in (4,8):
            for k in range(n+1):
                for ub,expected in ((k-1,False),(k,True)):
                    out.append({"n":n,"lower":k,"upper":ub,**solve(n,lower(n,k)+upper(n,ub),expected,Path(d))})
    print(json.dumps({"queries":len(out),"finite_truth_table_crosscheck":True,"records":out},indent=2))
if __name__=='__main__':main()
