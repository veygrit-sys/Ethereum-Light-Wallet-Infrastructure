# Binance-directed funding research – initial intake, 2026-12-25

Objective: maximize credible grant/prize competitiveness by building public-benefit tools, rather than maximizing problem counts. Binance and BNB Chain are separate funding routes. No grant is assumed secured. No external submission, real transfers, live-network tests, public disclosure, new recurring job, or paid activity.

## Opportunities (official sources)
- Binance Post-Quantum Support Program: initial commitment at least USD 10m across projects, announced 2026-12-05; individual award and application timing not established. https://www.binance.com/en/support/announcement/detail/b22b2ee7892c40daa7033f7c9298955a
- BNB Chain Privacy Hackathon, Nym track USD 10,000 total pool; submissions close 2027-01-15 23:59 UTC. Route evidence required, existing synthetic SDK tests do NOT establish real Nym use. https://www.bnbchain.org/en/blog/introducing-the-bnb-chain-privacy-hackathon-with-65-000-in-base-prizes
- BNB Chain Builder Grant https://www.bnbchain.org/en/grants
- BSC Phase 0, Hooke testnet activated Dec 21; mainnet date pending at source review. Existing EOAs not automatically PQ-secure. Official baseline already has a demo; do not claim novelty of implementing PQ alone. https://docs.bnbchain.org/post-quantum/phase-0/overview/
- Signature sizes and proposed verification-only gas numbers: https://www.bnbchain.org/en/blog/introducing-hooke-hardfork-testnet-changes-post-quantum-security ; FIPS 204 https://nvlpubs.nist.gov/nistpubs/fips/NIST.FIPS.204.pdf ; FIPS 203 is key encapsulation not a signature scheme: https://nvlpubs.nist.gov/nistpubs/fips/NIST.FIPS.203.pdf .

## Deliverables, in priority order
NYM existing priority unchanged: PW-A02-01 etc. Evidence must show all intended routing via Nym and no silent bypass; existing branch privacy1500/README.md lists gaps. Under current offline-only policy build local reproducible harness, document blocked real route tests and await explicit authorization. Never represent simulated proof as live evidence. Prepare demo, architecture diagram, independent test results, and application eligibility review first; no submission.
PQ research track: wallet migration correctness and lightweight verifier costs as a reusable OSS toolkit, not a proprietary Binance clone. Candidate IDs below are intake only; compare with XCH and EX/PW/VC plus existing scan.py and primary literature prior to promotion.
| ID | concrete question / deliverable | evidence gate |
|---|---|---|
| BPQ-01 | Map BSC Hooke scheme/parameter/version and trusted verifier interface to Ethereum and Bitcoin conceptual models | official sources, no assuming availability outside BSC testnet |
| BPQ-02 | Exact payload model when public key is reused, renegotiated, or cached; distinguish on-chain data from network bytes | same inputs, root/key binding and limits |
| BPQ-03 | Minimize cache memory subject to transaction frequency and bounded staleness | finite exact optimization and counterexample |
| BPQ-04 | Establish atomic migration through authorized old/new states without stale-key acceptance | abstract state-machine invariant; Lean if available |
| BPQ-05 | Prove fail-closed recovery and rollback policy preserves intended authentication requirements | positive/negative local fixtures; no production exploits |
| BPQ-06 | Characterize downtime vs migration batches and proof storage | interval/queue bound, compare exact baseline |
| BPQ-07 | Compare ML-DSA-65 vs SLH-DSA-SHA2-128s vs authorized hybrid policy | equal security-policy caveat; payload, verification-only gas, runtime |
| BPQ-08 | Verify chain ID/account/epoch/recovery-policy bindings with synthetic fixtures | no unauthorized acceptance, test harness and formal spec |
| BPQ-09 | Distinguish KEM transport confidentiality from digital-signature authorization | ML-KEM vs ML-DSA semantics, no false claims of PQ chain |
| BPQ-10 | Establish reproducible offline BSC smart-account compatibility suite | reference demo comparison; exact source commit |
| BPQ-11 | Prove abstract privacy and padded communication bounds when PQ message sizes vary | link existing EX models, known equivalence first |
| BPQ-12 | Deliver migration risk/cost matrix plus CTO-facing engineering guide and OSS grant proposal | independent reproducibility, milestone budget, no double funding |

## First bounded arithmetic exercise (BPQ-02, not independent new mathematical result)
Official scheme parameters: ML-DSA-65 public key 1952 B, signature 3309 B; SLH-DSA-SHA2-128s 32 B and 7856 B. Under a deliberately simplified transport model, n positive integer operations with the SAME previously authenticated key (no rotation), baseline n(k+s), once-only key k+n*s (assuming subsequent authenticated references have zero counted bytes). Difference (n-1)k exactly. Finite calculation executed for n=1,2,5,10,100,1000 for both schemes; all 12 identity checks passed. No actual cryptographic signing, storage, network, calldata, or EVM gas simulation performed. Reference identifiers, cache lookups, initialization, trust, recovery, headers and other costs excluded. The gas column is ONLY n times the documented verification call gas, unchanged by this payload model, not total transaction gas or measured cost.
| scheme | n | repeated B | once B | saved B | reduction % | nominal verifier-only gas |
|---|---:|---:|---:|---:|---:|---:|
| ML-DSA-65 | 1 | 5261 | 5261 | 0 | 0.00 | 9000 |
| SLH-DSA-SHA2-128s | 1 | 7888 | 7888 | 0 | 0.00 | 30000 |
| ML-DSA-65 | 2 | 10522 | 8570 | 1952 | 18.55 | 18000 |
| SLH-DSA-SHA2-128s | 2 | 15776 | 15744 | 32 | 0.20 | 60000 |
| ML-DSA-65 | 5 | 26305 | 18497 | 7808 | 29.68 | 45000 |
| SLH-DSA-SHA2-128s | 5 | 39440 | 39312 | 128 | 0.32 | 150000 |
| ML-DSA-65 | 10 | 52610 | 35042 | 17568 | 33.39 | 90000 |
| SLH-DSA-SHA2-128s | 10 | 78880 | 78592 | 288 | 0.37 | 300000 |
| ML-DSA-65 | 100 | 526100 | 332852 | 193248 | 36.73 | 900000 |
| SLH-DSA-SHA2-128s | 100 | 788800 | 785632 | 3168 | 0.40 | 3000000 |
| ML-DSA-65 | 1000 | 5261000 | 3310952 | 1950048 | 37.07 | 9000000 |
| SLH-DSA-SHA2-128s | 1000 | 7888000 | 7856032 | 31968 | 0.41 | 30000000 |

Generalize with reference length r: savings (n-1)(k-r), conditional on the first send containing full k and later references containing r and on authenticated key sharing. Do not omit keys from the actual verifier unless supplied via separately verified compatible mechanism. No novelty claimed; original studies are to be checked before adoption. Searches for post-quantum, ML-KEM, ML-DSA, 耐量子 in four repositories returned no indexed hits; this is not a full corpus scan or evidence of novelty. This plan does not change EX1000/Privacy1500/VeyChain statuses or canonical totals.
