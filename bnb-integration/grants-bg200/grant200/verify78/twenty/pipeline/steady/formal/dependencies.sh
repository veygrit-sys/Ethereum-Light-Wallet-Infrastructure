#!/bin/sh
set -eu
: "${LEAN:?absolute path to a Lean 4.30 executable required}"
: "${LEAN_PATH:?an empty temporary directory required}"
sha256sum -c - <<'PINS'
4eaa5a2e7983b052b2748f2aa99558d00ed48bd8a9a3aa4d5bcd4ed425f968c1  ../../../formal/Review.lean
486dc72b50376c58336176c4a5fdb38745a82aa6d7ddce33506582de501cb4d3  ../../formal/Index.lean
c8d286e61c522cb256035765b790be39a13af8c7ebb25ee585915ec5c37e7a61  ../../../accelerated/formal/Bitmap.lean
1f98765e38a1d0e4d12a640f63629cf261c4833bbdc58f9f1ad63ea29d95e1fb  ../../formal/Hybrid.lean
PINS
compile_module() (
  cd "$1"
  "$LEAN" -j1 -o "$LEAN_PATH/$2.olean" "$2.lean" >"$LEAN_PATH/$2.trace"
  cmp "$LEAN_PATH/$2.trace" "$3"
)
compile_module ../../../formal Review axioms.txt
compile_module ../../../accelerated/formal Bitmap axioms.txt
compile_module ../../formal Index axioms.txt
compile_module ../../formal Hybrid hybrid-axioms.txt
