"""Bounded check of conflicting terminal flags in two serialized transitions."""
import itertools
from pathlib import Path
import subprocess
import sys
import tempfile


def clauses(with_guard):
    # c1, s1, c2, s2 say whether local cancellation/settlement succeeds.
    result = [[-1, -2], [-3, -4], [1, 3], [2, 4]]
    if with_guard:
        result += [[-first, -second] for first in (1, 2) for second in (3, 4)]
    return result


for guard, expected in [(False, 10), (True, 20)]:
    rows = clauses(guard)
    solutions = sum(
        all(any(bits[abs(lit)-1] == (lit > 0) for lit in clause) for clause in rows)
        for bits in itertools.product((False, True), repeat=4)
    )
    with tempfile.TemporaryDirectory() as folder:
        f = Path(folder) / 'case.cnf'
        f.write_text(f'p cnf 4 {len(rows)}\n' + ''.join(' '.join(map(str, row)) + ' 0\n' for row in rows))
        proc = subprocess.run([sys.argv[1], '-q', str(f)], capture_output=True, text=True, check=False)
        assert proc.returncode == expected and (solutions == 0) == (expected == 20)
        print(f'guard={guard} satisfying={solutions} cadical_exit={proc.returncode}')
