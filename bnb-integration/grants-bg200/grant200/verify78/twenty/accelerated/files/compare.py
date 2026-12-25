"""File-to-file replay of the suffix experiment, preserving the original scope."""
from pathlib import Path
import os, sys
if not __debug__:
    raise SystemExit('assertions required')
sys.dont_write_bytecode = True
os.chdir(Path(__file__).resolve().parents[2])
sys.path.insert(0, str(Path.cwd()))
import bench
bench.verify()
bench.profiles = ['sparse', 'mixed', 'combined']
raw = Path('accelerated/files/observations.csv')
if len(sys.argv) > 1:
    if len(sys.argv) != 3 or sys.argv[1] != '--run':
        raise SystemExit('--run FIXTURES')
    binary = (Path(os.environ['BUDGET_BUILD']) / 'review').resolve()
    bench.run(Path(sys.argv[2]), binary, raw, False)
bench.report(raw)
