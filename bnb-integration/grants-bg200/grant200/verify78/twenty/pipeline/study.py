"""Fixed-order, fresh process file trials of the previous and current reviewers."""
from pathlib import Path
import csv, subprocess, sys, hashlib, tempfile, time, os, json, math, statistics
from itertools import permutations
here=Path(__file__).resolve().parent
os.chdir(here.parent)
sys.path.insert(0,str(here.parent))
from pins import verify
if not __debug__: raise RuntimeError("enable Python assertions")
verify()
cases=json.loads(Path("manifest.json").read_text())|json.loads((here/'extra.json').read_text())
def methods(key):
    return ['sdk','serial','review']+([] if key.startswith('utf8') else ['previous'])
def orders():
    for r in (1,2):
        keys=list(cases)[::1 if r==1 else -1]
        for j in range(12):
            for i,key in enumerate(keys[j:]+keys[:j]):
                names=methods(key)
                if len(names)==3:
                    order=list(permutations(names))[(j+r+i)%6]
                else:
                    # All 24 permutations once over two rounds. For the first
                    # round take three cyclic bases and rotate each four times.
                    offset=(j+r)%4
                    rest=list(permutations(names[1:]))[(r-1)*3+j//4]
                    seq=[names[0],*rest]
                    order=seq[offset:]+seq[:offset]
                for slot,m in enumerate(order):
                    yield r,j+1,key,slot+1,m
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,'sha256').hexdigest()
def audit_inputs(root):
    for key,v in cases.items():
        assert digest(root/key)==v['inputSHA'] and (root/key).stat().st_size==v['bytesIn']
def run(root,build):
    audit_inputs(root)
    executables={m:build/m for k in cases for m in methods(k) if m!='sdk'}
    hashes={k:digest(v) for k,v in executables.items()}
    with tempfile.TemporaryDirectory(dir=root) as d,(here/'observations.csv').open("x") as f:
        dst=Path(d)/"artifact"
        w=csv.writer(f,lineterminator='\n')
        w.writerow('round pair case order method ms rss_KiB wall_ms bytes sha256'.split())
        for r,j,k,i,m in orders():
            args=(['node','adapter.mjs'] if m=='sdk' else [executables[m]])+[root/k,dst]
            begin=time.perf_counter_ns()
            ms,rss=subprocess.check_output(args,text=True,timeout=40).strip().split(',')
            wall=(time.perf_counter_ns()-begin)/1e6
            n=dst.stat().st_size
            h=digest(dst)
            assert h==cases[k]['responseSHA'] and n==cases[k]['bytesOut'],(r,j,k,m)
            dst.unlink()
            w.writerow([r,j,k,i,m,ms,rss,f'{wall:.6f}',n,h])
            f.flush()
            if k=="combined-varied" and m=="review":print(r,j,ms,file=sys.stderr,flush=True)
    audit_inputs(root)
    assert hashes=={k:digest(v) for k,v in executables.items()}
def summary():
    rows=list(csv.DictReader((here/'observations.csv').open()))
    for rec,planned in zip(rows,orders(),strict=True):
        assert [rec[k] for k in "round pair case order method".split()]==list(map(str,planned))
        v=cases[rec['case']]
        assert int(rec['bytes'])==v['bytesOut'] and rec['sha256']==v['responseSHA']
        assert 0<float(rec['ms'])<=float(rec['wall_ms'])<math.inf and int(rec['rss_KiB'])>0
    writer=csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow("round case method ms p95 mad rss_KiB wall_ms sdk_ratio wins20 saved_pct stable half".split())
    median=statistics.median
    for r in (1,2):
        for k in cases:
            def vec(m,col):
                return [float(a[col]) for a in rows if a['method']==m and int(a['round'])==r and a['case']==k]
            a=vec('sdk','ms')
            for m in methods(k):
                b=vec(m,'ms')
                assert len(a)==len(b)==12
                ratio=median(a)/median(b)
                wins=sum(x>=20*y for x,y in zip(a,b))
                rss=int(max(vec(m,'rss_KiB')))
                base=max(vec('sdk','rss_KiB'))
                v=[r,k,m,median(b),max(b),median(abs(y-median(b)) for y in b),rss,
                   median(vec(m,'wall_ms')),ratio,wins,100*(1-rss/base),int(wins>=11 and ratio>=20),int(rss*2<=base)]
                writer.writerow([f'{x:.6f}' if isinstance(x,float) else x for x in v])
if __name__=='__main__':
    if len(sys.argv)>1:
        if len(sys.argv)!=3 or sys.argv[1]!='--run':raise SystemExit('--run FRAMES')
        run(Path(sys.argv[2]).resolve(),Path(os.environ['BUDGET_BUILD']).resolve())
    summary()
