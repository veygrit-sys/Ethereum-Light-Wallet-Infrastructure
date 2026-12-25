"""Re-run both writers, buffered serial and previous supported cases."""
import sys,subprocess,tempfile
from pathlib import Path
import study
root,build=map(Path,sys.argv[1:])
study.audit_inputs(root)
with tempfile.TemporaryDirectory() as d:
    dst=Path(d)/'test'
    n=0
    for key,v in study.cases.items():
        for mode in [*study.methods(key),'queued','pool']:
            if mode=='sdk':continue
            args=[build/mode,root/key,dst]
            subprocess.run(args,check=True,timeout=25,stdout=subprocess.DEVNULL)
            assert dst.stat().st_size==v['bytesOut'] and study.digest(dst)==v['responseSHA']
            n+=1
            dst.unlink()
print(n,'full output checks')
