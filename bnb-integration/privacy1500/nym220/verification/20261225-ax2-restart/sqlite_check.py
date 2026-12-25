"""Check recovery of a durable SQL result row under abrupt local process exits."""
from itertools import product
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory


def child(db, cut):
    connection = sqlite3.connect(db, isolation_level=None)
    connection.execute("PRAGMA synchronous=FULL")
    connection.execute("BEGIN IMMEDIATE")
    if cut == "before_insert":
        os._exit(41)
    connection.execute("INSERT OR IGNORE INTO view_result VALUES (?,?)", ("mock-1", "ok"))
    if cut == "before_commit":
        os._exit(41)
    connection.execute("COMMIT")
    if cut == "after_commit":
        os._exit(41)
    connection.close()


def run():
    cuts = ("before_insert", "before_commit", "after_commit")
    count = invocations = 0
    for sequence in product(cuts, repeat=3):
        with TemporaryDirectory() as directory:
            db = str(Path(directory) / "result.sqlite3")
            with sqlite3.connect(db) as connection:
                connection.execute("CREATE TABLE view_result (key TEXT PRIMARY KEY, result TEXT NOT NULL)")
            for cut in (*sequence, "none", "none"):
                proc = subprocess.run([sys.executable, __file__, db, cut], check=False)
                assert proc.returncode == (0 if cut == "none" else 41)
                invocations += 1
            with sqlite3.connect(db) as connection:
                rows = connection.execute("SELECT key,result FROM view_result").fetchall()
            assert rows == [("mock-1", "ok")], (sequence, rows)
        count += 1
    return {"sqlite": sqlite3.sqlite_version, "sequences": count,
            "process_invocations": invocations, "unique_durable_rows": count}


if __name__ == "__main__":
    if len(sys.argv) == 3:
        child(sys.argv[1], sys.argv[2])
    else:
        print(json.dumps(run(), indent=2))
