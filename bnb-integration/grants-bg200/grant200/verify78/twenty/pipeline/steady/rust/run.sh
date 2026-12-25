#!/bin/sh
# Run both pinned paired suites locally. Never install via rustup or cargo.
set -eu
umask 077
export RUSTUP_AUTO_INSTALL=0 CARGO_NET_OFFLINE=true
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
(cd "$here/../../.." && sha256sum -c pipeline/steady/rust/inputs.sha256 >/dev/null)
exec python3 -I -B "$here/local.py" "$@"
