# Nym track review packet — internal offline draft

The organizer lists coverage (30%), routing report (25%), end-to-end BNB operation (25%), and BNB stack use (20%). Sources are the [HackQuest track brief](https://www.hackquest.io/hackathons/BNB-Privacy-Hackathon) and [BNB Chain announcement](https://www.bnbchain.org/en/blog/introducing-the-bnb-chain-privacy-hackathon-with-65-000-in-base-prizes). The submission deadline is 2027-01-16 08:59 JST. The project-code eligibility check and final release approvals are pending.

| Criterion | Evidence available | Evidence still required |
| --- | --- | --- |
| Network-flow coverage | Request-method history and complete injected-transport denominator per fixture | Authorized actual outbound inventory, including DNS, SDK dependencies, failures and justified clearnet exceptions |
| Routing report | Each synthetic stop boundary tested and no subsequent mock call | Real mixnet and baseline source-IP comparison, bypass check in the approved environment and paired latency measurements for three real flows |
| BNB functionality | Height, header and observed balance on four mocked SDK configurations | Record the same operations on an authorized BNB environment and declare precisely what the responses prove |
| BNB stack | Chain configurations, checks and JSON-RPC methods pinned in the repository | Verify network and exact release build in the approved environment |

## Four submission materials

| Material | Internal location | Release status |
| --- | --- | --- |
| Code | `run.mjs` with the pinned SDK and JSON replay | Private, eligibility and release review pending |
| App | `preview.html`, a static review page generated from synthetic results | Local only, hosted URL and end-to-end demonstration pending |
| X introduction | Draft below | No published URL |
| Pitch video | Storyboard below | No recording or published URL |

**X draft, internal.** We are building a read-only BNB wallet and testing how its network path can be audited. The offline replay covers height, header and observed balance, including a fail-closed stop fixture. Live Nym routing evidence is pending.

**Pitch storyboard, internal.** Start with the threat model and the read-only scope. Walk through height, header and observed balance on the clearly labeled offline page. Show a stop injection and display the exact mock request prefix. Reserve a separate segment for authorized live evidence with paired routes and explicitly counted failures. End with SDK boundaries and the remaining route-verification limitations.

## WAIT_PERMISSION

For any live evidence, authorize a specific owned test environment, the exact Nym/RPC/echo endpoints, route and DNS logging scope, and retention rules. Conduct separate release and redaction review for code, site, X and video. Obtain a separate decision for formal submission and confirm participant and pre-existing-code eligibility. No live connectivity, account registration, release or submission is part of this packet.
