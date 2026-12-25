"""New matched observations, limited to the three multiple-recipient workloads."""
from pathlib import Path
import os,sys
sys.dont_write_bytecode=True
os.chdir(Path(__file__).resolve().parents[1])
sys.path.insert(0,str(Path.cwd()))
import bench
bench.verify()
bench.profiles=['sparse','mixed','combined']
raw=Path('accelerated/observations.csv')
if len(sys.argv)>1:
 if len(sys.argv)!=3 or sys.argv[1]!='--run':raise SystemExit('--run FIXTURES')
 binary=Path(os.environ['BUDGET_BUILD'])/'review.node'
 bench.run(Path(sys.argv[2]),binary,raw,True)
bench.report(raw)
