#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${LLVM_BIN:?directory containing clang and ld.lld with wasm32 support}"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
g++ -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared -fno-tree-vectorize kernel.cpp -o "$out/scalar.so"
if grep -qw avx2 /proc/cpuinfo;then
 g++ -std=c++17 -O3 -Wall -Wextra -Werror -fPIC -shared -mavx2 -DAVX kernel.cpp -o "$out/avx2.so"
fi
"$LLVM_BIN/clang" --target=wasm32 -std=c++17 -O3 -c -ffreestanding -fno-builtin -fno-exceptions -fno-rtti kernel.cpp -o "$out/k.o"
"$LLVM_BIN/ld.lld" -flavor wasm --no-entry --export=review --export=__heap_base --export-memory "$out/k.o" -o "$out/kernel.wasm"
if command -v rustc >/dev/null 2>&1;then
 rustc --edition 2021 -O --crate-type cdylib kernel.rs -o "$out/rust.so"
fi
python3 -B measure.py "$out"
