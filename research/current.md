# Current GitHub research snapshot (2026-12-24 JST)

Latest main commits observed before this integration refresh are pinned in [sources.json](sources.json). The previous snapshot is preserved in Git history.

| Report | Source evidence and bounds |
|---|---|
| 1, 5 | Compression README, Report 5 and actual proof codec. Synthetic codec tests pass; real MPT generalization remains open. |
| 2, 7 | Recovery README, Report 7 and recovery implementation. Synthetic policy tests pass with a mock verifier; integrated proof/consensus and planner equivalence remain open. |
| 4 | Submission ProofMap; paper/model assumptions retain their original scope. |
| 6 (P0) | Supplement 5 ProofMap and README report 284 audited Lean declarations, including helpers and examples, up 59 from revision 4 (225). This is upstream recorded evidence, not a local re-build; the full causal LP, path-to-model interpretations and runtime equivalence still have residual paper arguments. |
| EX1000 | Authoritative common queue: 1,000 tasks, 450 P0. EX01-007 adds one proved finite randomized-model frontier after EX01-006: 3 resolved in total, 447 P0 and 997 overall remaining. Three distinct evidence packages; no double counting. |

## Integration replay

[Latest verification](verification_latest.json) records 20 verified upstream Git blobs, the original 96 exact-model conditions, 14 codec and 6 wallet policy cases, and an exact replay of all 1,356 rational checks for EX03-001/002. The progress count is reconstructed from the pinned canonical topics and progress records. No 3,000/4,000-question body is vendored.

Independent [SAT/SMT checks](ex_solver_checks.json) and [source](../integration/ex_checks.py) extend the restricted one-slot observation model. Let X be binary, 0<p<1, required request bytes 32 when X=1; for X=0 let masses q0,q16,q32 be nonnegative with sum 1. Then conditional TV=1−q32, hence q32≥1−ε. The expected body is 32p+(1−p)(16q16+32q32) ≥ 32[p+(1−p)(1−ε)]. Equality is attained for every admissible p,ε by q32=1−ε,q0=ε,q16=0. For p<1 positive q16 makes the inequality strict. This restricted extension makes an intermediate dummy length unnecessary at the optimum; the SMT query checks strict improvement is impossible and an equality witness exists, plus the impossibility of a positive middle length at optimum. The SAT check uses equal-weight finite seeds of sizes 4 and 8, with independent lower/upper cardinality encodings (28 SAT queries). No new EX task is counted as resolved in this refresh. Lean was unavailable in this environment; no new formal proof was compiled.

This is not a production wallet, full traffic privacy proof, mathematical priority claim or external referee report. Run the exact specialist verification harnesses separately before claiming their current audit has been reproduced. Page and every research run should report local Lean/SAT/SMT statuses separately, retain missing tooling as not executed, and link to the source record.


## Subsequent 2026-12-23 environment replay

The earlier Lean-unavailable snapshot above is historical. [Executed results](verification-env/environment-result.json) record Lean 4.30.0 and pinned Mathlib, all 34 specialist proof modules and 284 audited declarations reproduced byte-for-byte from 36 verified upstream blobs, four new formalizations of the existing restricted one-slot result, 28 CaDiCaL/SymPy SAT checks with finite cross-check and three Z3 SMT checks. A second offline rebuild reproduced the artifact manifest and passed the lightweight gate. The full numerical audit was not rerun; no new EX task is counted as solved. See [scope and instructions](verification-env/README.md).


## 2026-12-24 EX01-007 integration receipt

[EX01-007 receipt](ex1000-ex01-007.md) pins the specialist result at [Ethereum-Query-Privacy commit 1df341e5b680fb63142b645567fad978a63ff931](https://github.com/veygrit-sys/Ethereum-Query-Privacy/commit/1df341e5b680fb63142b645567fad978a63ff931). In the declared uniform two-slot 0/32/64-byte model, both the total observer and ordered-vector observer have exact expected-body frontier `64-32*epsilon` bytes under maximum pairwise conditional-TV budget `epsilon`. This does not make total-only privacy equivalent to ordered-vector privacy, and does not cover timing, ACKs, headers, repeated sessions or implementation refinement. The integration regression passed with no specialist code vendored.
