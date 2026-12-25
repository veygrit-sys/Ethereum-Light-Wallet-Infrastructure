"""Apply the unchanged allfit regression suite to each experimental implementation."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
variant = sys.argv[1]
assert variant in ('review', 'split')
for name, pin in [('test.mjs', 'eab3f66f2fcff23a750f2714281b52790caf6c89'), ('check-extra.mjs', '9351d4bf80a45f976155b856b74329f6168fc249')]:
    data = (root.parent / name).read_bytes()
    header = f'blob {len(data)}\0'.encode()
    assert hashlib.sha1(header + data).hexdigest() == pin
    script = data.decode().replace(
        "import {compact,detailed} from './compact.mjs'",
        "import {compact} from '../compact.mjs'\n" +
        "import {review as detailed} from './" + variant + ".mjs'",
    ).replace("from '../performance/optimized.mjs'", "from '../../performance/optimized.mjs'")
    with tempfile.NamedTemporaryFile(mode='w', dir=root, suffix='.mjs') as tmp:
        tmp.write(script)
        tmp.flush()
        subprocess.run(['node', tmp.name], cwd=root, check=True)
