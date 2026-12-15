# Phase 17C — SMT verification refinement (v1.7.1 candidate)

**Frozen published baseline:** [v1.7.0](https://github.com/dfeen87/Cryptographic-Resilience-Validation/tree/v1.7.0) (`71b2375b8c65eeff136626c520d4b7cbce11fe65`).  
**Working parent:** `2d040e6819eb3a57177eda6ca0787bb18b4c3545`.  
**Forthcoming manuscript DOI:** [10.5281/zenodo.25250528](https://doi.org/10.5281/zenodo.25250528) (author-reserved, publication not confirmed).

## Corrective scope

All 30 baseline identifiers and verdict expectations are retained in order; 18 new obligations follow them. Each query declares only its own symbols in its push/pop frame. The [machine-readable classification manifest](../../verification/phase17/obligation_manifest.json) is validated against EXPECTED. The new checks are proposed until hosted pinned-solver execution completes.

| Baseline obligation | Correction |
| --- | --- |
| 3 | Nominal disjointness derives from explicit direct incidence; shared infrastructure enters both transitive hits. |
| 11 | Remove duplicate assertion; bind revocation time to settlement. |
| 12, 14, 15 | Share one explicit event-time vault abstraction and acceptance predicate; bind late/pre-delay revocation to the event. Pre-delay timely clawback is a liveness assumption. |
| 24 | Derive verification from issuance, epoch and slot bounds; append alignment protection and a positive witness. |
| 26 | Derive combined-route unit-cost cut from four normal roots and one recovery root; append lower bounds and positive normal-route witness. |
| 29–30 | Remove dead anchor declaration; constrain chain height and authenticated freshness; append positive witness. |
| 6 | Append symbolic constructive sufficiency and a nonempty Byzantine regime. |

The remaining baseline keys are unchanged in meaning. New keys appear in the manifest in execution order. This is a one-to-one baseline identity mapping, not a renaming.

For c = g + P, the original necessary-direction query is supplemented by q = n − c − f under 3c + 2f < n, testing the negation of all three quorum inequalities in QF_LIA. An additional SAT witness requires nonzero compromise and failure budgets.

## Receipt policy

Schema 2 separates canonical evidence from actual invocation metadata. The logical artifact identifier, normalized successful verdict transcript, exact solver version number, source and manifest hashes are canonical. The actual executable, argument vector, paths, full version string and raw log hashes are execution metadata. A local override is explicit and non-release-compatible; a matching version is not trusted hosted provenance. No receipt self-certifies release authority. Consumers of the former top-level receipt fields retain compatibility aliases; their command field is canonical, not actual argv. The evidence hash covers only canonical_evidence.

## Scientific limitations and pending obligations

These are static QF_LIA obligations, separate from the scoped transition model and not a verified implementation. Boolean specification checks are classified as such. Unit-cost incidence assumptions are not evidence of physical independence; timely clawback is not guaranteed by the model. A separate [transition model](TRANSITION_MODEL_QUALIFICATION.md) adds 17 proposed checks of independent transition definitions, base/step induction, bounded fixed traces and guard mutations. Full adversarial histories, separate strand issuance transitions and implementation refinement remain open.

The previous Phase 17B ledgers, Lean declarations and Regtest experiments are historical evidence; this patch does not change their underlying code or findings. Pinned Z3 4.16.0 CI, generator parity, receipt regression tests, SDK installation and integrity checks must pass before release. No new verified counts are asserted here.
