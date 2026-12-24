"""Offline reviewer entry point. Fail on any requested check that cannot run."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
from statistics import mean
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PAPER = ROOT / 'paper'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def run(*args):
    return subprocess.check_output(args, cwd=ROOT, env=dict(os.environ, PYTHON=sys.executable))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--tables-only', action='store_true', help='Python standard library only')
    modes.add_argument('--checkout-root', type=Path, help='also replay pinned specialist Git checkouts')
    modes.add_argument('--snapshot-root', type=Path, help='also replay the three archived input files')
    args = parser.parse_args()
    for line in (PAPER / 'SHA256SUMS').read_text().splitlines():
        sha, path = line.split('  ', 1)
        require(hashlib.sha256((PAPER / path).read_bytes()).hexdigest() == sha, path)
    python = (sys.executable, '-B')
    run(*python, 'paper/data/check.py')
    run(*python, 'tests/test_replay.py')
    receipt = read(ROOT / 'research/replay-20261224.json')
    size = receipt['LW-009']
    with (PAPER / 'data/cache.csv').open(newline='') as fh:
        cases = list(csv.DictReader(fh))
    for item in size['summary']:
        lengths = [int(r['raw_B']) for r in cases if r['design'] == 'circular'
                   and r['target'] == 'AB'[item['block']] and int(r['cached_accounts']) == item['n']]
        require(len(lengths) == 64 and mean(lengths) == item['mean'], 'circular length mismatch')
    for target, item in zip('AB', size['transfer'], strict=True):
        group = [r for r in cases if r['design'] == 'held_out' and r['target'] == target]
        for col, key in [('raw_B', 'raw_mean'), ('padded_B', 'rounded_mean')]:
            vals = [int(r[col]) for r in group]
            wins = sum(2*x < 191843 for x in vals)
            require(mean(vals) == item[key] and wins == {('A','raw_B'):52, ('A','padded_B'):2}.get((target,col),0),
                    'held-out result mismatch')
    print('PASS tables | 640 cache cases | A held-out wins 52 -> 2 of 64 at assumed p=0.5')
    print('PASS logs | 88 restart pairs | 512 retry sets | synthetic 1M savings 94.72% / 19.03%')
    if args.tables_only:
        print('SKIP proof decoding and specialist replay')
        return
    result = json.loads(run('node', 'paper/proofs/verify.mjs', '--full'))
    require(result == read(PAPER / 'proofs/expected-full.json'), 'standalone result mismatch')
    require(result['heliosMatches'] == receipt['LW-007']['distinct_fields'] == 142, 'field count')
    print('PASS standalone | 142 archived Helios fields | 5 negative checks | no live RPC')
    if args.checkout_root or args.snapshot_root:
        flag = '--checkout-root' if args.checkout_root else '--snapshot-root'
        folder = (args.checkout_root or args.snapshot_root).resolve()
        require(json.loads(run(*python, 'integration/replay.py', flag, str(folder),
                               "--check-cases", str(PAPER / "data/cache.csv"))) == receipt,
                'specialist receipt mismatch')
        print('PASS specialist | 71 allowed / 71 held | 8 packets | 640 decodes matched row by row')
    else:
        print('SKIP specialist replay (supply --checkout-root or --snapshot-root)')


if __name__ == '__main__':
    main()
