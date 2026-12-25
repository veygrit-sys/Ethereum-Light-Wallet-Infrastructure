# BNB Chain Grants · internal application draft
Use the applicant-supplied field order. Bracketed text must be resolved before transfer. Never send private repository links that reviewers cannot open. No submission authorized.

## 01 Company or team
Husky合同会社

## 02 Company overview
Husky合同会社 is a founder-led software company in Japan. We work on privacy-conscious commerce infrastructure and on ways for software to check transaction evidence. Our proposed BNB Payment Evidence SDK addresses a practical problem for developers building automated payment workflows. When an agent retries a request, an RPC provider returns a conflicting receipt or a rule changes, the operator needs to reconstruct what happened without charging a customer twice. Our offline prototype checks budget reservations, compares observations and flags ambiguous records. It has no signing or transfer authority. The target users are developers of agent services, merchant backends and wallet infrastructure on BNB Smart Chain and opBNB.

## 03 Project segment
Developer Tools and Infrastructure

## 04 Technical documentation or white paper
[Insert approved reviewer-accessible HTTPS URL for TECHNICAL.md and its versioned evidence package. Test access without the owner's credentials.]

## 05 Grant amount in USD
200000

## 06 Grant project overview
We request USD 200,000 over 18 months to turn a research prototype into an open-source TypeScript SDK and command-line tool for auditing BNB Chain payment evidence. A merchant should be able to replay a failed or retried agent invoice and identify the policy, request, observation and correction behind each decision.

The first release will cover typed invoices, policy checks, BSC and opBNB evidence adapters, duplicate allocation checks, recovery after interruption and reproducible diagnostics. RPC agreement will remain separate from settlement. Optional adapters will handle fixed-model proof results, limited CAS20 amount projections and provenance of disputed records. These adapters serve the same payment review workflow.

We have checked 78 of 80 specified acceptance items against offline fixtures or documented comparisons. Two items remain open, hardware TEE measurement and independent clean-environment replay. There is no claim of production deployment or a completed external audit. Grant funds would support future engineering and release work.

## 07 Milestones and use of funds
We propose 2,000 engineering hours at an assumed USD 100/hour. The grant would fund new deliverables. Prior research is excluded.

M1, months 1–2, $22k. Deliver an installable SDK candidate and CLI with invoice schemas and ambiguous-payment fixtures.
M2, months 3–4, $26k. Separate BSC and opBNB adapters, trust assumptions and conflicting-provider controls.
M3, months 5–6, $26k. Compare total proof bytes and demonstrate exact restoration with raw fallback.
M4, months 7–8, $26k. Recover a versioned ledger after injected interruptions and document retention limits.
M5, months 9–10, $28k. Supply at least 1,000 distinct release fixtures, a Lean scope map and repeatable performance comparisons.
M6, months 11–12, $22k. Prepare the licensed open-source release, build instructions and results from at least three independent reproduction attempts, including failures.
M7, months 13–14, $20k. Implement versioned agent SDK adapters with retry, cancellation and reason-code tests.
M8, months 15–16, $12k. Integrate fixed-model evidence checks. Missing TEE evidence must remain explicitly unavailable.
M9, months 17–18, $18k. Deliver a limited read-only CAS20 adapter ($10k), dispute history replay and maintenance handoff ($8k).

No hardware purchase, gas, paid pilot or professional audit is included. Final scope and milestones are subject to agreement.

## 08 Ecosystem benefits
A developer investigating a duplicate invoice could replay the same inputs locally, inspect why a request was held and share a minimal fixture with another team. Separate BSC and opBNB policies would help integrators avoid treating a provider response as final settlement. We plan to release the schemas, fixtures, CLI and comparison methodology for reuse. The work aligns with the linked Wishlist themes of AI-native payments and Web3 developer tooling.

We will track distinct integration attempts, time to first replay, incorrect acceptances of conflicting evidence, recovery mismatches, bytes transferred and p95 processing time. We will publish failures and limitations alongside successful cases. Our release target is three independently attempted reproductions. We do not count local benchmark iterations as users or adoption.

## 09 Innovation
We propose to connect three records that are often inspected separately, a budget decision, an observation of a payment and later evidence that corrects or disputes it. Replay will distinguish when an event occurred from when the reviewer learned of it. A late correction must not silently change the historical reason for a decision. The same framework can report whether an AI result was merely described by metadata or actually checked by a verifier.

Our prototype includes an indexed batch policy evaluator, local restart tests and a small fixed-integer proof experiment. The application contribution is the reproducible review workflow and its integration into developer tools. We do not claim a new cryptographic protocol, automatic legal compliance or universal formal verification.

## 10 Competitive landscape
BNB Agent SDK already supports budget tracking. We aim to complement it with cross-service evidence checks, history replay and a documented policy for holding uncertain invoices. In 24 edge comparisons against the pinned reserve implementation, four zero-amount requests were accepted upstream and held locally by design.

In a synthetic single-token test with 100,000 one-unit requests and a 50% rejection rate, median times across 12 runs were 191.06 ms for upstream reserve, 294.17 ms for our previous queue and 47.88 ms for the optimized queue. At 1,000 requests our optimized p95 was higher than upstream. In the all-approved control with varying amounts, upstream took 11.87 ms versus 60.65 ms optimized for 100,000 requests. The benchmark uses a numeric-address shim, repeated amounts and no network calls. It cannot establish whole-SDK or production superiority.

Proof libraries such as snarkjs supply verification primitives. Our limited CAS20 work maps two formulas and does not replace the standard. The proposed SDK would expose evidence, limitations and corrections through one developer-facing interface.

## 11 Team background
Husky合同会社 is a single-founder team in Japan. The founder leads product design, backend implementation and research. Work to date includes light-wallet evidence, RPC observation, privacy-conscious data handling, mathematical modeling and reproducible software tests. The same person is responsible for integrating these components and documenting their limitations. External integrators and independent reviewers have not been counted as team members. The proposed schedule averages approximately 26 engineering hours per week. [Confirm capacity across existing business commitments and add verified public work links.]

## 12 LinkedIn profiles
[Confirmed public profile URL for each participating member. If none exists, confirm an acceptable alternative with the program before filing.]

## 13 Funding history
[Confirm project and company funding, amounts, dates and providers. Identify in-kind credits separately if applicable. Do not report an unconfirmed absence of funding.]

## 14 Token issued
[Confirm Yes or No for the applicant and this project. Research on tokens does not establish issuance.]

## 15 Legal entity
Husky合同会社 [Confirm exact registered spelling and any required English rendering.]

## 16 Telegram handle
[Confirmed applicant Telegram handle]

## 17 Email
[Confirmed applicant contact email]

## 18 Referring department
[Confirm the actual referral. Select no referral or direct application only if accurate and offered.]

## 19 Privacy notice
[Applicant to review https://www.bnbchain.org/en/privacy-policy and decide at submission. No consent given in this draft.]
