"""Check one local writer's uncommitted row and a second writer's retry."""
from contextlib import closing
from itertools import product
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory


def classify_after_lock(connection, key, value):
    row = connection.execute("SELECT value FROM result WHERE key=?", (key,)).fetchone()
    if row is None:
        connection.execute("INSERT INTO result VALUES (?,?)", (key, value))
        return "inserted"
    return "repeated" if row[0] == value else "conflict"


def exercise(mode, first, second, keep, same_key):
    key_a, key_b = 0, 0 if same_key else 1
    with TemporaryDirectory() as tmp:
        fn = Path(tmp) / "results.sqlite"
        with closing(sqlite3.connect(fn, isolation_level=None, timeout=0)) as a, closing(
            sqlite3.connect(fn, isolation_level=None, timeout=0)
        ) as b:
            selected = a.execute(f"PRAGMA journal_mode={mode}").fetchone()[0]
            assert selected == mode.lower()
            a.execute("CREATE TABLE result (key INTEGER PRIMARY KEY, value INTEGER NOT NULL)")
            a.execute("BEGIN IMMEDIATE")
            assert classify_after_lock(a,key_a,first) == "inserted"
            try:
                b.execute("BEGIN IMMEDIATE")
            except sqlite3.OperationalError as e:
                assert e.sqlite_errorcode == sqlite3.SQLITE_BUSY
                assert not b.in_transaction
            else:
                raise AssertionError("unexpected second write lock")
            a.execute("COMMIT" if keep else "ROLLBACK")

            b.execute("BEGIN IMMEDIATE")
            outcome = classify_after_lock(b,key_b,second)
            b.execute("COMMIT")
            expected = {key_a:first} if keep else {}
            if key_b not in expected:
                assert outcome == "inserted"
                expected[key_b] = second
            else:
                assert outcome == ("repeated" if expected[key_b] == second else "conflict")
            assert dict(a.execute("SELECT key,value FROM result").fetchall()) == expected
            assert dict(b.execute("SELECT key,value FROM result").fetchall()) == expected
            return outcome


def verify():
    result={"inserted":0,"repeated":0,"conflict":0}
    scenarios=0
    for mode, first, second, keep, same_key in product(
        ("DELETE","WAL"), range(3), range(3), (False,True), (False,True)
    ):
        actual=exercise(mode,first,second,keep,same_key)
        result[actual]+=1
        scenarios+=1
    return {"scenarios":scenarios,"writer_busy_before_release":scenarios,
            "after_release":result,"sqlite":sqlite3.sqlite_version}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
