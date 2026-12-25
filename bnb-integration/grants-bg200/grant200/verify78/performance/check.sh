#!/bin/sh
set -eu
export BNB_BUDGET_SOURCE="${BNB_BUDGET_SOURCE:-../../upstream-budget}"
node differential.mjs
node paired.mjs
node paired.mjs varied
