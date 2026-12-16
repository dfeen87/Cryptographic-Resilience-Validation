<div align="center">

# Cryptographic Resilience Validation

### Beyond cryptographic diversity: structural, temporal, and end-to-end security

**An open-source scientific research initiative and evidence-conditioned cryptographic resilience SDK**

*Research focus: structural, temporal and economic resilience of cryptographic authorization, with post-quantum Bitcoin wallet governance as the primary modeled application.*

**Python · Dependency hypergraphs · Combinatorial optimization · Bitcoin Core · SMT-LIB / Z3 · Lean 4**

[![SDK v1.9.0 candidate](https://img.shields.io/badge/SDK-v1.9.0_candidate-0f766e?style=flat-square&logo=github)](experiments/phase19/README.md)
[![Historical SDK v1.3.0](https://img.shields.io/badge/Published_SDK-v1.3.0-64748b?style=flat-square)](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.3.0)
[![Python 3.11–3.14](https://img.shields.io/badge/Python-3.11--3.14-3776AB?style=flat-square&logo=python&logoColor=white)](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49001723204)
[![Runtime dependencies: zero](https://img.shields.io/badge/Runtime_dependencies-0-64748b?style=flat-square)](docs/PHASE8A_SDK.md)
[![130 SDK tests on audited baseline](https://img.shields.io/badge/Baseline_SDK_tests-130_passed-22863a?style=flat-square)](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49014232619)
[![Lean 4: 25 declarations](https://img.shields.io/badge/Lean_4-25_checked-5b4b8a?style=flat-square)](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49014232638)
[![Bitcoin Core 30.2 Regtest](https://img.shields.io/badge/Bitcoin_Core-30.2_Regtest-F7931A?style=flat-square&logo=bitcoin&logoColor=white)](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49001723239)

[![Paper I DOI](https://img.shields.io/badge/Paper_I_DOI-10.5281%2Fzenodo.25109083-0b7285?style=flat-square&logo=zenodo&logoColor=white)](https://doi.org/10.5281/zenodo.25109083)
[![Paper II DOI](https://img.shields.io/badge/Paper_II_DOI-10.5281%2Fzenodo.25114601-0b7285?style=flat-square&logo=zenodo&logoColor=white)](https://doi.org/10.5281/zenodo.25114601)
[![Paper III reserved DOI](https://img.shields.io/badge/Paper_III_DOI-10.5281%2Fzenodo.25134613-0b7285?style=flat-square&logo=zenodo&logoColor=white)](https://doi.org/10.5281/zenodo.25134613)
[![Phase 17 manuscript reserved DOI](https://img.shields.io/badge/Phase_17_DOI-10.5281%2Fzenodo.25250528-0b7285?style=flat-square&logo=zenodo&logoColor=white)](https://doi.org/10.5281/zenodo.25250528)
[![Research status: Proposed / Modeled](https://img.shields.io/badge/Research-Proposed%20%2F%20Modeled-64748b?style=flat-square)](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/1)
[![License: MIT](https://img.shields.io/badge/License-MIT-2563eb?style=flat-square)](LICENSE)

[![Python CI 3.12](https://img.shields.io/badge/Python_CI-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](#reproduce-the-research)
[![Formal verification: SMT-LIB / Z3](https://img.shields.io/badge/Formal_Verification-SMT--LIB%20%2F%20Z3-5b4b8a?style=flat-square)](#what-the-baseline-actually-establishes)
[![Merged research snapshot: CI passed](https://img.shields.io/badge/Merged_Research_Snapshot-CI_passed-22863a?style=flat-square&logo=githubactions&logoColor=white)](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48933904025)

[Quick start](#quick-start) · [SDK capabilities](#sdk-capabilities) · [Verified SDK results](#verified-sdk-results) · [Research findings](#research-at-a-glance) · [Reproduce the research](#reproduce-the-research) · [Citation](#citation-and-license)

[Release v1.5.0](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.5.0) · [Bitcoin PQ companion](companions/btc_pq_containment/README.md) · [Mathematical foundations](CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md) · [Deployment assurance](DEPLOYMENT_ASSURANCE.md) · [SDK guide](docs/PHASE8A_SDK.md) · [Evidence registry](reports/phase7f/evidence_registry.json) · [Research limitations](docs/PHASE7F_RESEARCH_LIMITATIONS.md)

*Don Michael Feeney Jr. · Member of Information Physics Institute*

</div>

> **Research status — Proposed / Modeled.** CRV combines the frozen six-phase computational research package with a locally installable, non-custodial assessment SDK. Observed executions and conditional modeled results are distinct. CRV is not a production wallet, signing service, custody platform, or security certification. Physical independence, authenticated architectural truth and operational resilience remain unestablished. Native post-quantum Layer-1 enforcement is hypothetical. Do not use this software to authorize or safeguard real assets.

---

## Start here — scientific software and research releases

| Release | Purpose | Evidence |
| --- | --- | --- |
| v1.9.0 — Conditional Legacy-Network Continuity Qualification (candidate) | Phase 19 (V4.2): Track A stdlib Appendix A Table 19 checks (`164/500` clipped slack, `0` violations) + Track B separately implemented Phase 19A MILP (`600` solver-reported optimal), Theorem A.4 diagnostic ablation (`2,200`), i.i.d. stochastic/CVaR95 (`1,500`), `14/14` diff-verify checks | [Phase 19 README](experiments/phase19/README.md) · [Final qualification report](experiments/phase19/FINAL_QUALIFICATION_REPORT.md) · [Replay](experiments/phase19/replay.py) |
| v1.8.0 — Comparative Structural–Temporal Simulation (frozen) | Phase 18 comparative v2/v3 workbench archive and 750,000-trial recovery replay | [Phase 18 README](experiments/phase18/README.md) · [Qualification](experiments/phase18/QUALIFICATION.md) · [PR #37](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/37) |
| v1.7.0 — Complementary Authorization Architecture and Quantum Containment Boundaries (published) | Phase 17 & 17B audit: 34 Lean 4.19.0 declarations, 30 Z3 4.16.0 checks, 20 scenarios, Regtest R1–R5 | [Phase 17 report](experiments/phase17/COMPLEMENTARY_AUTHORIZATION_ARCHITECTURE.md) · [Phase 17B audit](experiments/phase17/PHASE17B_CORRECTIVE_AUDIT.md) · [PR #35](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/35) |
| v1.6.0 — Bitcoin Post-Quantum Containment Companion | Conditional finite-world verification for BIP-360, SHRINCS and BIP-361; separate Python package (`0.1.0`) | [Companion](companions/btc_pq_containment/README.md) · [PR #33](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/33) |
| [v1.5.0 — Distributed Quantum-Threat Containment and Mathematical Qualification](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.5.0) | Published research release for Phases 10H–16B | [Release record](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.5.0) |
| v1.4.1 — Scientific Qualification and Deployment Assurance Refinement (candidate) | Phase 10 integration, exact integrity checks and controlled laboratory qualification | [Deployment assurance](DEPLOYMENT_ASSURANCE.md) · [Integration record](experiments/phase10/INTEGRATION_RECORD.json) |
| [v1.4.0 — release targeting discrepancy](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.4.0) | Published tag resolves to v1.3.0, not Phase 10 | See [correction record](experiments/phase10/INTEGRATION_RECORD.json) |
| [v1.3.0 — Mathematical Foundations and Scientific Qualification](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.3.0) | Phase 8F cross-layer qualification, Phase 9 CSTRAT and scoped Lean verification | [Mathematical foundations](CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md) · [Phase 8F evidence](docs/PHASE8F_RESULTS.md) |
| [v1.2.0 — Adversarial Migration Assessment and Robust Strategy Analysis](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.2.0) | Phase 8E migration reporting, matched strategy frontiers and trajectory sensitivity | [Verified Phase 8E results](docs/PHASE8E_RESULTS.md) |
| [v1.1.0 — Evidence-Conditioned Cryptographic Resilience SDK](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.1.0) | Installable Python application layer, Phases 8A–8D | [SDK results](docs/PHASE8D_RESULTS.md) · [Changelog](CHANGELOG.md) |
| [v1.0.0 — Frozen scientific reference](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.0.0) | Phase 7A–7F computational research package cited by Paper II | [Scientific consolidation](docs/PHASE7F_SCIENTIFIC_CONSOLIDATION.md) · [Replication guide](docs/PHASE7F_REPLICATION_GUIDE.md) |

The published v1.1.0 tag resolves to [`a4b56c3`](https://github.com/dfeen87/Cryptographic-Resilience-Validation/commit/a4b56c367cd8c070c6363ada3ed12a3ea77c0b71). All three workflows passed for that commit: [SDK installation](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49001723204), [computational/formal validation](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49001723161) and [live Regtest](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49001723239). These are pinned execution records, not a live CI-status claim.

The v1.9.0 candidate preserves existing assessment algorithms, all 22 schema 1.0.0 contracts, zero core runtime dependencies, and the independent companion package (`0.1.0`), as well as frozen Phase 17C (`v1.7.1`) and Phase 18 (`v1.8.0`) baselines. The published v1.4.0 and v1.3.0 tags both resolve to `cd894ccaf683fd2076e9ce7e761add4792f768d0` (package 1.3.0, without Phase 10). The historical v1.4.1 integration record addresses that release-targeting discrepancy; v1.6.0 added the independently versioned companion (`0.1.0`), v1.7.0 integrates the Phase 17/17B complementary authorization audit, and v1.8.0 archives the Phase 18 comparative workbench. Published tags and frozen preprint evidence are not changed.

### Quick start

Python 3.11–3.14; no mandatory third-party runtime dependencies. Install the published SDK from its tagged source in an isolated environment:

```bash
git clone --branch v1.3.0 --depth 1 https://github.com/dfeen87/Cryptographic-Resilience-Validation.git
cd Cryptographic-Resilience-Validation
python -m venv .venv
# Activate the environment (POSIX shells):
source .venv/bin/activate
python -m pip install .
python examples/structural_boundaries.py
python examples/dependency_evidence.py
```

On Windows, activate the environment using the appropriate shell script or run its Python executable directly. Building from source requires setuptools 77 or newer and the build frontend. The examples use declared synthetic inputs; neither command requires access to a Bitcoin node or real wallet. For historical Phase 7 replay, use a **full Git clone** and the separate [reproduction instructions](#reproduce-the-research).

```python
from crv import SDK_VERSION, SCHEMA_VERSION, ResilienceEngine
from crv.dependencies import DependencyEvidenceEngine
from crv.exposure import ExposureEngine

print(SDK_VERSION, SCHEMA_VERSION)  # 1.3.0, 1.0.0 (published tag)
```

See the [SDK guide](docs/PHASE8A_SDK.md) and [worked examples](examples/) for complete inputs. Package version and the 22 JSON contract versions (1.0.0) are independent identities. The v1.9.0 candidate checkout reports SDK_VERSION 1.9.0. The separate companion package retains version 0.1.0 and its original computational output identity.

### SDK capabilities

| Phase | Capability | Documentation |
| --- | --- | --- |
| 8A | Structural cuts, residual resilience, fixed-schedule migration metrics and deterministic receipts | [SDK guide](docs/PHASE8A_SDK.md) · [Implementation](docs/PHASE8A_IMPLEMENTATION.md) |
| 8B | Bounded, read-only Bitcoin Core 30.2 Regtest wallet observation | [Adapter](docs/PHASE8B_BITCOIN_CORE_ADAPTER.md) · [Implementation](docs/PHASE8B_IMPLEMENTATION.md) |
| 8C | Per-UTXO supported script predicates, public-key visibility, exposure bounds and satoshi accounting | [Exposure inventory](docs/PHASE8C_UTXO_EXPOSURE_INVENTORY.md) · [Implementation](docs/PHASE8C_IMPLEMENTATION.md) |
| 8C.1 | Conditional exposure separated from observable next-block eligibility; registered archival census and restricted authorized mainnet watch-only interface | [Protocol](docs/PHASE8C1_EMPIRICAL_PROTOCOL.md) · [Eligibility](docs/PHASE8C1_CONSENSUS_ELIGIBILITY.md) · [Results](docs/PHASE8C1_EMPIRICAL_RESULTS.md) |
| 8D | Versioned architecture/evidence, bounded content checks, explicit completion families, conditional cuts, independently checked small models and redacted receipts | [Evidence framework](docs/PHASE8D_DEPENDENCY_EVIDENCE.md) · [Semantics](docs/PHASE8D_EVIDENCE_SEMANTICS.md) · [Completions](docs/PHASE8D_MODEL_COMPLETIONS.md) · [Validation](docs/PHASE8D_VALIDATION.md) · [Results](docs/PHASE8D_RESULTS.md) |

### How the SDK fits together

```mermaid
flowchart TD
    A["Declared architecture and dependency incidence"] --> E["Evidence evaluation: scope, integrity, freshness and conflicts"]
    B["Local evidence records and bounded content"] --> E
    E --> U["Explicit admissible completion family"]
    U --> C["Residual cuts and conditional extrema"]
    O["Read-only wallet observation"] --> X["Supported cryptographic predicates and exposure inventory"]
    X --> T["Separate observable temporal eligibility"]
    X --> P["Selected settlement projection"]
    P --> C
    T --> R["Local assessment receipt"]
    C --> R
    R --> S["Governance, settlement and scoped outcome results"]
    R --> Q["Redacted counts"]
```

The diagram is conceptual: the caller explicitly binds selected exposure observations to compatible declared models. Content hashes establish agreement with supplied bytes, not source authenticity or claim truth. Missing evidence does not prove an absent dependency. Finite addition-only model families are conditional on actual membership, and direct settlement is not inferred from governance. Recovery and containment metadata do not establish operational execution.

### Verified SDK results

| Validation measure | Recorded result |
| --- | --- |
| Installed-package SDK tests | 130 per distribution on Python 3.11–3.14 at the audited Phase 9 baseline (v1.2.0 development source); candidate rerun required |
| Controlled architecture experiments | Eight confirmed regression cases |
| Reproducibility | Byte-identical wheel/sdist synthetic reports and identical report SHA-256 across all four Python versions |
| Paired live Regtest | One synthetic observed output; 5,000,000,000 satoshis; prohibited transaction RPC denied |
| Historical integrity | Prospective computational/formal and archived artifact checks passed |

#### Controlled architecture comparison

The minimum initiating-root cut κ is a **count of additional modeled failures**, not an attack probability, cost or security rating. All eight experiments retain the same declared direct settlement target.

| Declared architecture | Governance κ interval | Direct settlement κ |
| --- | ---: | ---: |
| Separate signing domains | [2, 2] | 1 |
| Shared host | [1, 1] | 1 |
| Shared implementation | [1, 1] | 1 |
| Shared administrator | [1, 1] | 1 |
| Shared recovery authority | [1, 1] | 1 |
| Shared mathematical dependency | [1, 1] | 1 |
| Incomplete inventory, optional shared root | [1, 2] | 1 |
| Strengthened governance | [3, 3] | 1 |

The paired live Regtest fixture separately confirmed governance κ = 2 versus κ = 1 for two declared custody models applied to the **same observed output**, while settlement κ remained 1 and known temporal conditions were unchanged. The observation is real within the isolated fixture; custody architecture and hypothetical compromise remain modeled.

[Verified Phase 8D results](docs/PHASE8D_RESULTS.md) contains the exact evaluated commits, run/job identities, report file SHA-256 and artifact archive digests. The complete synthetic reports are reproducible from the tagged example.

#### Restricted historical mainnet census

| Registered historical cohort | Observed outputs | Satoshis |
| --- | ---: | ---: |
| Total, heights 1–100 | 100 | 500,000,000,000 |
| Conditional exposure under the declared hypothetical secp256k1 DLP break | 100 | 500,000,000,000 |
| Exposed, coinbase maturity pending at candidate height 101 | 99 | 495,000,000,000 |
| Exposed, known temporal conditions satisfied at candidate height 101 | 1 | 5,000,000,000 |

Within this fixed cohort, conditional exposure was 100% of observed value and the same-route exposure/known temporal intersection was 1%. This is a restricted historical census, not a sample of the current UTXO set. It establishes neither present-day exposure nor operational spendability, achievable cryptographic compromise, or population-wide risk. The separate authorized mainnet wallet campaign remains unexecuted. No individual outpoints are included in this summary.

[Empirical results and provenance](docs/PHASE8C1_EMPIRICAL_RESULTS.md) · [Durable aggregate](reports/phase8c1/archival_height_100.json)

---

## Phase 8E — Migration assessment and robust strategy analysis

The published v1.2.0 SDK extends v1.1.0 with three local assessment interfaces. The v1.9.0 candidate retains these interfaces.

| Increment | Capability |
|---|---|
| 8E.1 | [Migration reporting](docs/PHASE8E_MIGRATION_REPORTING.md): stage ledger, confirmation-dependent lineage, objective-specific witness replay and matched comparisons |
| 8E.2 | [Strategy comparison](docs/PHASE8E_STRATEGY_COMPARISON.md): finite objective and terminal-goal-aware Pareto frontiers |
| 8E.3 | [Trajectory sensitivity](docs/PHASE8E_TRAJECTORY_SENSITIVITY.md): nested trace-family checks, scenario stability and worst-coordinate envelopes |
| 8E.4 | [Scientific consolidation](docs/PHASE8E_RESULTS.md): observed CI, reproducibility hashes and limitations |

```python
from crv.migration import MigrationReportingEngine
from crv.migration_strategies import MigrationStrategyEngine
from crv.migration_sensitivity import MigrationSensitivityEngine
```

After installing this development checkout, run `python examples/migration_reporting.py`, `python examples/migration_strategies.py` and `python examples/migration_sensitivity.py` using synthetic fixtures only. The tagged v1.3.0 quick start above supports these examples. Phase 8E adds six contracts for 22 total, all independently at schema version 1.0.0.

The merged Phase 8E implementation passed 112 SDK tests per installed distribution on Python 3.11–3.14 and byte-identical replay of all three synthetic examples. In the rotation stress fixture, a budget-one mobile adversary yields 400 satoshi-hours, versus 300 for budget-two persistent compromise. These trace families are nonnested. Goal-aware frontiers preserve distinctions between exposure, pending value and declared terminal-policy attainment. Unknown coverage is not imputed. See the [verified results and provenance](docs/PHASE8E_RESULTS.md). No claim of operational security or universal migration optimality is made.

## Phases 8F and 9 — Computational qualification and mathematical foundations

The [Phase 8F qualification](docs/PHASE8F_RESULTS.md) covers 40 base architectures, 640 randomized assessment cells and 221,368 admissible trajectory occurrences with zero detected reference disagreements in the registered campaign. These counts are not independent samples.

The **Conditional Structural-Temporal Resilience Assessment Theorem (CSTRAT)** integrates residual cuts, causal asset accounting, exact trajectory extrema and robust strategy comparison. The audited mathematical foundation contains four lemmas, fourteen theorems and eleven conditional principles; 25 selected Lean 4 declarations were kernel-checked. The full CSTRAT composition is a written proof, not a fully machine-checked theorem or a proof of Python refinement. The AI-assisted scientific review positions the contribution as a conditional integration of established mathematical methods; priority, external human peer review and operational assurance remain open.

[Paper III DOI](https://doi.org/10.5281/zenodo.25134613) · [Full mathematical record](CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md) · [Lean scope](verification/lean/proof_manifest.json) · [Independent reconstruction](verification/phase9/replay.py)

### Phase 10 — Evidence-conditioned deployment assurance

The proposed five-condition CSTDAF qualification criterion separates mathematical correctness, architectural evidence, protocol correspondence, implementation correspondence and operational validation. Phase 10 maps 45 obligations and records finite checks, authenticated inventory counterexamples, isolated Bitcoin Core Regtest observations, same-host process faults, journal recovery and chain reversal. These are scoped experiments, not physical trust-domain independence or production certification. The integrated assurance verdict remains unknown. See the [research record](DEPLOYMENT_ASSURANCE.md), [qualification record](experiments/phase10/qualification_record.json) and [integration correction](experiments/phase10/INTEGRATION_RECORD.json). The harness is separate from the read-only SDK; the live experiments require a repository checkout, verified Core binary and explicitly installed experimental dependencies.

## Principal scientific contribution

The principal contribution of this research is an integrated and reproducible computational methodology for evaluating structural, temporal, and asset-weighted resilience within cryptographic authorization and migration systems. By connecting dependency-based residual trust-domain cuts, adaptive adversarial trajectories, and confirmed asset-settlement states within a common mathematical framework, this work demonstrates conditional disagreements between security assessments that would otherwise be evaluated independently.

Through paired synthetic experiments, independently formulated optimization references, certified computational bounds, and formal state-transition verification, the research identifies circumstances under which cryptographic diversification, architectural hardening, and governance recovery do not necessarily translate into reduced cumulative asset exposure.

The contribution resides in the methodological integration, application-specific formalization, computational evaluation, and reproducible characterization of these relationships, rather than in a claim to the invention of general cut-set theory, adversarial optimization, or distributed verification methods.

## The research question

**How many distinct initiating trust-domain failures are sufficient to defeat an authorization system, and how does that resilience change during recovery, cryptographic migration, and settlement?**

Combining classical and post-quantum signatures can provide cryptographic diversity. It does not, by itself, establish structural independence. A shared host, administrative authority, software supply chain, attestation authority, or weaker recovery path can dominate the security of an otherwise redundant design.

This repository investigates these dependencies explicitly. It treats wallet governance and blockchain consensus as separate enforcement boundaries, evaluates the weakest modeled authorization path, and measures exposure throughout a migration rather than only at its destination.

The scientific objective is **falsification and reproducibility**, not confirmation of a preferred architecture.

## Research at a glance

The six-phase campaign is merged in [PR #1](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/1). The [merged scientific snapshot](https://github.com/dfeen87/Cryptographic-Resilience-Validation/commit/1130c7fbe25f9f1e2b20a837c884154630c7fda8) passed [CI](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48933904025). Results below are scoped to their registered synthetic populations and abstract models, not real-world attack probabilities or security guarantees.

| Dimension | Selected result |
| --- | --- |
| Structural | Full-radius infrastructure additions raised singleton-cut incidence by 52.08 percentage points in 96 paired Phase 7C graphs. |
| Architectural | Governance hardening was masked in all 16 exposed single-family classical controls; other modeled configurations behaved differently. |
| Temporal | Mobile compromise increased J₂ in 17/32 and J₃ in 30/32 Phase 7C schedules relative to static compromise. |
| Economic | Lower cumulative exposure can coexist with more unresolved asset value; completion-first and exposure-first objectives need not agree. |
| Formal | 54 registered Phase 7D outcomes: 22 UNSAT, 29 SAT and 3 finite checks, including feasibility and adverse controls. |
| Scaling | 175/180 exact cut cardinalities across inventories up to 512 roots; five certified intervals retained. |
| Reproducibility | 22 historical comparisons classified; no reported unexplained material correctness mismatch, with original archival parity and environment limits retained. |

The [final validation report](docs/PHASE7F_FINAL_VALIDATION_REPORT.md) records 58 passing local Python tests, seven historical JavaScript fixture comparisons and a catalogue of 294 counterexamples, adverse observations and bounded results. These are distinct evidence counts, not independent security proofs. The [mathematical contribution registry](docs/PHASE7F_MATHEMATICAL_CONTRIBUTIONS.md) distinguishes standard mathematical identities from modeling and computational findings; scholarly novelty is not yet established.

![Consolidated scientific evidence (corrected panel C comparator)](reports/phase7f/evidence_overview_corrected.svg)

*Figure source data, denominators and generation instructions: [figure sources](reports/phase7f/figure_sources.json). Panel C's comparator label is corrected to Largest-First; see the [figure erratum](docs/PHASE7F_FIGURE_ERRATUM.md).*

## Verified research navigation

| Phase | Evidence and reproduction |
| --- | --- |
| 7A | [Adversarial audit](docs/PHASE7A_ADVERSARIAL_AUDIT.md) |
| 7B | [Mathematics](docs/PHASE7B_MATHEMATICAL_AUDIT.md) · [Comparative experiments](docs/PHASE7B_COMPARATIVE_RESULTS.md) |
| 7C | [Preregistered synthetic-population results](docs/PHASE7C_STATISTICAL_ROBUSTNESS.md) · [Sensitivity](docs/PHASE7C_SENSITIVITY_ANALYSIS.md) |
| 7D | [Transition invariants](docs/PHASE7D_INDUCTIVE_INVARIANTS.md) · [Executable correspondence and limits](docs/PHASE7D_IMPLEMENTATION_CONFORMANCE.md) |
| 7E | [Replay](docs/PHASE7E_REPRODUCIBILITY_REPORT.md) · [Scaling](docs/PHASE7E_COMPUTATIONAL_SCALING.md) · [Provenance](docs/PHASE7E_PROVENANCE_AND_LIMITATIONS.md) |
| 7F | [Scientific consolidation](docs/PHASE7F_SCIENTIFIC_CONSOLIDATION.md) · [Hypotheses](docs/PHASE7F_HYPOTHESIS_ASSESSMENT.md) · [Replication guide](docs/PHASE7F_REPLICATION_GUIDE.md) · [Final validation](docs/PHASE7F_FINAL_VALIDATION_REPORT.md) |

[Consolidated evidence registry](reports/phase7f/evidence_registry.json) · [Counterexamples and bounded results](docs/PHASE7F_COUNTEREXAMPLE_CATALOGUE.md) · [Research artifact index](reports/phase7f/artifact_index.json)

All Phase 7A–7F results are Proposed / Modeled. Manuscript hypotheses H01–H06 remain **NOT ESTABLISHED** under their original criteria.

## Research publications

### Phase 17/17B Manuscript — Complementary Authorization Architecture (DOI Reserved; Publication Not Yet Confirmed)

*Complementary Authorization Architecture for Bitcoin: Mathematical Audit, Formal Verification, and Protocol-Level Investigation*

**Don Michael Feeney Jr. · 2026 · Forthcoming research manuscript accompanying Phase 17/17B**

**Reserved Manuscript DOI (author-reserved; publication not yet confirmed):** [10.5281/zenodo.25250528](https://doi.org/10.5281/zenodo.25250528)

Accompanies the [Phase 17 report](experiments/phase17/COMPLEMENTARY_AUTHORIZATION_ARCHITECTURE.md), [Phase 17B corrective and hardening audit](experiments/phase17/PHASE17B_CORRECTIVE_AUDIT.md), [scientific qualification](experiments/phase17/FINAL_SCIENTIFIC_QUALIFICATION.md), and [provenance record](experiments/phase17/PROVENANCE_RECORD.md). This DOI is reserved strictly for the forthcoming research manuscript until publication is confirmed and is **distinct from any subsequent `v1.7.0` software archival DOI** as well as from Paper I, Paper II, and Paper III.

### Paper III — Structural and Temporal Resilience in Cryptographic Migration

*Structural and Temporal Resilience in Cryptographic Migration — Residual Cuts, Asset Exposure, and Conditional Correctness*

**Don Michael Feeney Jr. · 2026 · Mathematical research preprint**

**DOI:** [10.5281/zenodo.25134613](https://doi.org/10.5281/zenodo.25134613)

Develops CSTRAT, conditional structural-temporal principles, scoped Lean verification and an AI-assisted scientific assessment. The [audited mathematical source](CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md) is distinct from the manuscript publication and from the software release. No claim of full formal refinement or operational security.

### Paper II — Beyond Cryptographic Diversity

*Beyond Cryptographic Diversity: Structural Cuts, Adaptive Compromise, and Settlement Exposure in Cryptographic Authorization*

**Don Michael Feeney Jr. · December 12, 2026 · Preprint**

**DOI:** [10.5281/zenodo.25114601](https://doi.org/10.5281/zenodo.25114601)

Paper II presents the integrated computational methodology and scientific findings of the Phase 7A–7F research program. It connects residual trust-domain cuts, adaptive compromise, and settlement-conditioned asset exposure to examine when structural, temporal, and asset-weighted resilience assessments disagree. The manuscript cites [Cryptographic Resilience Validation v1.0.0](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.0.0) as its reproducible computational reference. Results remain conditional on declared synthetic inventories and abstract transition models; operational security and independent external replication remain unestablished.

The manuscript is licensed under CC BY 4.0. Its DOI identifies the preprint, not the MIT-licensed validation software.

### Paper I — Scientific foundations

Companion research to the frozen Version 5 manuscript:

*Cryptographic Failure Resilience and Minimum Trust-Domain Cut Analysis for Post-Quantum Hybrid Bitcoin Wallet Governance*, Appendices B–D.

**Manuscript DOI:** [10.5281/zenodo.25109083](https://doi.org/10.5281/zenodo.25109083)

| Research strand | Computational focus |
| --- | --- |
| Appendix B — structural and temporal resilience | Exact dependency cuts, residual resilience, availability and state-augmented migration |
| Appendix C — adversarial extensions | Byzantine checkpoint restoration, adaptive failure trajectories, typed roots, open-world uncertainty and persistent containment |
| Appendix D — dual-boundary architecture | Authorization-path completeness, architectural ablation, asset-weighted exposure and conjunctive acceptance |

The separate [AILEE Trust Layer v10.8.0 software release](https://github.com/dfeen87/AILEE-Trust-Layer/releases/tag/v10.8.0) is referenced by [DOI 10.5281/zenodo.25015276](https://doi.org/10.5281/zenodo.25015276). This is the **software DOI**, distinct from the [Version 5 manuscript DOI](https://doi.org/10.5281/zenodo.25109083). The research manuscript DOIs—including reserved DOIs pending publication (`10.5281/zenodo.25134613` and `10.5281/zenodo.25250528`)—identify the respective manuscripts, not this companion validation software or any subsequent `v1.7.0` software archival DOI.

The frozen manuscript and archived AILEE v10.8.0 Observed artifacts are not modified by this initiative.

## Phase 19 — Conditional legacy-network continuity qualification (v1.9.0 candidate)

[Phase 19 qualification and replay](experiments/phase19/README.md) ([final qualification report](experiments/phase19/FINAL_QUALIFICATION_REPORT.md)) separates zero-dependency stdlib Appendix A Table 19 bounded checks for *Two-Strand Ledger–Wallet Pairing V4.2* (Track A: `experiments/phase19/phase19_appendix_checks.py`) from the separately implemented supplementary Phase 19A computational campaign (Track B: `experiments/phase19/phase19a/`, with isolated `numpy`, `scipy`, and `networkx` requirements; not an exact reproduction of earlier exploratory Gemini experiments). Track A verifies `81/81` exhaustive unit deadline profiles (`27` feasible, `54` infeasible), `500` weighted interval-cut instances (`0` mismatches), `500` unit release-window instances (`0` mismatches), `500` Theorem A.10 / Eq. A.29 candidates (`164` clipped sufficient-capacity instances, `137` unclipped, `0` EDF-asc/desc violations), `CE1`, `CE2` (`2` exact feasible schedules), empty effective window rejection, and exact rational witnesses (Theorems A.5/A.7, Propositions A.8/A.11, Section A.10). Track B provides `600/600` solver-reported optimal MILP runs under pinned HiGHS (all `600` returned schedules verified feasible, plus `100/100` smaller exact DP-vs-MILP checks), `2,200` runs in a bounded state-based diagnostic model of Theorem A.4's five obligations (distinguishing single-snapshot quorum availability from eventual finalization; exact same-run inclusion–exclusion `573 == 573`, `3` architectural redundancy witnesses, `1` non-adversarial execution witness, and `1` valid `w_max` slack non-necessity counterexample), `1,500` i.i.d. stochastic runs in synthetic statistical clusters (CVaR95, Student-$t$, bootstrap, Welch/permutation, Fisher/Newcombe–Wilson; zero within-cluster correlation), `20/20` regressions, `10/10` mutation witnesses, and `14/14` independent verification checks. This is supplementary Proposed / Modeled qualification, not specification completeness, temporal eventual finalization, formal MILP optimality certificates for $M=10$, Tier E7 Bitcoin Core implementation correspondence, native Layer-1 post-quantum security, or production custody assurance.

## Phase 18 — Comparative structural–temporal simulation (v1.8.0 frozen)

[Phase 18 qualification and replay](experiments/phase18/README.md) archives the v2.0 and v3.0 workbench sources and evidence, 15 synthetic recovery configurations totaling 750,000 seeded trial evaluations, comparative individual/either/joint route cuts, and adversarial settlement and verifier findings. Known defects, including the v3.0 browser parser issue, remain explicitly open. This is supplementary bounded computational evidence, not a claim of formal implementation correspondence, production security, or observed Bitcoin network risk. The Phase 17C baseline remains frozen.

## Phase 17C — SMT verification refinement (frozen v1.7.1 baseline)

The published v1.7.0 research baseline remains immutable. Phase 17C proposes 48 scoped QF_LIA checks (30 retained identifiers and 18 additions), explicit verification classifications and deterministic receipt evidence. See the [SMT audit](experiments/phase17/SMT_VERIFICATION_AUDIT.md). A separate single-intent abstract transition model proposes 17 induction, reachability and mutation obligations ([scope](experiments/phase17/TRANSITION_MODEL_QUALIFICATION.md)). New verdicts remain pending hosted qualification; no implementation-refinement proof is claimed. Historical Phase 17/17B evidence counts below refer to v1.7.0.

## Dual-boundary research model

```mermaid
flowchart TD
    R["Initiating root failures"] --> H["Dependency hypergraph and reduction closure"]
    H --> G["Wallet governance boundary"]
    H --> L["Layer-1 consensus boundary"]
    G --> P["Spend · Rotate · Recover · Migrate · Emergency"]
    L --> S["Applicable on-chain spending policy"]
    P --> W["Weakest modeled authorization path"]
    S --> W
    W --> T["State-augmented migration and recovery"]
    T --> E["J1 · J2 · J3 · Availability"]
    E --> A["D.12 evidence-aware acceptance"]
```

The diagram describes the research model, not an implemented consensus protocol. The combined cut is meaningful only when the included paths describe alternatives leading to the same specified adverse outcome and the modeled path inventory is complete.

### 1. Structural resilience

For a finite inventory of initiating roots, let B(D) denote the components compromised by roots D, including the declared mathematical reduction closure. Each M in the compromise-target family represents a sufficient component compromise set.

```math
\kappa_S(F)=\min\left\lbrace \lvert D'\rvert:\ D'\subseteq\mathcal{R}\setminus F,\ \exists M\in\mathcal{M}_{\mathrm{bad}},\ M\subseteq B(F\cup D')\right\rbrace.
```

The engine evaluates the smallest number of **additional** initiating root failures needed after an assumed failure set F. The units are root counts, not probabilities, monetary attack costs, or estimates of real-world cryptanalytic effort.

Under the finite monotone, unit-cost, unrestricted failure-budget assumptions, for a finite baseline cut k,

$$
\min_{|F|\le b}\kappa_S(F)=\max(0,k-b).
$$

Consequently, a residual target of two under a one-root budget requires a baseline cut of at least three. Restricted, weighted, or dynamically changing failure models require their own analysis.

### 2. Weakest-path resilience

$$
\kappa_S^{\mathrm{total}}(F)=\min_{p\in\mathcal P}\kappa_{S,p}(F).
$$

The modeled path inventory includes nominal spending, policy/key rotation, credential recovery, cryptographic migration, emergency containment/release, and direct Layer-1 execution.

**The strongest spending path cannot compensate for a weaker alternative path to the same adverse outcome.** Off-chain controls cannot independently revoke an exposed credential's consensus-valid on-chain spending authority.

### 3. Temporal and economic exposure

For a fixed migration plan, admissible failure trajectories F(t), stage durations Δt, and resilience target k_target:

| Objective | Meaning | Preferred direction |
| --- | --- | --- |
| J₁ | Minimum residual cut across the transition stages, minimized over admissible adversarial trajectories | Higher |
| J₂ | Cumulative time below the resilience target, maximized over admissible adversarial trajectories | Lower |
| J₃ | Cumulative value of exposed unique UTXOs, weighted by exposure duration and maximized over admissible adversarial trajectories | Lower |

$$
J_3=\max_{F(\cdot)\ \mathrm{admissible}}\sum_t\Delta_t\sum_{u\in U_t}v_u\,\mathbf 1\!\left[\kappa^{\mathrm{total}}_{S,u}(F(t))<k_{\mathrm{target}}\right].
$$

J₁ excludes the initial stage in the transition-stage convention; J₂ and J₃ include the complete evaluation horizon. J₃ is measured in satoshi-hours (or another declared value-time unit). It is **not expected financial loss**. A UTXO is counted once per stage regardless of the number of controlling credentials.

Static, unrestricted adaptive, and constrained adaptive adversaries must be distinguished; they need not produce identical optimal trajectories.

### 4. Byzantine continuity and containment

Under the manuscript's A1–A8 assumptions and feasible read/write quorums, the modeled restoration estimators require different intersection guarantees:

| Estimator | Quorum intersection condition | Minimum feasible N |
| --- | --- | --- |
| Unauthenticated masking | qW + qR ≥ N + 2f + 1 | 4f + 1 |
| Commit-sound authenticated dissemination | qW + qR ≥ N + f + 1 | 3f + 1 |

These are conditional restoration bounds for the specified estimators, not general distributed-protocol liveness guarantees. The latter uses an idealized commit-sound certificate verifier, not actual cryptographic signature verification.

Recovery also depends on epoch advancement, trusted recovery authority, revocation, replacement validity, durable continuity, and residual governance resilience. A modeled release is not sufficient evidence of real-world settlement security.

## What the baseline actually establishes

The following is a **pinned historical execution record**, not a live status badge. GitHub Actions completed successfully for commit [51b9a20](https://github.com/dfeen87/Cryptographic-Resilience-Validation/commit/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc).

| Validation gate | Recorded outcome |
| --- | --- |
| Python regression suite | 16 / 16 passed |
| Original JavaScript safety fixture comparison | 7 / 7 exact topology matches |
| Seeded dual-solver queries | 150 / 150 agreements across 50 generated hypergraphs |
| SMT-LIB v4 queries | 12 / 12 expected SAT/UNSAT outcomes |
| Machine-readable experimental report | Generated successfully |

Environment: Python 3.12 CI configuration, Node.js 22 CI configuration, Z3 4.13.3; seed 20261211. See the [actual CI run and artifacts](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48920473066).

Solver agreement is bounded cross-verification, not a general proof or independent scientific replication. SAT denotes a feasible model or a deliberate counterexample, not necessarily a security failure.

### Preserved negative controls

| Modeled control | Result |
| --- | --- |
| Original JS D6 rotation path | κ = 2: shared mathematical-family dependence |
| Reconstructed D6 rotation path | κ = 2: different administrative-root abstraction |
| Revised D7 topology | κ = 3 baseline; κ ≥ 2 after any one registered initiating root failure |
| D7 with a root spanning all four replicas | κ = 1 |
| D7 with one unknown root covering two replicas | κ = 2 rather than 3 |
| D7 with realistic, unverified evidence configuration | REJECTED |
| D7 with favorable modeled assumptions but incomplete architecture-specific evidence | NOT ESTABLISHED |

D6 and D7 are **not interchangeable**. Numerical equality of cuts does not establish topology equality or an identical failure mechanism. The original JavaScript inputs are preserved separately and checked against the archived source.

### Acceptance is conjunctive

Eq. (D.12) requires all eight predicates, not merely an adequate structural cut.

| Structural | Operational / evidentiary | Temporal / recovery |
| --- | --- | --- |
| StructuralSafe | AvailabilityValid | TemporalSafe |
| UncertaintyBounded | QuorumValid | RecoveryValid |
| | HardwareValid | ExposureBounded |

The acceptance engine distinguishes satisfied, violated, and unknown evidence. A violated required predicate rejects the candidate; unknown required evidence prevents acceptance. Even an accepted modeled configuration would remain conditional on its assumptions.

No architecture-specific temporal, recovery, or exposure result may be borrowed from an unrelated standalone simulation to manufacture acceptance.

## Reproduce the research

Start with the [replication guide](docs/PHASE7F_REPLICATION_GUIDE.md). Use a full Git clone, not a shallow clone or source ZIP: historical replay refers to immutable commits. The recorded reference environment is Python 3.14.6, Node.js 24.3.0 and Z3 4.16.0; routine CI uses Python 3.12 and Node.js 22. The Z3 command-line executable must be installed and available on PATH. Figures additionally require the pinned plotting dependency. See the [environment and provenance record](docs/PHASE7E_PROVENANCE_AND_LIMITATIONS.md) for portability limitations.

```bash
git clone https://github.com/dfeen87/Cryptographic-Resilience-Validation.git
cd Cryptographic-Resilience-Validation

# Check the archived package before generating new files.
python3 -m experiments.phase7f_package verify
python3 -m experiments.phase7e_replay integrity --output-dir reports/phase7e
python3 -m experiments.phase7e_replay quick

# Reproduce historical evidence and the registered scaling campaign.
# Use fresh output directories for each execution.
python3 -m experiments.phase7e_replay replay --output-dir /tmp/crv-replay
python3 -m experiments.phase7e_scale --output-dir /tmp/crv-scaling

# Regenerate figures separately from the frozen archives.
python3 -m pip install -r requirements-figures.txt
python3 -m experiments.phase7e_figures reports/phase7e --output-dir /tmp/crv-figures
python3 -m experiments.phase7f_figures --output-dir /tmp/crv-figures
```

For the original historical baseline, use its [pinned source revision](https://github.com/dfeen87/Cryptographic-Resilience-Validation/commit/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc) in a separate worktree. Its execution record is distinct from the completed six-phase package. Keep the precise revision, environment, command, seeds, bounds and witnesses when reporting a discrepancy.

The [routine validation workflow](.github/workflows/validation.yml) checks regression and archive integrity; the [manual full-reproduction workflow](.github/workflows/reproduction.yml) is provided separately. The latter has not been independently executed as part of the archived campaign.

## Repository organization

```text
Cryptographic-Resilience-Validation/
├── src/crv/                      Installable Python SDK, adapters and contracts
├── examples/                     Read-only and synthetic SDK demonstrations
├── docs/                         Scientific specifications and phase reports
├── experiments/                  Executable experiments, replay and synthesis
├── reports/                      Archived datasets, proofs, figures and manifests
├── verification/                 SMT-LIB models and registered obligations
├── fixtures/                     Frozen historical topology inputs
├── scripts/                      Reproducibility and cross-runtime checks
├── archive/                      Pre-Phase 7A exploratory baseline
│   └── gemini/                   Original supplied artifacts (immutable paths)
├── .github/workflows/             CI and full-reproduction automation
├── appendix_bcd_validation_engine.py  Core engine and stable CLI
├── tests/                        Historical regressions, SDK and live Regtest tests
├── pyproject.toml                Package build and version metadata
├── CHANGELOG.md                  Software release history
├── requirements-figures.txt      Figure rendering dependency
├── CITATION.cff                  Citation metadata
├── LICENSE                       MIT license
└── README.md                     Research entry point
```

| Directory or file | Purpose |
| --- | --- |
| [src/crv](src/crv/) | Typed SDK, packaged JSON contracts, read-only adapters, exposure and evidence assessments |
| [examples](examples/) | Executable synthetic examples and explicit read-only usage |
| [docs](docs/) | Mathematical specifications, frozen protocols, findings and limitations |
| [experiments](experiments/) | Registered experiment runners, independent computational references, replay and evidence packaging |
| [reports](reports/) | Raw synthetic datasets, solver outcomes, counterexamples, figures and provenance |
| [verification](verification/) | Formal verification models and obligation registries |
| [fixtures](fixtures/) | Historical model inputs |
| [scripts](scripts/) | Historical fixture comparison and audit tools |
| [Pre-Phase 7A exploratory baseline](archive/README.md) | Original supplied simulator and candidate artifacts, retained for provenance rather than treated as corrected reference code |
| [Validation engine](appendix_bcd_validation_engine.py) | Corrected core engine and established root-level import entry point |
| [tests](tests/) | Original regression modules, preserved byte for byte; additional SDK and live Regtest suites |
| [Artifact index](reports/phase7f/artifact_index.json) | File-level integrity inventory for the delivered package |

The regression modules are organized in [tests/](tests/README.md). Their historical bytes and original path identities are preserved through the relocation receipt and a temporary compatibility workspace. Use the documented quick/integrity commands rather than direct unittest discovery. The validation engine and original archive paths remain stable for their established imports and provenance.

## Research initiative status

| Phase | Research objective | Status |
| --- | --- | --- |
| Foundation | Preserve inputs, establish executable models and CI | Historical baseline completed |
| 7A | Adversarial manuscript-to-code conformance audit | Completed within modeled scope |
| 7B | Mathematical audit and comparative validation | Completed within modeled scope |
| 7C | Confirmatory statistical experiments and sensitivity analysis | Completed within modeled scope |
| 7D | Formal state-transition verification and counterexamples | Completed within modeled scope |
| 7E | Computational scaling and historical replay | Completed within declared limits |
| 7F | Scientific consolidation and replication package | Completed within declared limits |
| 8A–8D | Installable mathematical, observation, exposure and evidence-conditioned assessment SDK | Published v1.1.0; verified within declared scope |
| 8E | Migration accounting, goal-aware strategy frontiers, adversarial sensitivity | Published v1.2.0; verified within declared scope |
| 8F | Integrated, randomized, reference and scaling qualification | Completed at pinned development baseline |
| 9 | CSTRAT, conditional principles, Lean and scientific audit | Published v1.3.0; written proofs and scoped kernel checks |
| 10 | Evidence appraisal, protocol and implementation correspondence, controlled operational validation | Historical v1.4.1 integration record; see the pinned qualification evidence |
| 11–16B | Distributed quantum-threat containment, proactive/reactive maintenance bounds, Bitcoin PQ companion | Published v1.5.0 & v1.6.0 (`companions/btc_pq_containment` `0.1.0`); frozen baseline verified |
| 17 / 17B | Complementary authorization architecture audit, formal boundaries, and release-candidate hardening | Published v1.7.0 (`34` Lean, `30` Z3, `20` scenarios, `5` Regtest checks); conditional findings verified; hardware NV-counter persistence & mainnet consensus open |
| Future research | Hardware NV-counter attestation, STARK multi-lane PQ witness aggregation, Bitcoin consensus soft forks (`BIP-360`/`OP_CAT`/`OP_VAULT`), Lean-to-C++ extraction | Open obligations |
| Operational assurance | Physical independence, authenticated evidence truth, deployment security and verified recovery | Not established |

The merged Phase 7A–7F research package is documented in the [final validation report](docs/PHASE7F_FINAL_VALIDATION_REPORT.md). The report records the original Phase 7F snapshot; subsequent metadata reconciliation is reflected in the current artifact index. Independent external replication, production assurance and manuscript hypotheses H01–H06 remain unestablished.

## Evidence policy and collaboration

Use three distinct evidence classes:

- **Observed:** archived measurements or execution traces, with their exact environment and scope. Recorded CI executions are observed; its simulated security outcomes remain modeled.
- **Modeled:** conditional mathematical or computational results under explicit assumptions.
- **Proposed:** architectural designs, experimental hypotheses, and unimplemented verification obligations.

Independent criticism, counterexamples, reproducibility reports and negative results are welcome. A useful contribution identifies the exact model, assumption set, minimal counterexample, affected manuscript reference, executable regression and remaining uncertainty. Do not suppress counterexamples, weaken assertions to pass CI, or treat a hypothetical post-quantum script as deployed Bitcoin functionality.

See the [validation limitations](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc/docs/VALIDATION_SCOPE.md) before interpreting any result.

## Prospective research — complementary authorization architectures

**Architectural hypothesis evaluated in Phase 17/17B (conditional results verified; forthcoming manuscript DOI [10.5281/zenodo.25250528](https://doi.org/10.5281/zenodo.25250528) reserved pending publication).** Inspired by CRISPR-associated molecular recognition and complementary DNA strands, this direction investigates whether a formally coupled internal ledger (Strand A) and independently rooted wallet execution committee (Strand B) can contain the consequences of classical signature failure ($Q$) through canonical intent pairing, contextual freshness, and selective credential replacement. The biological analogy is strictly conceptual (biological mismatch tolerance does not apply); the actual security obligations are cryptographic, mathematical, physical, and protocol-level.

<p align="center">
  <img src="docs/figures/complementary-authorization-architecture.png" width="720" alt="CRISPR-inspired complementary ledger-wallet authorization research proposition, mathematical invariants and independent Bitcoin settlement">
</p>

*AI-assisted conceptual illustration of the proposed architecture. Its containment outcomes and end-to-end implication are research objectives or conditional model results, not established guarantees. In particular, the external freshness mechanism and root independence require verification, and a surviving classical settlement route remains a bypass. See also the [scope-qualified vector diagram](docs/figures/complementary-authorization-architecture.svg).*

**Figure interpretation and notation.** The following qualifications govern the illustrative labels above:

**Residual containment (Theorem 2):** For a fixed failure profile $Q$, the declared mobile-acquisition constraints, a nonempty family of unauthorized spend probes $j$, and an observation-consistent model, universal containment at persistent budget $b$ requires the following condition:

$$
\min_j \rho_Q(\{j\}) > b.
$$

<br>

The companion route benchmark sets $b=0$ and mobile acquisition capacities to zero. The positive-cut label in the poster refers to the minimum over unauthorized probes, each evaluated across its admissible accepted histories and routes, not a separate per-route security guarantee. If the observation model is inconsistent at the declared budget, no favorable containment verdict follows.

- **Exposure denominators:** The poster's 100% exposed-key UTXO label refers to the modeled opportunity for that individual output or its normalized exposed-key cohort. The companion's 34% figure uses the assumed exposed-key cohort weight relative to the modeled aggregate supply (with 66% hash-hidden); it is not a fresh network-wide census, probability of theft, or realized loss.
- **Spend-window qualification:** Hash-hidden classical outputs in the companion's model have a positive cut at rest, but the cut becomes zero once a spend reveals the necessary public key and a consensus-accepted classical-only authorization route remains available under $Q$. This is a conditional opportunity, not a claim of inevitable mempool theft. Transaction-bound residual protection at settlement is an open construction and correspondence question, including under existing Script rules.
- **Lifecycle notation:** The poster uses the watermark symbol to denote external freshness state; in the proposed written model, use $\omega_t$ for that watermark to avoid collision with the maintenance-start notation. Require a nondecreasing watermark, strictly advanced when the freshness protocol requires it. Selective replacement is a lifecycle operation, not an additional transaction-time predicate; its relevant authorization check is $\neg R(x,t,s)$, meaning the credential is not revoked in the applicable state. The formal lifecycle and its enforcement remain verification obligations.

Strand A records transaction intent, policy, inventory, external freshness state and discrepancies. Strand B verifies that intent and enforces distributed authorization using separately evidenced trust domains, versioned credentials and selective renewal. Both must be necessary and non-bypassable at the Type 1 initiation boundary. Under Theorem 1, persistent root independence must be supported by architectural evidence: the proposed design requires disjoint relevant persistent root domains for the ledger/audit and wallet authorization strands if their compromise costs are to be counted independently. Shared firmware, provisioning, administrative or recovery roots must be modeled once through their joint incidence. Disjoint roots alone do not establish a positive containment cut or additive compromise costs; enforcement, route coverage and the remaining modeled assumptions must also hold. Bitcoin consensus remains an independent Type 2 settlement verifier: if a classical-break spend is still accepted, the off-chain pairing cannot prevent it. Observation and reconciliation may expose unauthorized settlement, subject to complete observation, sound intent matching and bounded latency; value conservation alone does not establish authorization provenance.

The proposed end-to-end property is:

$$
V_2(T,s)=1 \;\Longrightarrow\; V_1(x_T,t,s)=1
$$

<br>

This implication is a **sharp conditional boundary established in Phase 17/17B** ([COMPLEMENTARY_AUTHORIZATION_ARCHITECTURE.md](experiments/phase17/COMPLEMENTARY_AUTHORIZATION_ARCHITECTURE.md), [PHASE17B_CORRECTIVE_AUDIT.md](experiments/phase17/PHASE17B_CORRECTIVE_AUDIT.md), [FINAL_SCIENTIFIC_QUALIFICATION.md](experiments/phase17/FINAL_SCIENTIFIC_QUALIFICATION.md), [PROVENANCE_RECORD.md](experiments/phase17/PROVENANCE_RECORD.md)):
- **What Phase 17/17B establishes conditionally (`34` Lean 4.19.0 declarations, `30` Z3 4.16.0 checks, `20` scenarios, `5` Bitcoin Core `30.2.0` Regtest tests):** Off-chain Type 1 pairing (`B`) and classical/Taproot key-path spending routes (`CE-01`/`CE-02`/`CE-12`, Regtest `R1`–`R3`) fail under $Q$. Unavoidable conjunctive PQ+hybrid checking over all inputs (`C1` Python reference model) bound to canonical `SIGHASH_ALL` commitments under closure-disjoint roots ($\mathrm{cl}(\mathcal R_A)\cap \mathrm{cl}(\mathcal R_B)=\varnothing$) proves **initiation-time correspondence**, while **settlement-time revocation** requires either two-stage relative-timelock vaults with destination-pinned PQ clawback (`C2_vault`, pre-delay only; Regtest `R4`) or consensus-stateful accumulators (`C2_stateful`), plus emergency recovery governed as a separate transition ($\mathrm{Authorized}_1 = V_1^{\text{normal}} \lor V_1^{\text{recovery}}$), non-downgrade heterogeneous policy transitions, chain-anchored watermarks, and all-input validation (`R5`).
- **What remains open and unestablished:** Reference verifiers `C1`/`C2` are executable Python research models rather than deployed Bitcoin Core consensus rules (mainnet Bitcoin lacks `BIP-360` P2MR, `OP_CAT` `BIP-347`, `SHRINCS`, and `OP_VAULT` `BIP-345`); physical root independence (`CSTDAF` $E$) and hardware enclave attestation remain open; software WOTS WAL files (`WotsPersistenceWAL`) prevent application-level reuse across restarts/crashes but do not defend against external storage/VM snapshot rollback without monotonic hardware NV-counters; multi-lane PQ witness aggregation economics (`STARK`/batching) and Lean-to-C++ Script extraction remain open; and no retroactive protection of existing vulnerable UTXOs is asserted.

The mathematical baseline is the [frozen theoretical verification suite](https://github.com/dfeen87/Cryptographic-Resilience-Validation/tree/3f6caa8919ac279f8e5f0733fb69470b24ea9e86) and the [Bitcoin post-quantum containment companion, v1.6.0](https://github.com/dfeen87/Cryptographic-Resilience-Validation/tree/909dcffaea4825c808e0c4f2bfb61570a504323f/companions/btc_pq_containment). The poster diagram illustrates the original conceptual design prior to the [Phase 17 corrected specification](experiments/phase17/COMPLEMENTARY_AUTHORIZATION_ARCHITECTURE.md#6-corrected-architectural-specification-poster-revision-guide), not a deployment guarantee. Independent criticism and counterexamples remain welcome.

## Acknowledgments

The author expresses sincere gratitude to the people behind OpenAI's ChatGPT and Google's Gemini. ChatGPT served as an intellectual sounding board for conceptual exploration, critical examination of assumptions, mathematical refinement, and scientific communication. Gemini assisted in translating theoretical concepts into executable computational models and reproducible software.

These technologies have enabled an independent researcher to investigate complex scientific questions, challenge his own reasoning, and turn mathematical ideas into auditable computational research. The author recognizes the ingenuity and dedication of the people who develop them and the possibilities they create for human curiosity and scientific discovery.

This acknowledgment recognizes AI-assisted research tools, not institutional collaboration, endorsement, or independent validation. The author retains full responsibility for the research, evidence, conclusions, and limitations.

## Citation and license

**Research initiative:** Don Michael Feeney Jr., *Cryptographic Resilience Validation*, 2026.

**Foundational manuscript:** Feeney Jr., D. M. (2026). *Cryptographic Failure Resilience and Minimum Trust-Domain Cut Analysis for Post-Quantum Hybrid Bitcoin Wallet Governance*. Version 5. Zenodo. [https://doi.org/10.5281/zenodo.25109083](https://doi.org/10.5281/zenodo.25109083).

**Companion preprint:** Feeney Jr., D. M. (2026). *Beyond Cryptographic Diversity: Structural Cuts, Adaptive Compromise, and Settlement Exposure in Cryptographic Authorization*. Zenodo. [https://doi.org/10.5281/zenodo.25114601](https://doi.org/10.5281/zenodo.25114601).

**Frozen computational artifacts:** Feeney Jr., D. M. (2026). *Cryptographic Resilience Validation* (Version 1.0.0) [Computer software]. GitHub. [v1.0.0 release](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.0.0).

**Mathematical manuscript (DOI reserved; publication not yet confirmed):** Feeney Jr., D. M. (2026). *Structural and Temporal Resilience in Cryptographic Migration — Residual Cuts, Asset Exposure, and Conditional Correctness*. Zenodo. [https://doi.org/10.5281/zenodo.25134613](https://doi.org/10.5281/zenodo.25134613).

**Complementary authorization manuscript (DOI reserved; publication not yet confirmed):** Feeney Jr., D. M. (2026). *Complementary Authorization Architecture for Bitcoin: Mathematical Audit, Formal Verification, and Protocol-Level Investigation* (forthcoming manuscript accompanying Phase 17/17B). Zenodo. [https://doi.org/10.5281/zenodo.25250528](https://doi.org/10.5281/zenodo.25250528).

**Assessment SDK:** Feeney Jr., D. M. (2026). *Cryptographic Resilience Validation* (Version 1.3.0) [Computer software]. GitHub. [v1.3.0 release](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.3.0). The frozen v1.7.1 baseline is commit `d339002fced187a5980116421450bad8b8cf4e3b`, and the frozen v1.8.0 baseline is commit `8b7f4fc9c41287136bc9679c8bfe0b3b0cfeaa12`; v1.9.0 is a candidate, not a published release. See [CITATION.cff](CITATION.cff) and cite the exact commit or verified archived version used. All manuscript DOIs—including author-reserved DOIs pending publication (`10.5281/zenodo.25134613` and `10.5281/zenodo.25250528`)—identify their respective research manuscripts, not the SDK and not any subsequent `v1.7.0` software archival DOI.

The software is provided under the [MIT License](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/main/LICENSE). It is supplied without warranty and is not suitable for production asset custody.

---

<div align="center">

**Measure the Dependencies. Model the Adversary. Quantify the Exposure.**

**Design Top-Down. Verify Bottom-Up. Iterate Across.**

*Preserve the evidence. Challenge the assumptions. Verify the mathematics.*

</div>
