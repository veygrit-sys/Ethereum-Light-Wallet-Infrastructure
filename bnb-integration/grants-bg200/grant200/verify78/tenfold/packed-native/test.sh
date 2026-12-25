#!/bin/sh
set -eu
cd "$(dirname "$0")"
# The very same fixtures exercise the native and JS adapters.
node --input-type=module < ../reuse/tests.mjs
