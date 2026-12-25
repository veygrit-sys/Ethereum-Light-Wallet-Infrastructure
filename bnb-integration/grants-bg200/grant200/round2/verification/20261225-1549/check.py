"""Separate-process replay diagnostic on the pinned local SQLite fixture."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

from store import reserve, setup, snapshot


def process(path, scope, request, amount, limit):
    code = "import sys; from store import reserve; print(reserve(sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),'synthetic'))"
    result = subprocess.run(
        [sys.executable, "-B", "-c", code, str(path), scope, request, str(amount), str(limit)],
        capture_output=True, text=True, check=True, timeout=12,
    )
    return result.stdout.strip()


def from_history(audit, requests, limit):
    used = 0
    outcomes = []
    for seq, scope, request, actual in audit:
        assert seq == len(outcomes) + 1 and scope == "test"
        amount = requests[request]
        expected = "candidate" if used + amount <= limit else "hold"
        if expected == "candidate":
            used += amount
        outcomes.append((actual, expected))
    return used, outcomes


def main(root):
    main_db = root / "parallel.db"
    setup(main_db)
    requests = {f"entry-{i:02}": amount for i, amount in enumerate([41, 31, 23, 11] * 5)}
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda k: (k, process(main_db, "test", k, requests[k], 150)), requests))
    rows, audit = snapshot(main_db)
    assert len(audit) == len(results) == len(requests)
    assert dict(results) == {request: actual for _, _, request, actual in audit}
    used, outcomes = from_history(audit, requests, 150)
    assert all(a == b for a, b in outcomes)
    assert used == sum(int(row[3]) for row in rows) <= 150
    assert len(rows) == sum(result == "candidate" for _, result in results)

    feeds = [(root / "first.db", 1), (root / "second.db", 2)]
    states = []
    histories = []
    for path, amount in feeds:
        setup(path)
        assert reserve(path, "test", "one", amount, 10, "synthetic") == "candidate"
        state, history = snapshot(path)
        states.append(state)
        histories.append(history)
    assert states[0] != states[1] and histories[0] == histories[1]
    print(json.dumps({
        "unique_process_requests": len(requests),
        "verified_decisions": len(audit),
        "same_audit_distinct_amount_counterexample": [state[0][3] for state in states],
        "replay_requires_original_inputs": True,
    }, indent=2))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        main(Path(directory))
