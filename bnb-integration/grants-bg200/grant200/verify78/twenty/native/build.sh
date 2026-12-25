#!/bin/sh
set -eu
g++ -std=c++17 -O3 -Wall -Wextra -Werror "$(dirname "$0")/review.cpp" -o "${1:?specify output binary path}"
