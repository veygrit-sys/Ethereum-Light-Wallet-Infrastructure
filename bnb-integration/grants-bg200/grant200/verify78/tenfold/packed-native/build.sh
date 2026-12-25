#!/bin/sh
set -eu
: "${TENFOLD_BUILD:?set TENFOLD_BUILD to a dedicated build directory}"
mkdir -p "$TENFOLD_BUILD"
g++ -std=c++17 -O3 -fPIC -shared -Wall -Wextra -Werror "$(dirname "$0")/budget.cpp" -o "$TENFOLD_BUILD/packed.node"
