"""Check the two-condition commit rule and a missing-capacity guard."""
import subprocess
import sys
import tempfile
from pathlib import Path

# Variables: staged fits, renamed, new snapshot visible.
# The visibility bit equals the conjunction, or rename only in the control.
for safe, clauses, expected in [
    (True, [[-3, 1], [-3, 2], [-1, -2, 3]], 20),
    (False, [[-3, 2], [-2, 3]], 10),
]:
    clauses += [[-1], [3]]
    with tempfile.TemporaryDirectory() as directory:
        p = Path(directory) / 'snapshot.cnf'
        p.write_text('p cnf 3 ' + str(len(clauses)) + '\n' +
                     ''.join(' '.join(map(str, c)) + ' 0\n' for c in clauses))
        res = subprocess.run([sys.argv[1], '-q', str(p)], capture_output=True)
        assert res.returncode == expected
        print(f'capacity_guard={safe} cadical_exit={res.returncode}')
