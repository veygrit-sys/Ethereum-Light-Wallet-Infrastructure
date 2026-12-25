#!/bin/sh
set -eu
# Reuse the unchanged timed CLI driver. The only differences are the header and entry point.
here=$(dirname "$0")
sed -e 's/#include "review.h"/#include "fast.h"/' -e 's/budget::run(/faster::run(/' "$here/../native/review.cpp" |
 g++ -x c++ -I"$here" -std=c++17 -O3 -Wall -Wextra -Werror - -o "${1:?specify output binary path}"
