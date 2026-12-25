# BNB Chain Grants — internal proposal draft

## Public good

We propose a reproducible read-only BSC and opBNB SDK that separates observed RPC data, rooted state evidence, and locally verified state. The intended users are wallet integrators and application developers building on constrained clients. The proposal is a research and software public-good plan. Adoption, ecosystem impact and open-source release have yet to be validated.

## Deliverable plan and acceptance

| Milestone | Planned window after start | Indicative engineering effort | Acceptance artifact |
| --- | --- | ---: | --- |
| 1. Read-only SDK and fixtures | Weeks 1–2 | 36 h | A third party reproduces three operations plus wrong-chain, malformed, stale and missing responses with a pinned reference. Release a chain/version compatibility table upon approval. |
| 2. Proof and recovery interfaces | Weeks 3–5 | 52 h | Independently reference-check valid, invalid and insufficient proof cases, plus offline recovery, stale data and missing evidence. Specify root authentication and hold when prerequisites fail. Compare serialized bytes, CPU, peak memory and failures on the same inputs. |
| 3. Packaging and maintenance | Weeks 6–7 | 36 h | Reproduce from a clean environment. Document dependencies, licenses, limits, maintenance and versioning. Publish only after separate authorization. |

**Budget worksheet.** These 124 hours are planning assumptions, scoped only to the Grants SDK, proof/recovery adapters and reproducibility work. Estimated labor is `124 × approved hourly rate`. Direct cost lines currently lack quotes, so the requested amount remains unset. Assign an exclusive funding owner to each labor or invoice line before submission. Exclude hackathon routing demonstrations, PQ migration experiments and accelerator business development from this estimate. An internally reused artifact creates no second reimbursement claim. Cash grants, prizes, equity and in-kind support remain in separate ledgers.

**Current proof points.** The private fixture runner verifies three SDK operations across four configurations and negative paths, with same-input validation and local timings. It does not yet supply proof/recovery adapters, independent ecosystem performance evidence, an OSS license clearance or adoption evidence.

**Before submission.** Confirm current applicant eligibility, full form fields, release permissions, and a signed-off time/expense budget. After the adapter versions are pinned, include the baseline and exact fixtures as reviewer attachments. The [BNB Chain Grants site](https://www.bnbchain.org/en/grants) lists the official application path.
