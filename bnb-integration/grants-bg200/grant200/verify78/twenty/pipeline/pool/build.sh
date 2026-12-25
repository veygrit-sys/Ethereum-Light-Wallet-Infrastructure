#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
: "${BUDGET_BUILD:?set build directory}"
sed -e 's/review.h/buffer.h/' -e 's/budget::run(/bounded::file(/' native/review.cpp |
 g++ -DBUDGET_TRANSFER -x c++ -Ipipeline/target -std=c++17 -O3 -Wall -Wextra -Werror -pthread - -o "$BUDGET_BUILD/pool"
