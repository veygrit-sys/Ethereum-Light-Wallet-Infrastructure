"""Exercise conflict reporting for synthetic idempotent writes."""
from itertools import product
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from contextlib import closing


def submit(connection, key, value):
    connection.execute("BEGIN IMMEDIATE")
    try:
        row = connection.execute("SELECT value FROM result WHERE key=?", (key,)).fetchone()
        if row is None:
            connection.execute("INSERT INTO result VALUES (?,?)", (key, value))
            outcome = "inserted"
        else:
            outcome = "repeated" if row[0] == value else "conflict"
        connection.execute("COMMIT")
        return outcome
    except Exception:
        connection.execute("ROLLBACK")
        raise


def init(connection):
    connection.execute("CREATE TABLE result (key INTEGER PRIMARY KEY, value INTEGER NOT NULL)")


def verify():
    checked = 0
    result = {"inserted": 0, "repeated": 0, "conflict": 0}
    with closing(sqlite3.connect(":memory:", isolation_level=None)) as db:
        init(db)
        for sequence in product(range(3), repeat=5):
            first, *rest = sequence
            assert submit(db, checked, first) == "inserted"
            result["inserted"] += 1
            for v in rest:
                outcome = submit(db, checked, v)
                assert outcome == ("repeated" if v == first else "conflict")
                result[outcome] += 1
            assert db.execute("SELECT value FROM result WHERE key=?", (checked,)).fetchone() == (first,)
            checked += 1
        db.execute("INSERT OR IGNORE INTO result VALUES (0, 99)")
        assert db.execute("SELECT value FROM result WHERE key=0").fetchone() == (0,)
        # Ignoring the second insert gives unchanged data without classifying the conflicting payload.
    with TemporaryDirectory() as directory:
        path = Path(directory) / "results.sqlite"
        with closing(sqlite3.connect(path, isolation_level=None)) as db:
            init(db)
            assert submit(db, 1, 0) == "inserted"
        with closing(sqlite3.connect(path, isolation_level=None)) as db:
            assert submit(db, 1, 1) == "conflict"
            assert submit(db, 1, 0) == "repeated"
            assert submit(db, 2, 1) == "inserted"
            assert db.execute("SELECT * FROM result ORDER BY key").fetchall() == [(1, 0), (2, 1)]
    return {"sequences": checked, "results": result, "reopened_file_fixture": 1, "sqlite": sqlite3.sqlite_version}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
