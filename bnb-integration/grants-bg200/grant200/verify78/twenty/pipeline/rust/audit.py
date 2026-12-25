"""Rebuild the inputs and reference output digests. Never extrapolate a Rust time."""
import hashlib, json, statistics, struct, sys
from pathlib import Path
from run import HERE, PINS, PAIRS, WARM, cases, edges, encode, limb

if not __debug__:
    sys.exit('assertions required')
receipt = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'cpp-smoke.json'
doc = json.loads(receipt.read_text())
langs = {'cpp', 'rs'} if doc['rust_measured'] is True else {'cpp'}
assert isinstance(doc['rust_measured'], bool)
assert set(doc['compilers']) == langs and doc['sources'] == PINS
assert doc['runs'] == PAIRS and doc['warmups'] == WARM
assert doc['edge_batches'] == sum(1 for _ in edges()) == 104
for k, digest in PINS.items():
    assert hashlib.sha256((HERE/('review.' + k)).read_bytes()).hexdigest() == digest
seen = set()
for name, rows, cap, limit in cases():
    rec = doc['cases'][name]
    seen.add(name)
    ids, offsets, amounts, flags, balances, statuses = encode(rows, cap, limit)
    ofs = struct.pack('<' + str(len(offsets)) + 'I', *offsets)
    sha = hashlib.sha256(ids + ofs + amounts + flags + limb(cap) + limb(limit)).hexdigest()
    assert sha == rec['input_sha256']
    assert hashlib.sha256(balances + statuses).hexdigest() == rec['output_sha256']
    assert rec['n'] == len(rows) == 100000
    assert rec['counts'] == [statuses.count(i) for i in range(4)]
    assert set(rec['ns']) == langs
    for lang in langs:
        timing = rec['ns'][lang]
        sample = timing['samples']
        assert len(sample) == PAIRS and all(type(t) is int and t > 0 for t in sample)
        assert timing['median'] == statistics.median(sample)
        assert timing['p95'] == sorted(sample)[22]
assert seen == set(doc['cases']) and len(seen) == 4
print('Verified 4 reference outputs, 24 timings per condition per compiler. Rust measured:', doc['rust_measured'])
