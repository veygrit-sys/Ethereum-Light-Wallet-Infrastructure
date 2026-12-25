#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
: "${BUDGET_BUILD:?set build directory}"
mkdir -p "$BUDGET_BUILD"
python3 -B pins.py
sh accelerated/build.sh "$BUDGET_BUILD/review"
sed -e 's@#include "../native/review.h"@#include "fast.h"@' -e 's/budget::run(/faster::run(/' memory/bridge.cpp |
 g++ -x c++ -Iaccelerated -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared - -o "$BUDGET_BUILD/review.node"
