# Phase 8A implementation record

**Design Top-Down. Verify Bottom-Up. Iterate Across.**

Phase 8A adds the v1.1.0 Python application layer and the 1.0.0 assessment
contracts. It measures modeled initiating failures, temporal threshold
shortfall and value-time exposure. The research tree supplies the mathematical
definitions and the reference implementations.

## Baselines and custody of evidence

| Identity | Verification |
| --- | --- |
| Starting main | Commit `739aae7a2ebd593ddd482600a749db0991e8c240`, tree `57ae433c6016ac1cdb72a3da46b4051871376080`, [passing main workflow](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48950608351). |
| Frozen scientific v1.0.0 | Release ID `479198179`, lightweight tag at commit `27be36c85e197b404ad38891461cc07306869d08`, tree `d76f859d44785b5268cd87a22a4d8340a7dc12ab`, [passing workflow](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48937358221). GitHub reports the release record as mutable. The fixed commit and tree identify the verified source. |
| Installed engine | `appendix_bcd_validation_engine.py` from v1.0.0, SHA-256 `97e9908c71db5d3e314f36c2ea69d25e73730bfa050770c7d03db47bbe5bc1af`. Identical bytes on the baseline main and in the SDK wheel. The SDK checks the hash before assessment. |

The two baseline source inventories each contained 153 tracked blobs. All
were matched to GitHub blob IDs and their reconstructed trees matched GitHub's
tree IDs. This patch adds SDK files, updates the README, and records its new
hash and the research-only index scope in the live Phase 7F manifest. The
frozen v1.0.0 manifest is still available at its source identity. Existing
datasets, protocols, tests, verification obligations, negative findings,
counterexamples and computational source bytes keep their historical paths
and hashes. The SDK's wheel and source distribution package the application
contract and the frozen engine. The repository remains the scientific replay
artifact.

## Architecture and traceability

| Layer | Decision and scientific reference |
| --- | --- |
| Contracts | Four Draft 2020-12 JSON Schemas with version and type discriminators. Runtime checks add cross-reference, uniqueness, lineage, admissibility, and receipt consistency checks. See the [SDK guide](PHASE8A_SDK.md). |
| Structural adapter | Paper I (B.1)–(B.5), (C.10)–(C.10a), Theorem D.1 and Paper II §3.1–3.2. Uses frozen unary reduction closure and the exact enumerator for small residual universes. The larger residual adapter uses the Phase 7C cardinality-layer method with a greedy feasible upper bound and a deterministic candidate cap. |
| Temporal adapter | Paper I (B.9)–(B.10), (C.4)–(C.7), (D.13)–(D.14) and Paper II §3.3. The SDK builds the live stage view from explicit lineage and finds separate extrema over finite trajectories. Residuals use the frozen exact enumerator. The independent projections and objective-specific recurrence keep infinity and empty trajectory families explicit. |
| Evidence | Paper I (D.12) and the frozen Strong Kleene conjunction. The supplied and independently verified channels are distinct. The SDK reports the independent channel as unknown. |
| Packaging | Setuptools maps the byte-identical research module into the build as a standalone module. `crv` is the supported import surface. No research source had to move or change. |

Working assumptions include unit-cost initiating roots, monotone compromise
targets, unary reduction closure, declared route exhaustiveness where
specified, bounded finite time and failure families, and settlement transitions
at modeled stage boundaries. Structural cuts concern compromise, while
availability would need separate outage incidence. The optional uncertainty
bracket excludes omitted routes and unknown interactions beyond the specified
one-root family. Fully supplied evidence is still a caller declaration.
See [Paper I](https://doi.org/10.5281/zenodo.25109083) and
[Paper II](https://doi.org/10.5281/zenodo.25114601).

## Validation evidence

| Gate | Local execution |
| --- | --- |
| Baseline CI | The separate main and v1.0.0 workflow receipts above report success. |
| Scientific regression and formal obligations | 33 regression and 25 formal/modeled compatibility tests on Python 3.12, using the frozen relocation harness and Z3 4.16.0. The original Node.js fixture check matched 7/7 architectures. The full engine summary command completed with seed `20261211`. |
| Integrity | Phase 7B–7E dataset, source, formal-outcome and archive verifiers ran. The Phase 7F index verified 151 files, 11 evidence entries and 294 catalogue entries. The separate figure correction verified the preserved original evidence. |
| Structural equivalence | D0, D1 and D2 pinned architectures were compared to the frozen dual solver across baseline and prior-failure cases. An independent small enumerator compared 32 seeded cases involving reduction closure, restricted roots, and residual failures. A 24-root case returned the certified interval [3, 24] with a feasible witness. |
| Temporal equivalence | Three fixed-budget cases matched the frozen migration engine. Cartesian enumeration checked the mobile, persistent, static and remediation semantics, rate limits and mathematical irreversibility. A separate fixture checked that duration and value-time choose different optimizing trajectories. |
| Full archived replay | 22 comparisons passed under the preserved comparison policy across six source snapshots. The pinned trees supplied 337 verified blob paths. The historical simulator retained its explicit original-run parity limitation, and the first Phase 7D mutation failed as registered. None of the comparisons was an unexplained discrepancy. |
| SDK and packaging | 22 SDK tests and all four synthetic scenarios passed from outside the repository with wheel and isolated source installs on Python 3.11, 3.12, 3.13 and 3.14. Builds used setuptools 79.0.1. All eight installs used offline package sources and passed dependency checks. PR workflow evidence is recorded on GitHub. |

## Security scope and follow-on work

The SDK accepts bounded JSON or plain built-in JSON values. Strict field
allowlists, safe whole numbers, closed schema versions, deterministic work
limits and reason-tagged unknowns prevent missing inputs from becoming
favorable results. The package works offline. It exposes no credential,
transaction signing, submission, or automatic execution-authorization
interface. Identifiers must be non-sensitive aliases. Assessment digests
allow reproducible comparison of content. Authenticity, freshness, model
coverage and physical independence remain evidence obligations.

The stable profile excludes conjunctive reductions, arbitrary capacity and
fee constraints, reorgs, consensus or deployment validation, native
post-quantum settlement verification, external attestation and Eq. (D.12)
operational acceptance. Existing research modes cover additional models and
remain separate. Larger inventories will require new deterministic bounds
and a reviewed, independently validated solver profile.

Phase 8B should implement an opt-in, read-only Bitcoin Core projection using
the SDK's `AssessmentSource` protocol and explicit network and wallet
context. Keep RPC permissions minimal. Preserve inventory gaps when the
source cannot establish an output's predicate or the relevant governance
routes. Keep chain freshness, confirmation depth, reorganization behavior
and source provenance explicit. Local wallet or RPC behavior must never
convert a modeled cut into execution authority. Downstream governance,
including AILEE, should consume assessments without inheriting authority
from the SDK.
