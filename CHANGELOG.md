# Changelog

## [1.9.0] — Conditional Legacy-Network Continuity Qualification

Release candidate; hosted CI verification and author approval required before tagging `v1.9.0`.

- Add Phase 19 Track A (`experiments/phase19/phase19_appendix_checks.py`, `phase19_appendix_evidence.json`, `replay.py`) verifying all *Two-Strand Ledger–Wallet Pairing V4.2* Appendix A Table 19 bounded checks using only Python's standard library (`81/81` exhaustive unit deadline profiles, `500` weighted interval-cut instances, `500` unit release-window instances, `500` Theorem A.10 / Eq. A.29 candidates with `164` clipped sufficient-capacity instances and `0` EDF violations, `CE1`, `CE2` with exact `2` feasible schedules, empty-window rejection, and exact rational witnesses for Theorem A.5, Theorem A.7, Proposition A.8, Proposition A.11, and Section A.10).
- Add Phase 19 Track B (`experiments/phase19/phase19a/`) as a separately implemented supplementary computational campaign (distinct from earlier exploratory Gemini experiments) with isolated dependencies (`numpy==1.26.3`, `scipy==1.12.0`, `networkx==3.4.2` confined strictly to `experiments/phase19/phase19a/requirements.txt`): `600/600` solver-reported optimal HiGHS MILP runs (`maximize_migrated_claim_count`, `mip_rel_gap=0.0`, all `600` returned schedules verified feasible), `2,200` runs in a bounded state-based diagnostic model of Theorem A.4's five continuity obligations (distinguishing single-snapshot quorum availability from eventual finalization; separating checkpoint/ownership, authorization, state integrity, deadline, intervention, and operational freeze failures with exact 31-subset same-run inclusion–exclusion `573 == 573`, `3` architectural redundancy witnesses, `1` non-adversarial execution witness, and `1` valid `w_max` slack non-necessity counterexample), `1,500` i.i.d. stochastic runs in synthetic statistical clusters (Student-$t$ CIs, 10,000-resample bootstrap CIs with `seed 19009`, CVaR95, Wilson CIs, Welch/permutation tests with `seed 19008`, Fisher exact + Newcombe–Wilson CIs; zero within-cluster correlation), `20/20` regressions, `10/10` mutation witnesses, `100/100` fresh DP-vs-MILP cross-checks (`Random(19999)`), strictly independent differential verifier `phase19_diff_verify.py` (`14/14` checks), and [FINAL_QUALIFICATION_REPORT.md](experiments/phase19/FINAL_QUALIFICATION_REPORT.md).
- Bump root SDK package version to `1.9.0` while keeping zero third-party core runtime dependencies, all 22 JSON schema `1.0.0` contracts, companion `btc_pq_containment` (`0.1.0`), frozen Phase 17C (`v1.7.1`), and frozen Phase 18 (`v1.8.0`) unchanged. Does not claim Tier E7 Bitcoin Core implementation correspondence, native Layer-1 post-quantum security, or production custody assurance.

## v1.8.0 — Comparative Structural–Temporal Simulation and Adversarial Scientific Qualification

Release candidate; hosted verification and author approval required.

- Archive byte-exact v2.0 and v3.0 Two-Strand workbenches, execution harnesses, evidence and computational audit results under `experiments/phase18/`.
- Distinguish normal, recovery, either-route and joint route-failure objectives; retain the shared recovery-domain counterexample and all unresolved workbench defects.
- Preserve 15 synthetic recovery configurations (750,000 seeded trial evaluations), analytical probability models, mutation witnesses and settlement-state counterexamples; add portable replay, independent recovery statistics, SHA-256 manifest and dedicated CI.
- Preserve v1.7.1 Phase 17C formal artifacts, all 22 schema 1.0.0 contracts, and companion version 0.1.0. No new formal proof, production custody security or implementation refinement is claimed.

## v1.7.1 — Formal Verification Refinement and SMT Qualification

Release candidate; new results require hosted verification and author approval.

- Refine weak SMT constraints, preserve baseline identifiers, append constructive quorum sufficiency, alignment, cut and non-vacuity checks (48 total proposed obligations).
- Isolate declarations, add a classification manifest and deterministic receipt schema 2 with actual execution metadata and explicit local solver override.
- Add a separate single-intent abstract transition model (17 proposed obligations) with explicit induction, bounded traces and guard mutations; full dynamic verification and implementation refinement remain open. Preserve published v1.7.0 and Phase 17B historical results.
- Keep JSON contract schema 1.0.0 and independent companion version 0.1.0 unchanged. See [Phase 17C audit](experiments/phase17/SMT_VERIFICATION_AUDIT.md).

