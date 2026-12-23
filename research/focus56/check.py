"""Offline verification pilots. Run with path to pinned EX01-007 pareto.py."""
import hashlib, json, runpy, sys, subprocess, tempfile, shutil, os
from pathlib import Path
from fractions import Fraction as F
from itertools import product

def rup(clauses,proof):
    # Strict LRAT subset: sequential additions, positive ordered RUP hints only.
    db=dict(enumerate(clauses,1))
    for line in proof.splitlines():
        i,*row=map(int,line.split())
        if i!=len(db)+1 or row.count(0)!=2 or row[-1]!=0:return False
        k=row.index(0)
        c,h=row[:k],row[k+1:-1]
        if not h or any(abs(x)>2 or -x in c for x in c):return False
        known={-x for x in c}
        for j,u in enumerate(h):
            if u not in db or known.intersection(db[u]):return False
            rem={x for x in db[u] if -x not in known}
            if j==len(h)-1:
                if rem:return False
            elif len(rem)==1:known.update(rem)
            else:return False
        db[i]=c
    return db[len(db)]==[]

def certificate(e,x,y):
    # max 16(x1+x2) under 0<=xi<=e. Dual min e*(y1+y2), yi>=16.
    return (len(x)==len(y)==2 and all(0<=t<=e for t in x)
            and min(y)>=16 and 16*sum(x)==e*sum(y))

def check(solve):
    g=[F(i,16) for i in range(17)]
    records=[]
    for e in g:
        x=max(product((0,e),repeat=2),key=sum)
        y=(16,16)
        assert certificate(e,x,y)
        assert not certificate(e,x,(15,16))
        assert not certificate(e,(e+1,e),y)
        values=[16*(a+b) for a,b in product(g,repeat=2) if max(a,b)<=e]
        assert max(values)==16*sum(x)==32*e
        records.append([str(e),list(map(str,x)),y])
        for f in g:
            lo,hi=sorted((e,f))
            assert all(64-32*hi<=64-32*t<=64-32*lo for t in g if lo<=t<=hi)
    # A raw emission on at least one of two seeds vs no raw allowed.
    clauses=[[1,2],[-1],[-2]]
    results=[]
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'case.cnf'
        proof=Path(d)/'proof'
        for count in (2,3):
            path.write_text(f'p cnf 2 {count}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses[:count]))
            r=subprocess.run(['cadical','-q','--no-binary','--lrat',str(path),str(proof)],capture_output=True,text=True,timeout=10)
            assert r.returncode==(10 if count==2 else 20)
            results.append([path.read_text(),r.stdout,proof.read_text()])
            if count==2:assert {-1,2}<=set(int(t) for l in r.stdout.splitlines() if l.startswith('v ') for t in l.split()[1:])
        s=proof.read_text()
        assert rup(clauses,s) and not rup(clauses,s.replace(' 3 0',' 99 0'))
    smt='(set-logic QF_LRA)(declare-const x Real)(declare-const y Real)(declare-const e Real)(assert (and (<= 0 e) (<= e 1) (<= 0 x) (<= 0 y) (<= x e) (<= y e)))'
    tests=[solve(smt+'(assert ('+op+' (+ x y) (* 2 e)))') for op in ('>','=')]
    assert tests==['unsat','sat']
    return dict(lp=records,mutants_rejected=35,interval_pairs=289,cnf=results,smt=tests)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    p=Path(sys.argv[1])
    if hashlib.sha256(p.read_bytes()).hexdigest()!='919bd4d9113f0e482d4e2097238605610fff15aa7ce7f9468bd40e8b980f075f':raise ValueError('solver adapter drift')
    print(json.dumps(check(runpy.run_path(str(p))['solve']),indent=2))
