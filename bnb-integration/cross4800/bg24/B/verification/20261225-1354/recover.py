"""BG24-B03, local atomic snapshot replacement on a single filesystem."""
import errno
import os
from pathlib import Path
import tempfile


def replace_snapshot(path, payload, staging_limit, probe=lambda _: None):
    """Preserve the live snapshot if staging cannot finish or the rename fails."""
    path = Path(path)
    if type(staging_limit) is not int or staging_limit < 0:
        raise ValueError("invalid staging limit")
    fd, temporary = tempfile.mkstemp(prefix='.staged-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            prefix = min(len(payload), staging_limit)
            stream.write(memoryview(payload)[:prefix])
            probe('partly_written')
            if prefix != len(payload):
                raise OSError(errno.ENOSPC, 'synthetic staging limit')
            stream.flush()
            os.fsync(stream.fileno())
        probe('before_rename')
        os.replace(temporary, path)
        probe('after_rename')
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        Path(temporary).unlink(missing_ok=True)


def recover(path):
    return Path(path).read_bytes()
