# Phase 8D.2 implementation record

Status: candidate; installed SDK CI, existing historical integrity workflows and author review required.

- Added explicit completion policy and generated assessment receipt contracts.
- Exposed typed DependencyEvidenceEngine and EvidenceConditionedAssessment via crv.dependencies; existing Phase 8D.1 entry points remain available.
- Reused pinned mathematical routines and independently enumerated small cuts; independently check feasible witnesses.
- Kept fixed-path conditional bounds distinct from evidence coverage and operational assurance.
- Added separate named recovery, containment and explicitly assumed composite path groups and continuity declaration metadata.
- Bound explicitly selected observed UTXOs to existing Phase 8C projection and optional matching Phase 8C.1 wallet measurement.
- Added regression tests for exact and bounded families, invalid constraints, prior failures, reductions, out-of-scope results, recovery, deterministic receipts, conflict propagation and observed predicate preservation.

No modifications to frozen engine, published papers, historical evidence, mainnet access, workflow configuration or package version. The Phase 7F index excludes Phase 8 application-layer artifacts. No successful test execution is claimed by this record. Phase 8D.3 must complete worked architecture experiments, live Regtest paired comparison, comprehensive privacy/resource testing, documentation and scientific traceability. Evidence authenticity, actual family membership and operational independence remain unestablished. Explicit families do not support arbitrary graph changes; signature and attestation evaluation remain unsupported. No release or merge is authorized.

## Phase 8D.3 — Validation candidate

Phase 8D.2 merged at `f8a127566f70f2f5dbb4cf7019c27a86438fc2a0`; the preceding PR head `045ffa92ca64ec42da66450333870e6acc91d464` passed SDK run 48999856133, prospective validation run 48999856214 and Regtest run 48999856186. These are prior-stage results only.

- Eight synthetic architectures now have an executable runner with independently specified regression assertions and computed receipts. The SDK workflow compares wheel and sdist reports and publishes replay-checked artifacts.
- A paired isolated Regtest fixture uses one actual read-only observed asset inventory and two declared custody architectures. It preserves settlement and temporal observations, checks the prohibited RPC boundary, and exports only an aggregate result.
- Negative controls address malformed and oversized inputs, completion count, cooperative deadline, payload access, redaction, deterministic replay and continuity declarations.
- README and its live artifact-index entry are reconciled; frozen scientific identities and artifacts are unchanged.
- The [controlled validation protocol](PHASE8D_VALIDATION.md) documents conditional assumptions, expected results, reproduction, Appendix A context and limitations.

### Acceptance ledger

Implemented at candidate level: architecture and evidence contracts; explicit root incidence; evidence evaluation; conflicts and stale evidence; explicit completion families; independent reference solver; distinct modeled authorization boundaries; selected exposure binding; continuity declarations; local redaction and parser/solver limits; executable controlled experiment and Regtest protocols.

Outstanding until the candidate CI completes: verified computed architecture results, successful live Regtest comparison, wheel/sdist replay, packaging compatibility and historical integrity checks. Archive the exact candidate commit, workflow IDs, artifact references, result digests and observed aggregate findings in a subsequent record. No claim of completed empirical validation or release readiness is made here.

Remaining scope limitations: only bounded local digest checking; no independent architectural truth or source authentication; fixed-path addition-only families; no proof of actual membership; reference enumeration capped at eight usable roots; cooperative deadline; no verified operational recovery, spendability or deployment assurance. The authorized mainnet wallet campaign remains separate and is not executed by this phase.

Suggested Phase 8E: evidence provenance and supported independently scoped verification methods, followed by explicit non-monotone completion semantics only after mathematical justification. No new mainnet permissions or release publication are authorized.

## Verified Phase 8D closure — 2026-12-12

The preceding candidate-status statements are retained as historical implementation notes and are superseded by the verified closure in [Phase 8D results](PHASE8D_RESULTS.md). PR #16 merged at `5d67ea5046f6c3c039dc28eda3cd7d2cbbd501d5` after all three corrected PR workflows passed. All three main-branch workflows also passed. The eight synthetic cases, wheel/sdist replay on Python 3.11–3.14, paired live Regtest aggregate and historical integrity checks are confirmed by CI. Operational and model-scope limitations remain unchanged. The v1.1.0 source release preparation retains contract version 1.0.0 and the frozen engine. Tagging and publication remain separate author-controlled actions.
