#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 -B transaction.py > "$tmp/txn"
python3 -B rpc.py > "$tmp/rpc"
node check.mjs "$tmp/txn" "$tmp/rpc"
