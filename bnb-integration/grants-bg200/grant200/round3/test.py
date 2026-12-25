import concurrent.futures
import gzip
import itertools
import json
import multiprocessing
import os
from pathlib import Path
import resource
import sqlite3
import statistics
import tempfile
import time

from ledger import execute, init, snapshot, json_text
from oracle import replay


def request(args):
    return execute(*args)


def crash(path):
    def fail():
        os._exit(72)
    execute(path, 'interrupted', 'r', 'cancel', 2, before_commit=fail)


def audit(path):
    policy, rows, journal = snapshot(path)
    checkpoint = (len(journal), journal[-1][-1])
    assert replay(policy[0], journal, state=(policy, rows), checkpoint=checkpoint) == (policy, rows)
    for mutation in ('remove_tail', 'reverse', 'update_decision'):
        changed = journal.copy()
        if mutation == 'remove_tail':
            changed.pop()
        elif mutation == 'reverse':
            changed.reverse()
        else:
            row = changed[0]
            changed[0] = (*row[:3], 'altered', *row[4:])
        try:
            replay(policy[0], changed, checkpoint=checkpoint)
        except AssertionError:
            continue
        raise AssertionError(mutation)
    return journal


def run(root):
    scope = multiprocessing.get_context('spawn')
    path = root / 'manual.sqlite'
    init(path, 100)
    manual = [
        (('reserve', 'r', 'reserve', 1, 60, 5), 'reserved'),
        (('reserve', 'r', 'reserve', 1, 60, 5), 'duplicate'),
        (('reserve', 'r', 'reserve', 1, 61, 5), 'conflict'),
        (('early', 'r', 'expire', 4), 'too_early'),
        (('late', 'r', 'settle', 5), 'deadline'),
        (('late-cancel', 'r', 'cancel', 5), 'deadline'),
        (('before-expiry', 's', 'reserve', 5, 41, 9), 'hold'),
        (('release', 'r', 'expire', 5), 'expired'),
        (('release', 'r', 'expire', 5), 'duplicate'),
        (('other-release', 'r', 'expire', 5), 'terminal'),
        (('reserve-s', 's', 'reserve', 5, 100, 9), 'reserved'),
        (('settle-s', 's', 'settle', 6), 'settled'),
        (('cancel-s', 's', 'cancel', 6), 'terminal'),
        (('after-settlement', 't', 'reserve', 6, 1, 9), 'hold'),
        (('old-clock', 't', 'reserve', 5, 1, 9), 'stale_clock'),
    ]
    for command, outcome in manual:
        assert execute(path, *command) == outcome
    audit(path)

    path = root / 'fault.sqlite'
    init(path, 100)
    assert execute(path, 'first', 'r', 'reserve', 1, 100, 5) == 'reserved'
    baseline = snapshot(path)
    worker = scope.Process(target=crash, args=(path,))
    worker.start()
    worker.join(20)
    assert worker.exitcode == 72
    assert snapshot(path) == baseline
    assert execute(path, 'interrupted', 'r', 'cancel', 2) == 'cancelled'
    assert execute(path, 'after', 't', 'reserve', 2, 100, 5) == 'reserved'
    audit(path)

    limit_cases = root / 'large.sqlite'
    cap = 2**256 - 1
    init(limit_cases, cap)
    assert execute(limit_cases, 'one', 'r', 'reserve', 0, cap, 1) == 'reserved'
    assert execute(limit_cases, 'two', 's', 'reserve', 0, 1, 1) == 'hold'
    assert execute(limit_cases, 'three', 'r', 'cancel', 0) == 'cancelled'
    assert execute(limit_cases, 'four', 't', 'reserve', 0, cap, 1) == 'reserved'
    audit(limit_cases)

    counts = {'competing_reserve': 0, 'same_id_conflicts': 0, 'settle_cancel_races': 0}
    with concurrent.futures.ProcessPoolExecutor(max_workers=4, mp_context=scope) as pool:
        for trial in range(12):
            path = root / f'race{trial}.sqlite'
            init(path, 100)
            rows = list(pool.map(request, [(path, str(i), str(i), 'reserve', 1, 60, 3) for i in range(20)]))
            assert rows.count('reserved') == 1 and rows.count('hold') == 19
            counts['competing_reserve'] += len(rows)
            winner = str(rows.index('reserved'))
            repeats = [(path, winner, winner, 'reserve', 1, 60, 3),
                       (path, winner, winner, 'reserve', 1, 61, 3)]
            assert list(pool.map(request, repeats)) == ['duplicate', 'conflict']
            counts['same_id_conflicts'] += 1
            contenders = [(path, 'settle', winner, 'settle', 2), (path, 'cancel', winner, 'cancel', 2)]
            decisions = list(pool.map(request, contenders[trial % 2:] + contenders[:trial % 2]))
            assert sorted(decisions) in [['cancelled', 'terminal'], ['settled', 'terminal']]
            assert execute(path, 'later', 'next', 'reserve', 2, 41, 3) == (
                'hold' if 'settled' in decisions else 'reserved')
            counts['settle_cancel_races'] += 1
            audit(path)

    actions = ['reserve', 'settle', 'cancel', 'expire']
    for number, trace in enumerate(itertools.product(actions, repeat=4)):
        path = root / f'trace{number}.sqlite'
        init(path, 10)
        for tick, action in enumerate(trace):
            extra = (7, 2) if action == 'reserve' else ()
            execute(path, str(tick), 'r', action, tick, *extra)
        audit(path)
    return {'manual_commands': len(manual), 'trace_cases': 256, 'trace_commands': 1024,
            'crash_retries': 1, 'max_uint256_commands': 4, **counts}


def measure(root):
    milliseconds = []
    for repetition in range(5):
        path = root / f'bench{repetition}.sqlite'
        init(path, 500)
        start = time.perf_counter_ns()
        for i in range(500):
            execute(path, f'issue{i}', str(i), 'reserve', i, 1, i + 2)
            execute(path, f'close{i}', str(i), 'cancel' if i % 2 else 'settle', i + 1)
        milliseconds.append((time.perf_counter_ns() - start) / 1_000_000)
        state, reservations, history = snapshot(path)
        replay(state[0], history, state=(state, reservations))
        assert len(reservations) == 500 and len(history) == 1000
    blob = (''.join(json_text(x) + '\n' for x in history)).encode()
    return {'commands_per_run': 1000, 'elapsed_ms': milliseconds, 'median_ms': statistics.median(milliseconds),
            'process_peak_rss_KiB': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'journal_jsonl_raw_bytes': len(blob), 'journal_jsonl_gzip_bytes': len(gzip.compress(blob, mtime=0)),
            'sqlite_main_bytes_after_close': path.stat().st_size, 'sqlite': sqlite3.sqlite_version}


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        print(json.dumps({'correctness': run(root), 'measurement': measure(root)}, indent=2))
