#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
"${CLANG:-clang}" --target=wasm32 -nostdlib -O3 -c kernel.c -o "$temp/kernel.o"
"${WASM_LD:-wasm-ld}" --no-entry --export=reserve --export=__heap_base --strip-all "$temp/kernel.o" -o "$temp/kernel.wasm"
base64 -w0 "$temp/kernel.wasm" | cmp - kernel.b64
grep -Fq "$(cat kernel.b64)" sdk.ts
"${TSC:-tsc}" --strict --target es2022 --module es2022 --declaration sdk.ts --outDir "$temp"
cmp sdk.js "$temp/sdk.js"
cmp sdk.d.ts "$temp/sdk.d.ts"
echo 'Wasm, JavaScript and type declarations matched byte for byte.'
