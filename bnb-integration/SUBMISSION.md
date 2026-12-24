# Application preparation (internal, not submitted)

## BNB Privacy Hackathon — Nym

Project: BNB Chain Privacy & Light Wallet Infrastructure. A read-only wallet prototype using a network transport interface, with causal cover research and a fail-closed recovery model. Target audience: BNB wallet developers. Nym protects network routing; it does not itself hide requested addresses or guarantee end-to-end request-rate privacy.

The official event runs Dec 15, 2026–Jan 15, 2027. Nym track pool USD 10,000, not a guaranteed individual prize. Required public links: code, app site, X introduction, video pitch. Existing research is private; confirm reuse and public disclosure eligibility before sharing. No submission today.

Acceptance checklist:

- [x] BSC/opBNB network configuration and local read-only adapter
- [x] no direct fallback when proxy fails (local SOCKS rejection)
- [ ] free authorized Nym client; verify actual routing using direct vs routed IP evidence and proxy disconnect test without collecting a user's IP publicly
- [ ] three separate live public-data operations on BNB, paired direct/routed latency and failures, byte accounting at app and transport layers where available
- [ ] application website demonstrator with explicit unverified balance status, network and mode, no real transaction or keys
- [ ] repository publication/eligibility review, app URL, X and video links
- [ ] submit via HackQuest after review

## BNB Chain Grants

One application under developer tools/infrastructure; initial indicative USD 100,000 subject to realistic single-developer budget and current wishlist. Existing Ethereum research is evidence, not a deliverable charged twice.

| Milestone | Acceptance | Indicative USD |
| --- | --- | ---: |
| M1 | Four-network read-only SDK, official endpoint tests and chain identity controls | 15,000 |
| M2 | Nym transport, explicit threat model, paired timings/bytes, failure evidence | 20,000 |
| M3 | Independently authenticated BSC/opBNB finality and state proof fixtures; recovery and compression tests | 30,000 |
| M4 | Report 6 policy integration, proof/implementation correspondence, leakage and regression analysis | 20,000 |
| M5 | Open-source release, documentation, developer integration and reproducibility | 15,000 |

Grant-funded scope is BNB-specific; Ethereum ESP covers Ethereum work, and Octant may cover separately scoped public maintenance. Track hours, costs, deliverables, funding and licenses separately. No paid services or real-fund operations in the current work. The proposed amounts are not awards or commitments. Check actual eligibility, timeline and overlapping funding terms before application.

## Evidence gates

G0 local bootstrap: partial pass as in evidence.json. G1 Lean and formal correspondence: pending. G2 live RPC and verified BNB state/finality: pending. G3 actual Nym and full observation analysis: pending. G4 external reproducibility and release: pending. Do not mark ready or claim a measured network saving before these gates.
