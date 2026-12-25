"""Fresh balanced replay. Three-stage output vs two-stage and serial controls."""
from pathlib import Path
import os,sys
target=Path(__file__).resolve().parent
sys.path.insert(0,str(target.parent))
import study
study.here=target
study.cases={k:v for k,v in study.cases.items() if k.startswith(('combined-','utf8-'))}
study.methods=lambda k:['sdk','serial','review','queued']
if __name__=='__main__':
    if len(sys.argv)>1:
        if len(sys.argv)!=3 or sys.argv[1]!='--run':raise SystemExit('--run FRAMES')
        study.run(Path(sys.argv[2]).resolve(),Path(os.environ['BUDGET_BUILD']).resolve())
    study.summary()