## v1.7.0 — Complementary Authorization Architecture and Quantum Containment Boundaries

Published at commit `71b2375b8c65eeff136626c520d4b7cbce11fe65`.

- Add the Phase 17 and Phase 17B corrective audit investigation of the CRISPR-inspired Complementary Authorization Architecture ([principal report](experiments/phase17/COMPLEMENTARY_AUTHORIZATION_ARCHITECTURE.md), [corrective audit](experiments/phase17/PHASE17B_CORRECTIVE_AUDIT.md)), with `34` scoped Lean 4.19.0 declarations, `30` ordered Z3 4.16.0 `QF_LIA` checks, `20` controlled comparative and corrective scenarios, exhaustive finite bounds (`512` closure topologies, `4,355` quorum tuples, `2,401` 4-step traces), and `5` isolated Bitcoin Core `v30.2.0` Regtest consensus experiments (`R1`–`R5`).
- Establish explicit mathematical separation between off-chain Type 1 governance (`B`), stateless conjunctive hybrid+PQ reference enforcement (`C1`), and two-stage delayed vault / consensus-stateful revocation (`C2`), preserving baseline counterexamples `CE-01`–`CE-12` alongside adjudicated baseline defects `CE-B01`–`CE-B10` and release-candidate hardening controls `H1`–`H6`.
- Reference author-reserved Zenodo DOI [`10.5281/zenodo.25250528`](https://doi.org/10.5281/zenodo.25250528) for the forthcoming Phase 17/17B research manuscript (reserved pending confirmed publication and distinct from any subsequent `v1.7.0` software archival DOI), record verified provenance in [`experiments/phase17/PROVENANCE_RECORD.md`](experiments/phase17/PROVENANCE_RECORD.md) / [`PROVENANCE_RECORD.json`](experiments/phase17/PROVENANCE_RECORD.json), and preserve all previous manuscript DOIs, frozen evidence, and release tags (`v1.0.0`–`v1.6.0`).
- Reconcile root SDK package, citation, version assertion, and current documentation to `1.7.0`. Preserve all `22` JSON schema `1.0.0` contracts, existing assessment algorithms, companion `btc_pq_containment` package version `0.1.0`, and all prior frozen releases and historical receipts.
- Refresh only the affected `README.md`/`CITATION.cff` entries and enclosing index digest of the working Phase 7F artifact index. Experimental reference verifiers (`C1`/`C2`) are research models, not deployed Bitcoin consensus rules; after authorized merge, `v1.7.0` must resolve strictly to the exact merged `main` release commit. See [PR #35](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/35).

## v1.6.0 — Bitcoin Post-Quantum Containment Companion

Release record; see [PR #33](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/33) and the [companion README](companions/btc_pq_containment/README.md). Prior releases and frozen artifacts remain unchanged.

## v1.5.0 — Distributed Quantum-Threat Containment and Mathematical Qualification

[Published research release](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.5.0) for Phases 10H–16B. The subsequent v1.6.0 candidate reconciles the inherited SDK metadata; prior releases and frozen artifacts remain unchanged.

## v1.4.1 — Scientific Qualification and Deployment Assurance Refinement

Release candidate; integration and main-branch qualification required before publishing.

- Integrate the Phase 10 research harness and evidence-conditioned qualification argument (CSTDAF) into the main release lineage. The historical Phase 10 record maps 45 obligations; it retains authenticated inventory omissions, protocol distinctions, finite checks, same-host fault experiments, journal recovery and chain reversal. Integrated deployment assurance remains unknown.
- Preserve the original audited mathematical SHA-256 and historical qualification artifacts. Pin the exact editorially revised manuscript separately; verify the proof body and original 26 references are unchanged. Add a regression rejecting modified bytes for every active pinned source.
- Reconcile SDK version, tests, documentation and citations at 1.4.1. All 22 JSON contracts remain 1.0.0. No SDK runtime algorithm, signing/custody permission or mandatory dependency changes.
- Reconcile only README/CITATION.cff entries and the enclosing digest of the Phase 7F working index. Preserve the previous index at the v1.3.0 snapshot.
- See [deployment assurance](DEPLOYMENT_ASSURANCE.md) and [integration record](experiments/phase10/INTEGRATION_RECORD.json). Prior green Phase 10 checks do not qualify this integrated commit; require all applicable CI on the candidate and actual merge. No external human peer review or production assurance is claimed.

## v1.4.0 — Published release targeting discrepancy

[Published release](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.4.0) points to `cd894ccaf683fd2076e9ce7e761add4792f768d0`, exactly the v1.3.0 snapshot (package 1.3.0, without Phase 10). PR #28 merged into the Phase 9 development branch rather than main. The tag is retained for provenance; do not cite v1.4.0 as evidence of integrated Phase 10 code. PR #29 prepares the corrected v1.4.1 release without moving published tags.

## v1.3.0 — Mathematical Foundations and Scientific Qualification

[Published release](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.3.0) at `cd894ccaf683fd2076e9ce7e761add4792f768d0`.

- Consolidate Phase 8F computational qualification and Phase 9 mathematical foundations: four lemmas, fourteen theorems including CSTRAT, eleven conditional principles and 25 scoped Lean declarations.
- Link Paper III: [10.5281/zenodo.25134613](https://doi.org/10.5281/zenodo.25134613). Preserve the audited proof body and pinned v1.2.0 evidence.
- Update SDK distribution identity, version assertion, citation metadata, guide and README. All 22 schema versions remain 1.0.0; assessment algorithms and permissions are unchanged.
- Historical report hashes include SDK version identity; v1.3.0 replay must be evaluated separately. No retroactive relabeling of v1.2.0 receipts.
- Reconcile only README and CITATION.cff entries in the Phase 7F working integrity index and its enclosing digest. The [prior index](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/cdf6b81e38df2cc4d8bb69e5c73441ccfc36c2c9/reports/phase7f/artifact_index.json) and [prior provenance](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/cdf6b81e38df2cc4d8bb69e5c73441ccfc36c2c9/reports/phase7f/provenance.json) remain immutable at the audited commit.

No full CSTRAT machine proof, implementation refinement or operational assurance is asserted. Phase 10 is separate from this published snapshot.

## v1.2.0 — Adversarial Migration Assessment and Robust Strategy Analysis

[Published release](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.2.0).

- Stage-by-stage modeled migration accounting, objective-specific witness replay and matched pair comparisons.
- Finite matched strategy families, terminal-policy goal shortfall, exact objective and goal-aware Pareto frontiers.
- Bounded multi-scenario adversarial sensitivity, finite trace-family inclusion and monotonicity checks, scenario frontier stability and robust worst-coordinate envelopes.
- Six additional versioned contracts; all 22 contracts retain schema version 1.0.0.
- Three reproducible synthetic reports, 112 passing SDK tests per distribution on the pre-release baseline, and scientific consolidation with explicit evidence provenance and limitations. See [Phase 8E results](docs/PHASE8E_RESULTS.md).

The original engine and published releases are preserved. No authenticated evidence appraisal, operational assurance, transaction execution or new mainnet permissions.

## v1.1.0 — Evidence-Conditioned Cryptographic Resilience SDK

[Published release](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.1.0).

Phases 8A–8D add:

- Installable, standard-library-only Python 3.11–3.14 SDK with structural residual cuts and fixed-schedule migration metrics.
- Versioned read-only Bitcoin Core 30.2 Regtest wallet observations and bounded exposure evidence.
- Conditional cryptographic exposure and observable candidate-block eligibility as separate measurements; registered archival mainnet census and restricted authorized wallet interface.
- Explicit root incidence, architecture and evidence contracts, bounded local SHA-256 content checks, conservative dependency projections, finite completion families, independent small-model reference enumeration and evidence-conditioned receipts.
- Separate modeled governance, settlement and named recovery/containment outcomes; explicit composite assumptions; local redaction and resource limits.
- Eight controlled architecture experiments and paired live Regtest comparison, with reproducible wheel/sdist checks. See [verified results](docs/PHASE8D_RESULTS.md).

Compatibility: package version 1.1.0; all sixteen JSON contracts retain schema version 1.0.0. Existing public APIs and frozen research-engine identity are preserved. No real asset authorization, signing, spending, operational certification or verified independence is supplied. No new mainnet permissions. Authenticated provenance and scoped independent appraisal are future work.

## v1.0.0 — Frozen scientific reference

[Published scientific research release](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.0.0), cited by Paper II. Its source and historical artifacts remain frozen.
