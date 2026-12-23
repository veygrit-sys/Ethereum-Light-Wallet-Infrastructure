# Offline Lean + SAT + SMT research environment

Use this common verification gate for Report 6 first, and for other Ethereum mathematical reports when the model is applicable. Keep specialist proofs and code in their owning repositories. All checks are local, no automatic downloads, paid services, GitHub Actions, or real-network tests.

## Quick start (prepared environment)

The current managed workspace has the sealed environment at `/workspace/scratch/e3293ad7d8ec/research-env`. When this path is available, run from the integration repository root:

```sh
export VEYG_RESEARCH_ENV=/workspace/scratch/e3293ad7d8ec/research-env
python3 -B research/verification-env/run.py --env-root "$VEYG_RESEARCH_ENV"
# For subsequent new Lean files, explicitly source the prepared profile:
. "$VEYG_RESEARCH_ENV/activate.sh"
lean -j2 /absolute/path/to/new.lean
```

The gate checks Lean 4.30.0 (d024af099ca4bf2c86f649261ebf59565dc8c622), the exact Mathlib tree and eight pinned package commits, hashes every required compiled object against the sealed local manifest, and verifies CaDiCaL 2.1.2 and libz3 4.13.3.0. Then it compiles the one-slot real-valued lower bound, audits the theorem dependencies, reruns 28 CaDiCaL CNF checks and independent truth tables, 28 SymPy SAT checks, and three real-valued Z3 SMT checks. It fails closed on missing tools, hash mismatches, solver failures or unexpected axioms.

The environment is local to the current execution workspace, not a promise of a permanent cloud machine. A new scheduled executor must check the path/versions again. It can use an already prepared compatible environment or recreate it using the offline preparation below; if missing, record the exact blocker and continue safe bounded verification.

## Rebuild from offline prerequisites

Provision the exact official Lean release, a clean Mathlib source tree at the locked tree in toolchain-lock.json, the eight exact package source checkouts, and the local Mathlib LTAR artifact cache. Use an unused output directory. No external fetch is performed by this tool.

```sh
python3 -B research/verification-env/prepare.py \
  --root /path/to/unused/env \
  --compiler /path/to/lean-4.30.0 \
  --source /path/to/mathlib-source \
  --packages /path/to/pinned-package-checkouts \
  --archives /path/to/mathlib-ltar-cache
python3 -B research/verification-env/run.py --env-root /path/to/unused/env
```

The module closure ([cache plan](cache-plan.tsv)) was calculated with Mathlib's own Cache.Hashing logic from the verified source tree using [CachePlan.lean](CachePlan.lean). It includes 965 modules for imports of the 34 specialist proof files and cache hash tool. A matching filename is the official content/dependency-derived cache key, not merely a similar release label. Available archives are extracted by matching keys; missing Mathlib modules are built in dependency order from the exact source, and missing package archives fail explicitly. Compiled output is sealed with SHA-256, not silently reused across changes. New modules may require a new cache plan or a complete pinned Mathlib checkout. The deterministic lock does not certify the provenance of the original local toolchain distribution beyond the observed version/commit and subsequent checks.

## Quality and efficient research loop

1. Pin problem ID, input, observer, assumptions, source commits and data hashes. Deduplicate prior EX/MD/LW results.
2. Use SAT to falsify finite combinatorics and produce a checked witness; for UNSAT, retain a proof certificate when feasible or independent finite enumeration. Use SMT for arithmetic constraints with explicit logic and exact constants; record SAT/UNSAT/unknown/timeouts.
3. Derive or minimize the conjecture using exact arithmetic. Only promote general claims after actual Lean build and theorem-level axiom review; allow propext, Classical.choice, Quot.sound only in this gate. Reject sorry, admit, self-created axioms, native_decide, unsafe and warning/compilation failures for audited source.
4. Reuse sealed dependency objects, not stale proof results. Re-run the lightweight gate at each research start; rebuild changed modules and dependent theorems, and rerun full specialist audit when relevant. Do not rerun all 284 declarations each hour unless affected.
5. Save separate Lean/SAT/SMT execution log, assumptions, proof scope, exact source hashes and counterexamples; distinguish mathematical proof, bounded checks, refutation, missing environment, external independent review and novelty. Return results to the appropriate specialist and common ledger, with only one evidence package per underlying result.

## Current evidence

- OneSlot.lean proves TV formula for conditional lengths 0/16/32 with real probability masses, cost lower bound, attainment and strict middle-length penalty. Four machine-checked declarations, standard axioms only; not a proof of full communication privacy or of general multi-slot optimality.
- cadical_check.py independently enumerates every finite assignment for each CNF on 4/8 seeds and checks SAT witnesses. The 28 small UNSAT/SAT outcomes are not certificates for arbitrarily large instances.
- [Frozen evidence](environment-result.json) and [upstream audit lock](upstream-audit-lock.json) prove local environment status at the time of the run, not future scheduled execution availability. The upstream Lean audit ran via the pinned official verify_real.audit() function, not the entire numerical suite. It reproduced 284 lines exactly. For a later full replay, retrieve all 36 pinned files into one directory, then run:

```sh
python3 -B research/verification-env/run.py --env-root "$VEYG_RESEARCH_ENV" --audit-dir /path/to/pinned-submission
```

No external referee audit, real transaction/network test, claim of new mathematical discovery, or runtime equivalence is asserted.

A second, separate output directory was reconstructed successfully from offline prerequisites: 935 exact cache archives, 30 modules rebuilt from pinned source, identical 3,860-object manifest, and [all lightweight checks passed](rebuild-result.json).
