"""Complete output, same 24 method orders and nonoverwriting logger as supplement 04."""
from pathlib import Path
import os,sys,hashlib
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
b=(here.parent/'study.py').read_bytes()
assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='ce25666a2678d33bd6c7557aa15549e292ffd851'
import study
study.here=here
study.methods=lambda k:['sdk','pool','buckets','steady']
if __name__=='__main__':
    if len(sys.argv)>1:
        if len(sys.argv)!=3 or sys.argv[1]!='--run':raise SystemExit('--run FRAMES')
        study.run(Path(sys.argv[2]).resolve(),Path(os.environ['BUDGET_BUILD']).resolve())
    study.summary()
