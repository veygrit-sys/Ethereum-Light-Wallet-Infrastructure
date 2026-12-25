#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
: "${BUDGET_BUILD:?set build directory}"
mkdir -p "$BUDGET_BUILD"
python3 -B pins.py
sed -e 's/review.h/output.h/' -e 's/budget::run(/batch::file(/' native/review.cpp |
 g++ -x c++ -Ipipeline -std=c++17 -O3 -Wall -Wextra -Werror -pthread - -o "$BUDGET_BUILD/review"
sed -e 's@#include "../native/review.h"@#include "scan.h"@' -e 's/budget::run(/batch::memory(/' memory/bridge.cpp |
 g++ -x c++ -Ipipeline -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared - -o "$BUDGET_BUILD/review.node"
# Control with the same ID router and arithmetic, collecting all results first.
sed -e 's/review.h/scan.h/' -e 's/budget::run(/batch::memory(/' native/review.cpp |
 g++ -x c++ -Ipipeline -std=c++17 -O3 -Wall -Wextra -Werror -pthread - -o "$BUDGET_BUILD/serial"
sh accelerated/build.sh "$BUDGET_BUILD/previous"
