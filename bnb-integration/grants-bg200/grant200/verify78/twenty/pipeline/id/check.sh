#!/bin/sh
set -eu
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
node generate.mjs >"$work/strings"
for mode in default scalar; do
    flag=
    if [ "$mode" = scalar ]; then flag=-U__SSE2__; fi
    g++ -std=c++17 -O3 -Wall -Wextra -Werror $flag test.cpp -o "$work/$mode"
    "$work/$mode" <"$work/strings" >"$work/$mode.json"
    cmp "$work/$mode.json" tests.json
done
cat "$work/default.json"
