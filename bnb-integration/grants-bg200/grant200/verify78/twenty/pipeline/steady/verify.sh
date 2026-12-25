#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
python3 -B audit.py > "$tmp"
cmp "$tmp" audit.csv
python3 -B confirm/panel.py > "$tmp"
cmp "$tmp" confirm/panel.csv
python3 -B key/audit.py
sh key/check.sh
sh check.sh
sh key/proof.sh
sh shape/check.sh
sh formal/check.sh
sh pace/formal/check.sh
sh overlap/check.sh
sh overlap/formal/check.sh
sh rust/check.sh
