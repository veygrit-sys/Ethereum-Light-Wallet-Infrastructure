"""Independent event replay with explicit available units."""
import json
from ledger import ZERO, row_digest


def replay(cap, entries, *, state=None, checkpoint=None):
    clock, remaining = 0, cap
    allocations, seen = {}, {}
    prior = ZERO
    for expected_seq, record in enumerate(entries, 1):
        seq, op_id, body, label, previous, checksum = record
        assert (seq, previous) == (expected_seq, prior)
        assert checksum == row_digest(seq, previous, body, label)
        key_id, target, verb, now, units, until = json.loads(body)
        assert key_id == op_id
        if key_id in seen:
            expected = 'duplicate' if seen[key_id] == body else 'conflict'
        elif now < clock:
            expected = 'stale_clock'
        else:
            clock = now
            if verb == 'reserve':
                if target in allocations:
                    expected = 'existing'
                elif until <= now:
                    expected = 'deadline'
                elif units > remaining:
                    expected = 'hold'
                else:
                    expected = 'reserved'
                    allocations[target] = (units, until, expected)
                    remaining -= units
            elif target not in allocations:
                expected = 'not_found'
            else:
                qty, end, stage = allocations[target]
                if stage != 'reserved':
                    expected = 'terminal'
                else:
                    can_transition = (now >= end) if verb == 'expire' else (now < end)
                    if can_transition:
                        expected = {'settle': 'settled', 'cancel': 'cancelled', 'expire': 'expired'}[verb]
                        allocations[target] = (qty, end, expected)
                        if verb != 'settle':
                            remaining += qty
                    else:
                        expected = 'too_early' if verb == 'expire' else 'deadline'
        seen.setdefault(key_id, body)
        assert expected == label, (record, expected)
        assert 0 <= remaining <= cap
        prior = checksum
    if checkpoint is not None:
        assert (len(entries), prior) == checkpoint
    rebuilt = [(key, str(qty), end, stage) for key, (qty, end, stage) in sorted(allocations.items())]
    if state is not None:
        assert state == ((cap, clock), rebuilt)
    return (cap, clock), rebuilt
