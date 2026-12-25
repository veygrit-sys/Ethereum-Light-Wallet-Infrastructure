# Fixed model and evidence boundary

The production-facing candidate for this offline review is evidence.mjs. It calls the existing metadata checker and adds root, verifier and source checks. Treat its configuration, source identifiers, clock and nonce ledger as trusted inputs. recordOnce consumes a nonce only on metadata match. Consensus counts distinct declared sources and requires matching results. No call here authorizes an action or authenticates a TEE quote.

test.py supplies JSON to Node and compares to independent expectations. B11 includes 2 and 3 mapping to the same value 2. B04 measures only the public diagnostic serialization. B06 throws a local timeout or passes an invalid type. B07 covers metadata freshness. B13 lists expired IDs only. B19 checks all 256 inputs by quotient residues. Observe the distinction between reporting evidence and verifying a proof.

B15 uses the existing local experimental table model with libsodium 1.0.18. Each phase and input runs in a fresh process. Times exclude startup, imports, table and commitment creation. Plain arithmetic averages 10,000 iterations. Each proof measurement uses one input once. Linux peak RSS includes interpreter and setup. The proof binds a hidden pair to the table. No inference on unrelated models is justified. B16 separately uses the external snarkjs implementation described in snark/README.md. Its public outputs and setup differ, so timings are not compared as if protocols were equivalent.

Bound.lean contains four arithmetic results. formal.py checks the negation of three arithmetic relations with Z3 and one propositional gate with CaDiCaL. None of these checks proves runtime equivalence, privacy or cryptographic security.
