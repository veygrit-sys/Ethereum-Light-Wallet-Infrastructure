#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
node ../../id/generate.mjs > "$tmp/inputs"
for mode in normal scalar;do
 opt=
 if [ "$mode" = scalar ]; then opt=-U__SSE2__; fi
 sed 's/#include "index.h"/#include "key.h"/' ../../id/test.cpp |
  g++ -Wall -Wextra -Werror -std=c++17 -O3 $opt -x c++ -I. -I../../id - -o "$tmp/test"
 "$tmp/test" < "$tmp/inputs" > "$tmp/stats"
 cmp "$tmp/stats" ../../id/tests.json
done
cat "$tmp/stats"
if [ "$#" = 1 ];then
 g++ -Wall -Wextra -Werror -std=c++17 -O3 study.cpp -o "$tmp/study"
 (set -C; "$tmp/study" > "$1")
fi
