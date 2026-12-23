# Integration contracts

## Trust and correctness

1. The integrator supplies an independently trusted finalized snapshot and durable committed snapshot. Bind chain ID, block number/hash, state root, proof scheme, revision, address and slot. A response cannot choose the verifier.
2. Compress/restore exact proof bytes; validate resource limits, domain and cache provenance. Reconstruction is not proof verification. Run the scheme-specific proof verifier against the trusted root before display. Distinguish verified zero, verified absence and unknown/withheld.
3. Invalidate stale tickets and cached display on anchor change or ambiguity; fail closed. The synthetic tests use a mock oracle. The [archived replay](replay-20261224.md#lw-007) decodes real MPT paths while the harness supplies the historical finality status.
4. For privacy, define the observer first. Event/flag equality alone does not imply equality of full observations (length, cadence, endpoint, retries, transport metadata). Match real/dummy observations if claiming stronger privacy and account for costs.
5. Separate cost/recovery measurements from correctness claims. Use Report 4 bounds only under applicable distribution assumptions; use Report 7 on a declared cost and success model. Shared proof bounds in Report 5 concern its specified tree; mapping to variable-length Ethereum MPT remains an open bridge.

## Integration gates

- G0: locked sources, reproducible local model and actual bounded source checks.
- G1: formalize interface contracts and independently cross-check exact arithmetic/SAT/SMT where applicable.
- G2: verify real authorized EIP-1186 fixtures against a trusted root with independent verifier; measure exact restored bytes, failure cases and cache provenance.
- G3: test combined trace-level privacy including sizes and timing; quantify leakage and cover bandwidth; evaluate recovery risk and cost with valid assumptions.
- G4: independently reproduce results, complete literature comparison and Lean/implementation correspondence; only then evaluate grant/publication readiness.

The bootstrap record covers part of G0. The [archived replay](replay-20261224.md) adds bounded evidence for G2 and a length-only comparison relevant to G3. G2 stays open pending independent finality and verifier checks. G3 still needs observed traffic, timing, retries and framing. The replay changes no formal equivalence or external review status.
