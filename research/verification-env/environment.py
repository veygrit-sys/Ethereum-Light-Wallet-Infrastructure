"""Offline version/identity checks and explicit environment activation."""
from pathlib import Path
import ctypes as C, ctypes.util, hashlib, json, os, subprocess
BASE=Path(__file__).resolve().parent
LOCK=json.loads((BASE/'toolchain-lock.json').read_text())
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):h.update(chunk)
    return h.hexdigest()
def output(cmd,cwd=None,env=None):
    return subprocess.check_output(cmd,cwd=cwd,env=env,text=True,stderr=subprocess.STDOUT).strip()
def check_sources(compiler,source,packages):
    v=output([str(compiler/'bin/lean'),'--version'])
    assert 'version '+LOCK['lean_version']+',' in v and LOCK['lean_commit'] in v,v
    c=output([str(compiler/'bin/cadical'),'--version'])
    assert c==LOCK['cadical_version'],c
    assert output(['git','-C',str(source),'write-tree'])==LOCK['mathlib_tree']
    subprocess.run(['git','-C',str(source),'diff','--quiet'],check=True)
    for name,rev in LOCK['packages'].items():
        p=packages/name
        assert output(['git','-C',str(p),'rev-parse','HEAD'])==rev,name
        subprocess.run(['git','-C',str(p),'diff','--quiet','HEAD'],check=True)
    return v,c
def plan():
    p=BASE/'cache-plan.tsv'
    assert sha(p)==LOCK['cache_plan_sha256']
    d={}
    for line in p.read_text().splitlines():
        name,archive,deps=line.split('\t')
        assert name not in d and archive.endswith('.ltar') and '/' not in archive
        d[name]=(archive,[x for x in deps.split(',') if x])
    assert len(d)==LOCK['cache_plan_modules']
    return d
def lib_paths(cache):
    b=cache/'.lake'
    r=[b/'build/lib/lean']+sorted((b/'packages').glob('*/.lake/build/lib/lean'))
    assert all(x.is_dir() for x in r)
    return r
def profile(compiler,cache):
    return {**os.environ,'PATH':str(compiler/'bin')+os.pathsep+os.environ.get('PATH',''),'LEAN_PATH':os.pathsep.join(str(x) for x in lib_paths(cache)),'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
def artifact_paths(cache):
    paths=lib_paths(cache); result={}
    for m in plan():
        rel=Path(*m.split('.')).with_suffix('.olean')
        hit=[p/rel for p in paths if (p/rel).is_file()]
        assert len(hit)==1,(m,hit)
        # Include any separate private/server/kernel and IR objects available for this module.
        for a in (hit[0],Path(str(hit[0])+'.private'),Path(str(hit[0])+'.server'),hit[0].with_suffix('.ir')):
            if a.is_file():result[str(a.relative_to(cache))]=sha(a)
    return result
def seal(root,compiler,source,packages,cache):
    root.mkdir(exist_ok=True,parents=True)
    check_sources(compiler,source,packages)
    m=artifact_paths(cache)
    manifest=root/'artifact-sha256.json'
    manifest.write_text(json.dumps(m,sort_keys=True,indent=2)+'\n')
    conf={'compiler':str(compiler),'source':str(source),'packages':str(packages),'cache':str(cache),'artifact_manifest_sha256':sha(manifest)}
    (root/'environment.json').write_text(json.dumps(conf,indent=2)+'\n')
def load(root):
    c=json.loads((root/'environment.json').read_text())
    compiler,source,packages,cache=(Path(c[k]) for k in ('compiler','source','packages','cache'))
    lean,cadical=check_sources(compiler,source,packages)
    m=root/'artifact-sha256.json';assert sha(m)==c['artifact_manifest_sha256']
    assert artifact_paths(cache)==json.loads(m.read_text()),'Lean cache artifact mismatch'
    z=C.CDLL(ctypes.util.find_library('z3') or 'libz3.so.4')
    vals=[C.c_uint() for _ in range(4)];z.Z3_get_version(*(C.byref(x) for x in vals))
    zv='.'.join(str(x.value) for x in vals)
    assert zv==LOCK['z3_version'],zv
    return profile(compiler,cache),{'lean':lean,'cadical':cadical,'z3':zv,'mathlib_tree':LOCK['mathlib_tree'],'packages':len(LOCK['packages']),'modules':len(plan()),'artifacts':len(json.loads(m.read_text())),'artifact_manifest_sha256':sha(m)}
