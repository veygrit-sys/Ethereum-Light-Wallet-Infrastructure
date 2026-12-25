# Light wallet lab

[Download the offline lab](index.html) · [Measured results](summary.txt) · [Source pins](pins.json) · [Raw trials](sdk.json)

Use the download button on the HTML file and open the saved file in a current browser. No install or connection is required. A 10,000-row example runs immediately. The local reference is a separate BigInt model. The SDK comparison tab shows previously measured Node processes. Buttons export the current local report or the saved trials separately.

## Try it

1. Select BSC or opBNB. This sets the policy scope on a synthetic batch. It does not contact a chain.
2. Compare fixed and variable amounts, or import a JSON array such as [1, 3, 7]. Supply 2–100,000 integers in 1–97, up to 1 MB. The lab generates the IDs. Use synthetic amounts only. Exports omit the array, so keep it for reruns.
3. Choose a duplicate ID, insufficient funds or a different final scope. Check the count of held requests. Then open Ethereum proofs to vary the assumed retry rate on two held-out blocks. This tab uses archived response lengths and cannot authenticate a state root.

All decisions concern one sequential batch and a stable policy. The observer is the local reviewer. Results expose counts and timings. No confidentiality, cross-session replay protection, authorization, signing or consensus claim is made.

## Verify offline

From the checkout or extracted kit root, run these commands with Python 3.10+ and Node 24.24. No npm packages are needed.

~~~sh
python3 -B reviewer/run.py
python3 -B reviewer/evidence.py
python3 -B reviewer/build.py
~~~

The first checks Git blob identities before importing research code. It compares every balance, decision, reason and accepted row with a separately written reference. A deliberate balance change must fail. The second checks the 88 recorded trials and reports every median, nearest-rank p95, peak process RSS and paired win count. The third regenerates index.html locally. The bundle includes the checked compact and review functions. Large-integer fallback beyond the bounded import contract fails closed in the browser. Use Node for boundary tests.

Optional browser regression with Python Playwright and an installed Chromium executable, setting CHROMIUM if needed. Run python3 -B reviewer/browser_test.py. The [browser log](browser.log) covers 40 combinations of scope, amount, ID and fault, ten import cases and additional checks at two viewport widths. The [fault matrix](matrix.log) covers 14 mutations at five row positions. These are regression cases, not separate product features. The [batch report](correctness.json) counts only the primary differential suite.

## Repeat the actual SDK comparison

Use a local checkout of [bnbagent-sdk at 9ccb752](https://github.com/bnb-chain/bnbagent-sdk/tree/9ccb752beeaabe699810aac748e028dac965d247/typescript/src/x402). The SDK is not redistributed. If needed the first command below downloads source from GitHub. The benchmark itself is offline. Use a fresh output path.

~~~sh
git clone --no-checkout https://github.com/bnb-chain/bnbagent-sdk.git sdk-source
git -C sdk-source checkout 9ccb752beeaabe699810aac748e028dac965d247 -- typescript/src/x402/budget.ts typescript/src/x402/errors.ts
python3 -B reviewer/run.py sdk-source/typescript/src/x402 > fresh.txt
~~~

Run python3 -B reviewer/evidence.py fresh.txt to summarize. Each SDK file is checked against its pinned Git blob. The original worker substitutes an address helper for one fixed synthetic asset and runs each method in a fresh process, rotating order. Three warm-ups use 1,000 rows. Each measured batch uses 100,000 decimal IDs, amounts 1 or 1 + (43i mod 97), a 97-unit ceiling and a limit equal to the exact sum. Verification follows timing. The single SDK reserve path returns acceptance only. The detailed adapter also reports balances and rows but trusts the fixture scope. The candidate checks scope and replay. Core timings exclude fixture construction and output validation. JSON timings include parsing and serialization. RSS includes setup. The main and JSON runs use 12 and 4 pairs, respectively. Same-machine timings vary. There was no tenfold gain.

## Evidence boundaries

[Arithmetic source](../bnb-integration/grants-bg200/grant200/verify78/allfit/round-20261225-1354/Proof.lean) · [Lean 4.30.0 axiom output](lean.log) · [Pinned worker](../bnb-integration/grants-bg200/grant200/verify78/allfit/round-20261225-1354/worker.mjs)

Run lean -DwarningAsError=true bnb-integration/grants-bg200/grant200/verify78/allfit/round-20261225-1354/Proof.lean from the checkout root with Lean 4.30.0. These three arithmetic lemmas do not certify JavaScript equivalence. Independent outside validation, live RPC tests, real mobile-device tests and production integration remain open. No public deployment or third-party submission is included.
