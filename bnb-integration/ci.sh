#!/bin/sh
set -eu
cd "$(dirname "$0")"
node --version
node --disable-warning=ExperimentalWarning --test sdk.test.ts
node benchmark.ts
if [ -n "${RECOVERY_SOURCE:-}" ]; then
  node recovery-check.ts "$RECOVERY_SOURCE"
else
  printf '%s\n' 'UPSTREAM RECOVERY NOT RUN: provide pinned RECOVERY_SOURCE'
fi
# Lean must be available through the integration repo's pre-verified gate.
# No installer, network download or new CI charge is initiated here.
if [ -n "${VEYG_RESEARCH_ENV:-}" ]; then
  python3 -B ../research/verification-env/run.py --env-root "$VEYG_RESEARCH_ENV"
  . "$VEYG_RESEARCH_ENV/activate.sh"
  lean -j2 lean/Service.lean
else
  printf '%s\n' 'LEAN NOT RUN: sealed VEYG_RESEARCH_ENV not supplied'
fi
