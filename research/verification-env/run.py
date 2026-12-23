"""Fail-closed local Lean + SAT + SMT gate; optional pinned upstream proof audit."""
from pathlib import Path
import argparse, hashlib, json, os, re, subprocess, sys, time
from environment import BASE,load,sha
def call(cmd,env,cwd=None,timeout=120):
    r=subprocess.run(cmd,env=env,cwd=cwd,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout)
    if r.returncode:raise RuntimeError(r.stdout)
    return r.stdout
def audit_lean(source,env):
    text=source.read_text()
    assert not re.search(r'\b(sorry|admit|axiom|native_decide|unsafe)\b',text)
    r=call(['lean','-j2',str(source)],env)
    lines=r.strip().splitlines()
    expected=(BASE/'lean-axioms.txt').read_text().strip().splitlines()
    assert lines==expected and len(lines)==4,(lines,expected)
    return lines
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--env-root',type=Path,default=os.environ.get('VEYG_RESEARCH_ENV'))
    p.add_argument('--integration-root',type=Path,default=BASE.parents[1])
    p.add_argument('--audit-dir',type=Path,help='offline exact upstream submission files, see upstream-audit-lock.json')
    a=p.parse_args()
    if not a.env_root:raise SystemExit('set VEYG_RESEARCH_ENV or --env-root')
    t=time.monotonic();env,versions=load(a.env_root.resolve())
    lean=audit_lean(BASE/'OneSlot.lean',env)
    sat=json.loads(call([sys.executable,'-B',str(BASE/'cadical_check.py')],env))
    assert sat==json.loads((BASE/'cadical-result.json').read_text())
    smt=json.loads(call([sys.executable,'-B',str(a.integration_root.resolve()/'integration/ex_checks.py')],env))
    assert smt['sat_checks']==28 and list(smt['smt_queries'].values())==['unsat','sat','unsat']
    result={'versions_and_integrity':versions,'lean':{'status':'passed','declarations':4,'axioms':lean},'cadical':{'status':'passed','queries':sat['queries'],'truth_table_crosscheck':True},'smt':smt['smt_queries'],'sympy_sat':smt['sat_checks'],'upstream_lean':'not_requested'}
    if a.audit_dir:
        lock=json.loads((BASE/'upstream-audit-lock.json').read_text())
        for f in lock['files']:
            b=(a.audit_dir/Path(f['path']).name).read_bytes()
            assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==f['blob'],f
        code="import verify_real,pathlib; out=verify_real.audit(); assert out==pathlib.Path('real-axioms.txt').read_bytes(); print(len(out.splitlines()))"
        n=call([sys.executable,'-B','-c',code],env,cwd=a.audit_dir,timeout=600)
        result['upstream_lean']={'status':'passed','declarations':int(n.strip()),'commit':lock['commit'],'scope':'Lean audit only; numerical suite not run'}
    result['elapsed_s']=round(time.monotonic()-t,3)
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    if not __debug__:raise SystemExit('enable Python assertions')
    main()
