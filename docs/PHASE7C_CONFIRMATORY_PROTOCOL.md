# Phase 7C confirmatory protocol

**Frozen version 7C.1. Proposed / Modeled.** Design Top-Down. Verify Bottom-Up. Iterate Across.

This protocol extends the Phase 7B baseline at `3264a68e2a2c65c103d0051852895b5f4923e280`. The [machine-readable configuration](../experiments/phase7c_protocol.json) fixes the experimental seeds, limits and analysis before the primary run. The Phase 7B zero J₂ improvement and its separate exploratory control motivate the trajectory questions. Neither contributes observations to the confirmatory sample.

## Populations and design

The primary sample is 32 independent synthetic seed clusters, each keyed by 704101 + 37i for i=0,…,31. Draw domain-specific substreams deterministically from each key. One cluster contains all matched treatments. Seeds are disjoint from Phase 7B. With 32 clusters the worst-case unadjusted 95% normal half-width for a binary cluster proportion is about 0.17. This is a screening design for broad effects and reversals. It has limited resolution for small effects or subgroup inference. There is no sequential sample expansion.

| Population | Matched design |
| --- | --- |
| Structural | In each cluster generate dispersed, grouped and uneven incidence graphs of 8/16, 12/28 and 16/44 components/roots. Vary base density, target count, cardinality, path count and directed mathematical coupling across seeded draws. Keep targets and base graph fixed along each concentration grid. Pair shared infrastructure and administration exposures at 0%, 25%, 50%, 75% and 100% nested blast radius. Compare pure additions with replacement of local dependencies in the affected stratum. Add a separate previously unknown root at 25% scope for sensitivity. |
| Architecture | Generate a new replica, authorization and outage inventory per cluster. Cross five binary planes (quorum, checkpoint continuity, hardware, parser/transport and family diversity) with two direct-settlement predicates. Keep treatment-free incidence and authority inventory common within cluster. The classical branch alternates exposed single-family and two-component classical controls. The alternative branch uses hypothetical multi-family conditions. Compute main effects averaged across backgrounds and Boolean higher-order contrasts separately by direct-settlement assumption. Compute declared outage cuts independently. |
| Trajectories | Pair full and restricted static, mobile, persistent, verified remediation, rate-limited remediation, mathematical irreversibility and mixed models on every schedule. Vary four to six stages, budgets one and two, integer dwell, stage-specific releases and rate caps and mixed persistence. A seed draws rotating and persistent cut patterns and unique output exposures. Compare early/late remediation maps separately where neither family includes the other. Initial compromise is freely chosen within budget. |
| Migration | Pair the same inventory and realized settlement delays across policies and governance orders. Vary four or five outputs, concentrated or flatter value, capacity, fee ceiling, submission eligibility, confirmation lag and horizon. Test smallest/largest first, risk, value per resource, batch and dependency-aware priority with deterministic ID ties. Heuristics observe authorization eligibility and settled history but have no access to future realized delays. The exact offline oracle sees those delays. It searches feasible dated assignments and includes an unsubmitted option. |

Structural responses are baseline and unrestricted budgeted residual cuts, minimum-witness counts and bounds, singleton and residual-target failure indicators, and first observed drops of at least two roots between grid levels. A grid drop is a finite-size sensitivity. Architecture responses are path and composite safety, separate modeled outages, conditional governance gains masked by the settlement path and three or more factor interactions. J₁ excludes the initial stage, while J₂ and J₃ include it. The trajectory optimizer records witnesses for each objective and detects overlap of the entire J₂ and J₃ maximizing families by lexicographically optimizing (J₂,J₃). J₃ uses unique integer satoshi-hours. Migration reports completion, incomplete value, fee and weight, J₁/J₂/J₃, Pareto dominance, and pairs where both policies complete. Pending outputs keep the original script until confirmation. Fees are covered by a separate modeled ledger.

## Confirmatory estimands

Each contrast is treatment minus comparison. Compute all six even if the evidence is unfavorable. Scientifically interesting changes have the direction and magnitude shown. Interpret intervals overlapping the threshold as inconclusive for that magnitude. Evidence entirely on the opposite side of zero challenges the directional hypothesis. Report zero as an outcome.

| ID | Paired response | Direction and magnitude of interest |
| --- | --- | --- |
| S1 | Full-radius infrastructure addition minus no addition, singleton incidence | Increase of at least 0.20 |
| S2 | Full-radius admin replacement minus no replacement, cut | Decrease of at least 0.5 roots |
| A1 | All five planes versus none under the classical branch, composite cut | Improvement at most 0.25 roots |
| T1 | Mobile minus full static, J₂ | Increase of at least 0.5 hours |
| T2 | Mobile minus full static, J₃ as a fraction of total asset-hours | Increase of at least 0.05 |
| M1 | Batch minus largest-first, J₃ as a fraction of initial value × horizon | Increase of at least 0.05 |

Estimate differences from common-input pairs, averaging cells within cluster and weighting independent clusters equally. Report median, min/max, mean, and counts of definite wins/ties/losses and uncertain ordering. Use the same 4,000 seed-cluster bootstrap draws for the two endpoints of a bounded contrast. The lower endpoint of a paired difference is L(treatment)−U(comparison) and the upper is U(treatment)−L(comparison). Use percentile limits on the respective endpoint distributions for a conservative interval envelope. Report ordinary 95% intervals and Bonferroni familywise intervals across the six declared comparisons. Subgroup, prefix sample-size (8/16/32), leave-one-seed-out and alternative time-limit evaluations are descriptive. No significance tests apply to deterministic identities.

## Limits, assumptions and missingness

The cut solver stops after 2,400 examined candidate sets per query, returning a verified upper cut or infinity and the best ruled-out lower cardinality. A witness family size needs a completed optimum-cardinality layer. A predeclared exploratory replay of bounded structural cells raises the cap to 24,000. Time is recorded, while the candidate cap functions as a reproducible timeout. Keep every bounded row in interval-valued summaries. An unavailable endpoint is reported as such and may be excluded only from a metric it cannot bound, with the denominator reported.

Trajectory optimization is exact on the registered finite state spaces. Migration enumerates at most 50,000 assignment leaves per comparison. A stopped exact oracle supplies feasible candidates only and is labeled incomplete. Unfinished schedules retain unresolved assets and J₃ through the horizon. A missing confirmed completion time is never imputed as a completion. Completion-conditioned contrasts require both arms to finish and are reported alongside unconditional comparisons. Preserve all paired cells, invalid-case diagnostics, and negative results. Review monotonicity only for dependency additions with unchanged targets and root costs. Replacements or architectural changes may counteract a strength improvement.

No Phase 7C result measures real-world security probabilities. H01–H06 remain NOT ESTABLISHED wherever the manuscript requires absent empirical evidence. Any further analysis prompted by the primary outcomes requires separate exploratory labeling or a versioned protocol amendment.
