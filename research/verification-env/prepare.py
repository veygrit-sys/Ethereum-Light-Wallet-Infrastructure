"""Prepare exactly the required Lean dependency closure from existing offline assets.
No downloader, no paid execution, no dependency-update commands.
"""
from pathlib import Path
import argparse,json,subprocess,time
from environment import LOCK,plan,check_sources,profile,seal
def main():
    p=argparse.ArgumentParser()
    for key in ('root','compiler','source','packages','archives'):p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args()
    root,compiler,source,packages,archives=(getattr(a,k).resolve() for k in ('root','compiler','source','packages','archives'))
    if root.exists():raise SystemExit('choose an unused output root')
    check_sources(compiler,source,packages); root.mkdir(parents=True)
    cache=root/'mathlib-cache';cache.mkdir()
    d=plan()
    expected={m for m,(f,_) in d.items() if not (archives/f).is_file()}
    avail=[str(archives/f) for f in sorted({f for f,_ in d.values() if (archives/f).is_file()})]
    for i in range(0,len(avail),100):
        subprocess.run([str(compiler/'bin/leantar'),'-C',str(cache),'--jobs','4','-x',*avail[i:i+100]],check=True,timeout=120)
    env=profile(compiler,cache); pending=set(expected);built=[]
    # Source compilation uses the exact tree, not an older archive with a similar module name.
    while pending:
        ready=sorted(m for m in pending if not (pending&set(d[m][1])))
        if not ready:raise RuntimeError('dependency cycle')
        for m in ready:
            if not m.startswith('Mathlib.'):raise RuntimeError('missing dependency package archive: '+m)
            rel=Path(*m.split('.'));out=cache/'.lake/build/lib/lean'/rel.with_suffix('.olean')
            out.parent.mkdir(exist_ok=True,parents=True)
            subprocess.run([str(compiler/'bin/lean'),'-j2','-o',str(out),str(rel.with_suffix('.lean'))],cwd=source,env=env,check=True,timeout=180)
            pending.remove(m);built.append(m)
    seal(root,compiler,source,packages,cache)
    (root/'prepare-result.json').write_text(json.dumps({'target_tree':LOCK['mathlib_tree'],'archives':len(avail),'rebuilt':built},indent=2)+'\n')
    print('prepared',len(d),'modules; rebuilt',len(built))
if __name__=='__main__':
    if not __debug__:raise SystemExit('enable Python assertions')
    main()
