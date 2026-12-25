# B16 fixed-model proof measurement

Use Node 24 and the unmodified [snarkjs v0.7.5 browser distribution](https://github.com/iden3/snarkjs/blob/v0.7.5/build/snarkjs.min.js). Set SNARKJS_BUNDLE to the absolute path of this file and run sh check.sh in this directory. The script checks Git blob f49f55c331d237e737f2b2dabba465087dfd4350 before loading the bundle. Source, keys, witnesses, setup artifacts and proofs are excluded from the repository. No network activity is needed during the run.

For each item, eight Boolean private wires encode x and two Boolean private wires encode remainder r. The relation is 3*x + 2 = 4*y + r. Only y is public. Compare public values with the JS model, check the witness, generate a Groth16 proof and verify it through the fixed external library. Reject a witness giving y+1 and reject an altered public output with the original proof. This verifies existence of some input for the given output. It does not authenticate any particular input, origin or model deployment.

One sample per batch of 1, 2 and 4. JSON byte size excludes public outputs and keys. Setup time covers per-circuit key preparation and verifier export, excluding shared accumulator preparation. Generation and verification use separate clocks. Fresh randomness, startup costs and machine load affect measurements. No inference about throughput superiority. The single-process ephemeral setup is for local measured trials only. No production keys or trust guarantees.

Application verification additionally enforces exactly n canonical decimal strings in [0,191] before invoking the external verifier. Four malformed or out-of-range output cases are checked per batch. The range check belongs to the wrapper and must accompany the verifier.
