"""Check the previously accepted uniform-duration formula against state flows."""
import argparse
from fractions import Fraction as Q
from hashlib import sha1
import json
from pathlib import Path
import runpy


def reference(n,deadline):
    if n==1:
        p=min(3,max(0,deadline))*Q(1,3)
        return p,p
    if deadline<n:
        return Q(0),Q(0)
    if deadline>=3*n:
        return Q(1),Q(1)

    def upper(slack):
        return Q(n,max(3*(n-slack),2*n-slack))

    if deadline<2*n:
        return Q(0),upper(deadline-n)
    return 1-upper(3*n-deadline-1),Q(1)


def pinned(path,blob):
    raw=path.read_bytes()
    assert sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==blob
    return runpy.run_path(str(path))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("flow",type=Path)
    parser.add_argument("adapter",type=Path)
    args=parser.parse_args()
    source=pinned(args.flow,"286ff9c1d728f23404a78661d1527688e0755fea")
    solver=pinned(args.adapter,"1f874b5b2e9052cbd72f97ac6af39376f724e9d4")
    flow=source["compact_rows"]
    numeric=source["numeric"]
    smt=source["smt"]
    uniform=(Q(1,3),)*3
    n_lp=0
    n_joint=0
    for n in range(1,15):
        rows,supports=[uniform]*n,[(1,2,3)]*n
        for deadline in range(3*n+2):
            target=reference(n,deadline)
            assert numeric(flow(rows,supports,deadline))==target,(n,deadline,target)
            n_lp+=1
            if n<=5:
                assert numeric(source["joint_rows"](rows,supports,deadline))==target
                n_joint+=1
    selected=[(1,1),(2,1),(2,2),(2,3),(2,4),(2,5),(3,4),(3,5),(3,6),(4,7),(4,8),(5,9),(5,10)]
    result=[]
    def timed_solve(text):
        return solver["solve"]("(set-option :timeout 1500)\n"+text)
    for n,B in selected:
        l,u=reference(n,B)
        instance=flow([uniform]*n,[(1,2,3)]*n,B)
        tests=(("=",l),("<",l),("=",u),(">",u))
        status=smt(instance,tests,timed_solve,solver["qlit"])
        assert all(actual in (expected,"unknown") for actual,expected in
                   zip(status,["sat","unsat","sat","unsat"]))
        result.append(dict(stages=n,deadline=B,lower=str(l),upper=str(u),qf_lra=status))
    outcomes=[status for row in result for status in row["qf_lra"]]
    print(json.dumps(dict(compact_lp=n_lp,direct_joint_lp=n_joint,exact_smt_sat=outcomes.count("sat"),
                          exact_smt_unsat=outcomes.count("unsat"),smt_unknown=outcomes.count("unknown"),
                          cases=result),indent=2))


if __name__=="__main__":
    main()
