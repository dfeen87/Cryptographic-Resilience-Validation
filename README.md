<div align="center">

# Cryptographic Resilience Validation

### Beyond cryptographic diversity: structural, temporal, and end-to-end security

**An open-source computational research initiative for the future of digital trust**

*Research focus: structural, temporal and economic resilience of cryptographic authorization, with post-quantum Bitcoin wallet governance as the primary modeled application.*

**Python · Dependency hypergraphs · Exact combinatorial optimization · Byzantine quorums · SMT-LIB / Z3**

[![Paper I DOI](https://img.shields.io/badge/Paper_I_DOI-10.5281%2Fzenodo.25109083-0b7285?style=flat-square&logo=zenodo&logoColor=white)](https://doi.org/10.5281/zenodo.25109083)
[![Paper II DOI](https://img.shields.io/badge/Paper_II_DOI-10.5281%2Fzenodo.25114601-0b7285?style=flat-square&logo=zenodo&logoColor=white)](https://doi.org/10.5281/zenodo.25114601)
[![Research status: Proposed / Modeled](https://img.shields.io/badge/Research-Proposed%20%2F%20Modeled-64748b?style=flat-square)](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/1)
[![License: MIT](https://img.shields.io/badge/License-MIT-2563eb?style=flat-square)](LICENSE)

[![Python CI 3.12](https://img.shields.io/badge/Python_CI-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](#reproduce-the-research)
[![Formal verification: SMT-LIB / Z3](https://img.shields.io/badge/Formal_Verification-SMT--LIB%20%2F%20Z3-5b4b8a?style=flat-square)](#what-the-baseline-actually-establishes)
[![Merged research snapshot: CI passed](https://img.shields.io/badge/Merged_Research_Snapshot-CI_passed-22863a?style=flat-square&logo=githubactions&logoColor=white)](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48933904025)

[Scientific findings](docs/PHASE7F_SCIENTIFIC_CONSOLIDATION.md) · [Replication guide](docs/PHASE7F_REPLICATION_GUIDE.md) · [Evidence registry](reports/phase7f/evidence_registry.json) · [Limitations](docs/PHASE7F_RESEARCH_LIMITATIONS.md) · [Citation](CITATION.cff)

*Don Michael Feeney Jr. · Member of Information Physics Institute*

</div>

> **Research status — Proposed / Modeled.** This is a completed six-phase computational research package for independent scrutiny, not a production wallet, cryptographic implementation, or security certification. Physical trust-domain independence and operational deployment resilience remain unestablished. Native post-quantum Layer-1 enforcement is hypothetical. Do not use this software to authorize or safeguard real assets.

---

## Python SDK — v1.1.0

The [v1.0.0 release](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.0.0)
is the frozen scientific reference cited by Paper II. The v1.1.0 SDK
source incorporates Phases 8A–8D for local assessment of declared authorization,
migration and dependency evidence models. See the [v1.1.0 release notes](CHANGELOG.md)
and [verified Phase 8D results](docs/PHASE8D_RESULTS.md). Publication requires
an explicit release tag; package metadata alone is not evidence of publication.

Install from this checkout with `python -m pip install .`. See the
[SDK guide](docs/PHASE8A_SDK.md), [synthetic examples](examples), and
[Phase 8A implementation record](docs/PHASE8A_IMPLEMENTATION.md). The
Phase 7 reproduction instructions below still use a full checkout.

Phase 8B develops a read-only wallet observation adapter for isolated Bitcoin
Core 30.2 Regtest. It records partial, cross-checked wallet observations
and links them to separately declared models. See the
[adapter guide](docs/PHASE8B_BITCOIN_CORE_ADAPTER.md) and
[implementation record](docs/PHASE8B_IMPLEMENTATION.md).

Phase 8C develops a per-UTXO exposure inventory for the isolated Regtest
profile. It verifies supported script commitments, distinguishes local and
public disclosure evidence, and reconciles observed satoshis under a declared
threat model. See the [exposure guide](docs/PHASE8C_UTXO_EXPOSURE_INVENTORY.md)
and [implementation record](docs/PHASE8C_IMPLEMENTATION.md).

Phase 8C.1 adds an explicit authorized watch-only mainnet profile and a separate
archival mainnet census. Conditional cryptographic exposure and observable
next-block eligibility are measured independently. See the
[empirical protocol](docs/PHASE8C1_EMPIRICAL_PROTOCOL.md) and
[eligibility specification](docs/PHASE8C1_CONSENSUS_ELIGIBILITY.md).

Phase 8D adds versioned architecture and dependency evidence, local bounded
content checks, and explicit finite completion families with independently
checked small-model cuts. Governance, observed settlement and operational
assurance remain distinct. See the [evidence guide](docs/PHASE8D_DEPENDENCY_EVIDENCE.md),
[completion semantics](docs/PHASE8D_MODEL_COMPLETIONS.md),
[controlled validation protocol](docs/PHASE8D_VALIDATION.md), and
[implementation record](docs/PHASE8D_IMPLEMENTATION.md). Run
`python examples/dependency_evidence.py` after SDK installation to compute
the eight synthetic architecture experiments; the live Regtest workflow
compares two declared custody models over the same observed output.
These are conditional modeled assessments, not deployment certifications.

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

The separate [AILEE Trust Layer v10.8.0 software release](https://github.com/dfeen87/AILEE-Trust-Layer/releases/tag/v10.8.0) is referenced by [DOI 10.5281/zenodo.25015276](https://doi.org/10.5281/zenodo.25015276). This is the **software DOI**, distinct from the [Version 5 manuscript DOI](https://doi.org/10.5281/zenodo.25109083). Neither of these DOIs, nor the Paper II DOI, identifies this companion validation repository.

The frozen manuscript and archived AILEE v10.8.0 Observed artifacts are not modified by this initiative.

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
├── tests/                        Regression modules and relocation receipt
├── requirements-figures.txt      Figure rendering dependency
├── CITATION.cff                  Citation metadata
├── LICENSE                       MIT license
└── README.md                     Research entry point
```

| Directory or file | Purpose |
| --- | --- |
| [docs](docs/) | Mathematical specifications, frozen protocols, findings and limitations |
| [experiments](experiments/) | Registered experiment runners, independent computational references, replay and evidence packaging |
| [reports](reports/) | Raw synthetic datasets, solver outcomes, counterexamples, figures and provenance |
| [verification](verification/) | Formal verification models and obligation registries |
| [fixtures](fixtures/) | Historical model inputs |
| [scripts](scripts/) | Historical fixture comparison and audit tools |
| [Pre-Phase 7A exploratory baseline](archive/README.md) | Original supplied simulator and candidate artifacts, retained for provenance rather than treated as corrected reference code |
| [Validation engine](appendix_bcd_validation_engine.py) | Corrected core engine and established root-level import entry point |
| [tests](tests/) | Original regression modules, preserved byte for byte; see the test guide for the compatibility runner |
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
| Operational assurance | Physical independence, real certificates, attestation and live cross-runtime verification | Not established |

The merged Phase 7A–7F research package is documented in the [final validation report](docs/PHASE7F_FINAL_VALIDATION_REPORT.md). The report records the original Phase 7F snapshot; subsequent metadata reconciliation is reflected in the current artifact index. Independent external replication, production assurance and manuscript hypotheses H01–H06 remain unestablished.

## Evidence policy and collaboration

Use three distinct evidence classes:

- **Observed:** archived measurements or execution traces, with their exact environment and scope. Recorded CI executions are observed; its simulated security outcomes remain modeled.
- **Modeled:** conditional mathematical or computational results under explicit assumptions.
- **Proposed:** architectural designs, experimental hypotheses, and unimplemented verification obligations.

Independent criticism, counterexamples, reproducibility reports and negative results are welcome. A useful contribution identifies the exact model, assumption set, minimal counterexample, affected manuscript reference, executable regression and remaining uncertainty. Do not suppress counterexamples, weaken assertions to pass CI, or treat a hypothetical post-quantum script as deployed Bitcoin functionality.

See the [validation limitations](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc/docs/VALIDATION_SCOPE.md) before interpreting any result.

## Acknowledgments

The author expresses sincere gratitude to the people behind OpenAI's ChatGPT and Google's Gemini. ChatGPT served as an intellectual sounding board for conceptual exploration, critical examination of assumptions, mathematical refinement, and scientific communication. Gemini assisted in translating theoretical concepts into executable computational models and reproducible software. Microsoft Copilot assisted with manuscript formatting and editorial clarity.

These technologies have enabled an independent researcher to investigate complex scientific questions, challenge his own reasoning, and turn mathematical ideas into auditable computational research. The author recognizes the ingenuity and dedication of the people who develop them and the possibilities they create for human curiosity and scientific discovery.

This acknowledgment recognizes AI-assisted research tools, not institutional collaboration, endorsement, or independent validation. The author retains full responsibility for the research, evidence, conclusions, and limitations.

## Citation and license

**Research initiative:** Don Michael Feeney Jr., *Cryptographic Resilience Validation*, 2026.

**Foundational manuscript:** Feeney Jr., D. M. (2026). *Cryptographic Failure Resilience and Minimum Trust-Domain Cut Analysis for Post-Quantum Hybrid Bitcoin Wallet Governance*. Version 5. Zenodo. [https://doi.org/10.5281/zenodo.25109083](https://doi.org/10.5281/zenodo.25109083).

**Companion preprint:** Feeney Jr., D. M. (2026). *Beyond Cryptographic Diversity: Structural Cuts, Adaptive Compromise, and Settlement Exposure in Cryptographic Authorization*. Zenodo. [https://doi.org/10.5281/zenodo.25114601](https://doi.org/10.5281/zenodo.25114601).

**Computational artifacts:** Feeney Jr., D. M. (2026). *Cryptographic Resilience Validation* (Version 1.0.0) [Computer software]. GitHub. [v1.0.0 release](https://github.com/dfeen87/Cryptographic-Resilience-Validation/releases/tag/v1.0.0). See [CITATION.cff](CITATION.cff) and cite the exact commit or verified archived version used. No software DOI has been verified for this repository.

The software is provided under the [MIT License](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/main/LICENSE). It is supplied without warranty and is not suitable for production asset custody.

---

<div align="center">

**Measure the Dependencies. Model the Adversary. Quantify the Exposure.**

**Design Top-Down. Verify Bottom-Up. Iterate Across.**

*Preserve the evidence. Challenge the assumptions. Verify the mathematics.*

</div>
