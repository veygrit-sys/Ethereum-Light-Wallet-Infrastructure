"""Whole panel after allocation guard. Never dispatch by workload name."""
from pathlib import Path
import json,sys,os
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from trial import study
study.here=here
study.cases.update(json.loads((here.parent/'opaque/manifest.json').read_text()))
study.methods=lambda k:['sdk','pool','steady','ahead']
if __name__=='__main__':
    if len(sys.argv)>1:
        if len(sys.argv)!=3 or sys.argv[1]!='--run':raise SystemExit('--run FRAMES')
        study.run(Path(sys.argv[2]).resolve(),Path(os.environ['BUDGET_BUILD']).resolve())
    study.summary()
