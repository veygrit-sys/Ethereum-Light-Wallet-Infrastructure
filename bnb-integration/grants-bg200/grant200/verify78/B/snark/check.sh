#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${SNARKJS_BUNDLE:?Set SNARKJS_BUNDLE to the absolute path of iden3/snarkjs v0.7.5 build/snarkjs.min.js}"
node compare.cjs
