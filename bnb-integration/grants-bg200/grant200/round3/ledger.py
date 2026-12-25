"""Offline reservation lifecycle for a single trusted policy and logical clock."""
import hashlib
import json
import sqlite3
from contextlib import closing

ZERO = '0' * 64
MAX_UNIT = 2**256 - 1


def json_text(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def row_digest(sequence, previous, body, result):
    message = json_text([sequence, previous, body, result])
    return hashlib.sha256(message.encode()).hexdigest()


def connect(path):
    db = sqlite3.connect(path, isolation_level=None, timeout=20)
    db.execute('PRAGMA synchronous=FULL')
    return db


def init(path, cap):
    if type(cap) is not int or not 0 <= cap <= MAX_UNIT:
        raise ValueError('invalid fixed policy')
    with closing(connect(path)) as db:
        db.execute('PRAGMA journal_mode=WAL')
        db.executescript("""
        CREATE TABLE IF NOT EXISTS policy(cap TEXT NOT NULL, clock INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS reservations(
          id TEXT PRIMARY KEY, amount TEXT NOT NULL, expiry INTEGER NOT NULL,
          state TEXT NOT NULL CHECK(state IN ('reserved','settled','cancelled','expired')));
        CREATE TABLE IF NOT EXISTS audit(
          seq INTEGER PRIMARY KEY, op TEXT NOT NULL, body TEXT NOT NULL, result TEXT NOT NULL,
          previous TEXT NOT NULL, digest TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS audit_op ON audit(op,seq);
        """)
        db.execute('BEGIN IMMEDIATE')
        policy = db.execute('SELECT cap FROM policy').fetchone()
        if policy is None:
            db.execute('INSERT INTO policy VALUES(?,0)', (str(cap),))
        elif policy[0] != str(cap):
            raise ValueError('existing database has another cap')
        db.execute('COMMIT')


def validate(op, key, action, now, amount, expiry):
    valid_keys = all(isinstance(s, str) and s and len(s) <= 128 and s.isascii()
                     for s in (op, key))
    valid_clock = type(now) is int and 0 <= now < 2**63
    if not valid_keys or not valid_clock:
        raise ValueError('invalid identity or clock')
    if action == 'reserve':
        if type(amount) is not int or not 0 < amount <= MAX_UNIT:
            raise ValueError('invalid amount')
        if type(expiry) is not int or not 0 <= expiry < 2**63:
            raise ValueError('invalid expiry')
    elif action not in ('settle', 'cancel', 'expire') or amount is not None or expiry is not None:
        raise ValueError('invalid transition envelope')


def transition(db, key, action, now, amount, expiry, cap):
    row = db.execute('SELECT expiry,state FROM reservations WHERE id=?', (key,)).fetchone()
    if action == 'reserve':
        if row:
            return 'existing'
        if now >= expiry:
            return 'deadline'
        used = sum(int(value) for (value,) in db.execute(
            "SELECT amount FROM reservations WHERE state IN ('reserved','settled')"))
        if used + amount > cap:
            return 'hold'
        db.execute("INSERT INTO reservations VALUES(?,?,?,'reserved')", (key, str(amount), expiry))
        return 'reserved'
    if not row:
        return 'not_found'
    deadline, state = row
    if state != 'reserved':
        return 'terminal'
    if action == 'expire':
        if now < deadline:
            return 'too_early'
        target = 'expired'
    else:
        if now >= deadline:
            return 'deadline'
        target = {'settle': 'settled', 'cancel': 'cancelled'}[action]
    db.execute('UPDATE reservations SET state=? WHERE id=?', (target, key))
    return target


def execute(path, op, key, action, now, amount=None, expiry=None, *, before_commit=None):
    validate(op, key, action, now, amount, expiry)
    body = json_text([op, key, action, now, amount, expiry])
    with closing(connect(path)) as db:
        db.execute('BEGIN IMMEDIATE')
        try:
            cap, clock = db.execute('SELECT cap,clock FROM policy').fetchone()
            old = db.execute('SELECT body FROM audit WHERE op=? ORDER BY seq LIMIT 1', (op,)).fetchone()
            if old:
                result = 'duplicate' if old[0] == body else 'conflict'
            elif now < clock:
                result = 'stale_clock'
            else:
                result = transition(db, key, action, now, amount, expiry, int(cap))
                db.execute('UPDATE policy SET clock=?', (now,))
            latest = db.execute('SELECT seq,digest FROM audit ORDER BY seq DESC LIMIT 1').fetchone()
            prior_seq, previous = latest or (0, ZERO)
            seq = prior_seq + 1
            checksum = row_digest(seq, previous, body, result)
            db.execute('INSERT INTO audit VALUES(?,?,?,?,?,?)',
                       (seq, op, body, result, previous, checksum))
            if before_commit is not None:
                before_commit()
            db.execute('COMMIT')
            return result
        except BaseException:
            if db.in_transaction:
                db.execute('ROLLBACK')
            raise


def snapshot(path):
    with closing(connect(path)) as db:
        db.execute('BEGIN')
        cap, clock = db.execute('SELECT cap,clock FROM policy').fetchone()
        reservations = db.execute('SELECT id, amount, expiry, state FROM reservations ORDER BY id').fetchall()
        journal = db.execute('SELECT seq,op,body,result,previous,digest FROM audit ORDER BY seq').fetchall()
    return (int(cap), clock), reservations, journal
