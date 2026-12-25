#!/bin/sh
# Run from a checkout. Builds and tests stay in a fresh temporary directory.
set -eu
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export BUDGET_BUILD="$tmp"
d=pipeline/steady
python3 -B pins.py
python3 -B "$d/build.py" "$tmp"
python3 -B "$d/pace/build.py" "$tmp"
python3 -B "$d/overlap/build.py" "$tmp"
# Keep the existing in-memory addon unchanged. The file path uses the new CLI.
sed -e 's@#include "../native/review.h"@#include "scan.h"@' -e 's/budget::run(/batch::memory(/' memory/bridge.cpp |
 g++ -x c++ -Ipipeline -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared - -o "$tmp/review.node"
for t in routing transfer; do
 g++ -std=c++17 -O3 -Wall -Wextra -Werror "$d/$t.cpp" -o "$tmp/$t"
 "$tmp/$t"
done
for method in steady pace ahead ahead_exact; do
ln -sf "$method" "$tmp/review"
node accelerated/test.mjs "$tmp/$method"
node pipeline/test.mjs
done
python3 -B "$d/pace/collisions.py" "$tmp"
python3 -B "$d/coverage.py" "$tmp"
sed -e 's@#include "output.h"@#include "buffer.h"@' -e 's/batch::file(/bounded::file(/g' pipeline/sink.cpp |
 g++ -DBUDGET_TRANSFER -std=c++17 -O3 -Wall -Wextra -Werror -pthread -I"$tmp" -I"$d" -Ipipeline -x c++ - -o "$tmp/out"
timeout 30 "$tmp/out" "$tmp/request"
