"""Verify the concentrated-label counterexample with a four-variable SAT instance."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def solve(executable, clauses):
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "case.cnf"
        path.write_text(f"p cnf 4 {len(clauses)}\n" +
                        "".join(" ".join(map(str, row)) + " 0\n" for row in clauses))
        run = subprocess.run([executable, "-q", path], capture_output=True, timeout=10)
    return {10: "sat", 20: "unsat"}[run.returncode]


if __name__ == "__main__":
    # Variables 1 and 2 are observed P with no allowed error. Variables
    # 3 and 4 are observed D with at most one false direct label.
    base = [[1], [2], [-3, -4]]
    status = [solve(sys.argv[1], base + claim) for claim in
              [[[-1, -2], [-3, -4]], [], [[1], [2], [3], [4]]]]
    assert status == ["unsat", "sat", "unsat"]
    print(json.dumps({"protected_operations_0_1_2": status}))
