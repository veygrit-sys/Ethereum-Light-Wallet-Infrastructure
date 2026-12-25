#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${BUDGET_BUILD:?provide an absolute private build directory}"
mkdir -p "$BUDGET_BUILD"
python3 -B pins.py
sh native/build.sh "$BUDGET_BUILD/review"
g++ -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared memory/bridge.cpp -o "$BUDGET_BUILD/review.node"
