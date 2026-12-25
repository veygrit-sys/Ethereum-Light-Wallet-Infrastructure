"""Independent byte-level checks, outside the timed process."""
import subprocess,sys,tempfile
from pathlib import Path
from trial import study
root,build=map(Path,sys.argv[1:3])
study.audit_inputs(root)
with tempfile.TemporaryDirectory() as d:
    dst=Path(d)/'out'
    checks=0
    for name,v in study.cases.items():
        for impl in sys.argv[3:] or ['buckets','steady','two']:
            subprocess.run([build/impl,root/name,dst],check=True,timeout=30,stdout=subprocess.DEVNULL)
            assert dst.stat().st_size==v['bytesOut'] and study.digest(dst)==v['responseSHA'],(name,impl)
            dst.unlink()
            checks+=1
study.audit_inputs(root)
print(checks,'full outputs matched')
