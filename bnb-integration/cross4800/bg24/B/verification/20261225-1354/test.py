import errno
import itertools
import json
import multiprocessing
import os
from pathlib import Path
import tempfile

from recover import recover, replace_snapshot


def child(path, payload, limit, stop):
    def stop_process(stage):
        if stage == stop:
            os._exit(81)
    replace_snapshot(path, payload, limit, stop_process)


def run(root):
    parent = root / 'current'
    payload = bytes(range(256)) * 16
    old = b'known checkpoint'
    targeted = 0
    for limit in (0, len(payload) - 1, len(payload), len(payload) + 1):
        parent.write_bytes(old)
        try:
            replace_snapshot(parent, payload, limit)
        except OSError as failure:
            assert failure.errno == errno.ENOSPC
            assert limit < len(payload)
        assert recover(parent) == (old if limit < len(payload) else payload)
        assert sorted(x.name for x in root.iterdir()) == ['current']
        targeted += 1

    stopped = 0
    context = multiprocessing.get_context('spawn')
    for trial, marker in itertools.product(range(5), ('partly_written', 'before_rename', 'after_rename')):
        parent.write_bytes(old)
        process = context.Process(target=child, args=(parent, payload, len(payload), marker))
        process.start()
        process.join(15)
        assert process.exitcode == 81
        assert recover(parent) == (payload if marker == 'after_rename' else old)
        for orphan in root.glob('.staged-*'):
            orphan.unlink()
        replace_snapshot(parent, payload, len(payload))
        assert recover(parent) == payload
        stopped += 1
    return {'capacity_cases': targeted, 'process_stop_cases': stopped, 'payload_bytes': len(payload)}


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as directory:
        print(json.dumps(run(Path(directory))))
