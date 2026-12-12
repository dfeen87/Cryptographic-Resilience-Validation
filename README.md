<div align="center">

# Cryptographic Resilience Validation

### Beyond cryptographic diversity: structural, temporal, and end-to-end security

**A computational and formal research initiative for post-quantum hybrid Bitcoin wallet governance**

**Python · Dependency hypergraphs · Exact combinatorial optimization · Byzantine quorums · SMT-LIB / Z3**

[![Manuscript DOI](https://img.shields.io/badge/Manuscript_DOI-10.5281%2Fzenodo.25109083-0b7285?style=flat-square&logo=zenodo&logoColor=white)](https://doi.org/10.5281/zenodo.25109083)
[![Research status: Proposed / Modeled](https://img.shields.io/badge/Research-Proposed%20%2F%20Modeled-64748b?style=flat-square)](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/1)
[![License: MIT](https://img.shields.io/badge/License-MIT-2563eb?style=flat-square)](LICENSE)

[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)](#reproduce-the-research)
[![Formal verification: SMT-LIB / Z3](https://img.shields.io/badge/Formal_Verification-SMT--LIB%20%2F%20Z3-5b4b8a?style=flat-square)](#what-the-baseline-actually-establishes)
[![Verified baseline: CI passed](https://img.shields.io/badge/Pinned_Baseline-CI_passed-22863a?style=flat-square&logo=githubactions&logoColor=white)](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48920473066)

[Research candidate](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/1) · [Verified baseline](https://github.com/dfeen87/Cryptographic-Resilience-Validation/commit/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc) · [Validation results](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48920473066) · [Research limitations](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc/docs/VALIDATION_SCOPE.md)

*Don Michael Feeney Jr. · Member of Information Physics Institute*

</div>

> **Research status — Proposed / Modeled.** This is a prospective computational validation initiative, not a production wallet, cryptographic implementation, or security certification. Physical trust-domain independence and operational deployment resilience remain unestablished. Native post-quantum Layer-1 enforcement is hypothetical. Do not use this software to authorize or safeguard real assets.

---

## The research question

**How many distinct initiating trust-domain failures are sufficient to defeat an authorization system, and how does that resilience change during recovery, cryptographic migration, and settlement?**

Combining classical and post-quantum signatures can provide cryptographic diversity. It does not, by itself, establish structural independence. A shared host, administrative authority, software supply chain, attestation authority, or weaker recovery path can dominate the security of an otherwise redundant design.

This repository investigates these dependencies explicitly. It treats wallet governance and blockchain consensus as separate enforcement boundaries, evaluates the weakest modeled authorization path, and measures exposure throughout a migration rather than only at its destination.

The scientific objective is **falsification and reproducibility**, not confirmation of a preferred architecture.

## Scientific foundations

Companion research to the frozen Version 5 manuscript:

*Cryptographic Failure Resilience and Minimum Trust-Domain Cut Analysis for Post-Quantum Hybrid Bitcoin Wallet Governance*, Appendices B–D.

**Manuscript DOI:** [10.5281/zenodo.25109083](https://doi.org/10.5281/zenodo.25109083)

| Research strand | Computational focus |
| --- | --- |
| Appendix B — structural and temporal resilience | Exact dependency cuts, residual resilience, availability and state-augmented migration |
| Appendix C — adversarial extensions | Byzantine checkpoint restoration, adaptive failure trajectories, typed roots, open-world uncertainty and persistent containment |
| Appendix D — dual-boundary architecture | Authorization-path completeness, architectural ablation, asset-weighted exposure and conjunctive acceptance |

The separate [AILEE Trust Layer v10.8.0 software release](https://github.com/dfeen87/AILEE-Trust-Layer/releases/tag/v10.8.0) is referenced by [DOI 10.5281/zenodo.25015276](https://doi.org/10.5281/zenodo.25015276). This is the **software DOI**, distinct from the [Version 5 manuscript DOI](https://doi.org/10.5281/zenodo.25109083). Neither DOI identifies this companion validation repository.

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

$$
\kappa_S(F)=\min\left\{|D'|:\ D'\subseteq\mathcal R\setminus F,\ \exists M\in\mathcal M_{\mathrm{bad}},\ M\subseteq B(F\cup D')\right\}.
$$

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

**The full six-phase research candidate is developed in [PR #1](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/1).** For the complete campaign, follow the [replication guide](docs/PHASE7F_REPLICATION_GUIDE.md) using the full commit history. The commands below deliberately check out the original verified baseline, not the final research candidate.

Prerequisites: Git, Python 3.9+ (standard library engine), Node.js 22 for the historical fixture check, and the Z3 command-line executable on PATH. If the repository is private, authorized GitHub access is required.

```bash
git clone https://github.com/dfeen87/Cryptographic-Resilience-Validation.git
cd Cryptographic-Resilience-Validation
git checkout 51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc

python3 --version
node --version
z3 --version

python3 -m unittest -v test_appendix_bcd_validation
node scripts/check_original_js_fixtures.cjs
python3 -m unittest -v test_formal_verification

python3 appendix_bcd_validation_engine.py \
  --seed 20261211 \
  --summary-only \
  --json-out validation_report.json
```

The formal suite fails if Z3 is missing. The JSON report contains the source SHA-256, runtime metadata, random-query inputs, raw dependency structures, cut witnesses, stage-level UTXO data, adversarial trajectories, predicate evaluations and outstanding limitations.

Retain the exact input fixtures, commit, seed, environment and output when comparing runs. A generated report is a modeled computational artifact, not evidence of real-world deployment.

## Repository architecture

Paths below refer to the pinned research snapshot; the links remain useful while the draft PR is under review.

| Component | Purpose |
| --- | --- |
| [Validation engine](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc/appendix_bcd_validation_engine.py) | Forward enumeration, dual branch-and-bound, quorum audit, adaptive optimization and report generation |
| [Regression suite](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc/test_appendix_bcd_validation.py) | Mathematical controls, malformed inputs, topology and evidence checks |
| [SMT-LIB v4](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc/verification/phase7_appendix_cd_prospective_v4.smt2) | Abstract formal obligations and mutation controls |
| [Formal test runner](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc/test_formal_verification.py) | Mandatory Z3 outcome verification |
| [Original safety fixtures](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc/fixtures/original_js_safety.json) | Historical D0–D6 input data |
| [JavaScript fixture checker](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc/scripts/check_original_js_fixtures.cjs) | Cross-runtime topology provenance check |
| [Exploratory archive](https://github.com/dfeen87/Cryptographic-Resilience-Validation/tree/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc/archive/gemini) | Preserved supplied source and historical reports; not the corrected reference engine |
| [Validation scope](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc/docs/VALIDATION_SCOPE.md) | Explicit limitations, corrections and research gates |
| [CI workflow](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc/.github/workflows/validation.yml) | Automated reproducibility and formal checks |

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

The Phase 7A–7F research candidate is documented in the [final validation report](docs/PHASE7F_FINAL_VALIDATION_REPORT.md). The report records the original Phase 7F snapshot; subsequent metadata reconciliation is reflected in the current artifact index. Independent external replication, production assurance and manuscript hypotheses H01–H06 remain unestablished.

## Evidence policy and collaboration

Use three distinct evidence classes:

- **Observed:** archived measurements or execution traces, with their exact environment and scope. The CI execution above was observed; its simulated security outcomes remain modeled.
- **Modeled:** conditional mathematical or computational results under explicit assumptions.
- **Proposed:** architectural designs, experimental hypotheses, and unimplemented verification obligations.

Independent criticism, counterexamples, reproducibility reports and negative results are welcome. A useful contribution identifies the exact model, assumption set, minimal counterexample, affected manuscript reference, executable regression and remaining uncertainty. Do not suppress counterexamples, weaken assertions to pass CI, or treat a hypothetical post-quantum script as deployed Bitcoin functionality.

See the [validation limitations](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc/docs/VALIDATION_SCOPE.md) before interpreting any result.

## Citation and license

**Research initiative:** Don Michael Feeney Jr., *Cryptographic Resilience Validation*, 2026.

**Foundational manuscript:** Feeney Jr., D. M. (2026). *Cryptographic Failure Resilience and Minimum Trust-Domain Cut Analysis for Post-Quantum Hybrid Bitcoin Wallet Governance*. Version 5. Zenodo. [https://doi.org/10.5281/zenodo.25109083](https://doi.org/10.5281/zenodo.25109083).

**Computational artifacts:** See [CITATION.cff](CITATION.cff) and cite the exact commit or verified archived version used in an experiment. Do not invent a release DOI; the repository's own DOI is not yet specified.

The software is provided under the [MIT License](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/main/LICENSE). It is supplied without warranty and is not suitable for production asset custody.

---

<div align="center">

**Design Top-Down. Verify Bottom-Up. Iterate Across.**

*Preserve the evidence. Challenge the assumptions. Verify the mathematics.*

</div>
