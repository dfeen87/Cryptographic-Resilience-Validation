# Phase 7C statistical robustness results

**Proposed / Modeled.** Thirty-two fresh paired seed clusters, 96 structural inputs, 2,048 factorial cells, 32 trajectory schedules and 64 migration cells. The [frozen protocol](PHASE7C_CONFIRMATORY_PROTOCOL.md) was committed before the primary run. The [scientific findings](PHASE7C_SCIENTIFIC_FINDINGS.md) document interpretation and open obligations.

## Registered contrasts

The table uses treatment minus comparison. Intervals are percentile seed-cluster bootstrap intervals with Bonferroni adjustment across the six registered contrasts. Counts refer to paired cells, while intervals use independent seed clusters. Percentages are changes in synthetic frequencies or normalized exposure fractions.

| ID | Mean difference | Median | Familywise 95% interval | Lower / tied / higher | Interpretation against registered magnitude |
| --- | ---: | ---: | ---: | ---: | --- |
| S1 full-radius infrastructure addition, singleton frequency | +52.08 pp | +100 pp | [+37.50, +67.71] pp | 0 / 46 / 50 | Exceeds +20 pp |
| S2 full-radius administrative replacement, cut | −0.5625 | −1 | [−0.740, −0.396] | 50 / 46 / 0 | Negative direction. Crosses the −0.5 threshold. |
| A1 five planes under classical direct settlement, composite cut | +0.25 | 0 | [+0.063, +0.469] | 0 / 24 / 8 | Crosses the 0.25 upper threshold. |
| T1 mobile versus static, J₂ | +1.719 h | +1 h | [+0.781, +2.938] h | 0 / 15 / 17 | Exceeds +0.5 h |
| T2 mobile versus static, J₃ / value-hours | +14.98 pp | +13.97 pp | [+11.25, +19.16] pp | 0 / 2 / 30 | Exceeds +5 pp |
| M1 batch versus largest-first, J₃ / value-hours | +6.23 pp | +10.09 pp | [+1.68, +9.85] pp | 4 / 8 / 52 | Positive direction. Crosses the +5 pp threshold. |

Intervals are approximate and conditional on the registered generators. They have limited precision at 32 clusters. No inference was applied to exact identities.

## Structural concentration

All 1,536 cut cardinalities were established. In nine cells the optimum cardinality was verified but the complete minimum-witness count was unresolved at the primary candidate limit. Pure additions produced no increases in cut. At 25% radius, administrative replacement decreased the frequency below the one-root-budget residual target from 95.8% to 91.7%. This local improvement can arise because replacement removes existing dependency incidence. The full-radius replacement later pushed that frequency to 100%. The added unknown root at 25% did not change the cut in any of these 96 inputs.

For infrastructure addition, the first cut drop occurred at 50% in 5 inputs, 75% in 20 and 100% in 25. Forty-six inputs never dropped. No consecutive grid step produced a drop of two or more roots. The wide spread and high baseline failure rate support a family-specific finite-size sensitivity without identifying a common threshold.

![Synthetic residual failure across concentration grids](../reports/phase7c/concentration.svg)

## Factorial architecture

All five planes improved the governance cut in 21 of 32 architectures. Under classical settlement, 13 of those governance gains were masked at the composite cut. All 16 exposed single-family classical cases remained at the same composite cut. Eight of the 16 classical two-component cases improved by one root. This separates a strict one-root Layer-1 ceiling from a classical path with a different modeled failure predicate.

The five-way safety contrast was zero in all classical-settlement cells. With hypothetical multi-family settlement, it was positive in 8 of 32 architectures and zero in 24. No negative three-way or higher-order contrasts were observed in this design. The generator has few independent bypass mechanisms, so this does not establish positive interaction in more general architectures. The full-plane modeled outage cut increased in 32/32 cases under both branches, as measured by separate declared outage predicates.

## Trajectories

Full-static and all registered families containing its constant traces agreed on J₁. Mobile versus static increased J₂ in 17/32 schedules and J₃ in 30/32. Rate-limited remediation reduced J₂ in five cases and J₃ in thirteen versus remediation without an acquisition cap. Static J₂ and J₃ optimizer sets were disjoint in 16/32 schedules. None of the unrestricted-mobile schedules had disjoint optimizer sets. The result preserves Phase 7B's J₂ ties within that earlier primary population.

Early-only versus late-only remediation produced J₂ in both directions (7 early-higher, 2 late-higher, 23 ties) and J₃ in both directions (13, 6, and 13). Those models admit different direction-specific releases and are not nested.

![Paired objective changes across trajectory families](../reports/phase7c/trajectories.svg)

## Migration

| Policy | Completed / 64 | Mean J₃ delta vs largest-first | Both complete / 64 | Mean J₃ delta when both complete | Offline Pareto dominates |
| --- | ---: | ---: | ---: | ---: | ---: |
| Largest-first | 24 | 0 | 24 | 0 | 28 |
| Smallest-first | 20 | +6.82 pp | 20 | +6.68 pp | 54 |
| Exposure risk | 24 | +0.47 pp | 24 | +0.54 pp | 36 |
| Value per resource | 24 | +0.92 pp | 24 | +0.28 pp | 36 |
| Batch | 20 | +6.23 pp | 20 | +10.30 pp | 58 |
| Dependency-aware | 24 | +0.37 pp | 24 | +0.17 pp | 36 |
| Offline completion-first | 24 | −1.65 pp | 24 | +0.23 pp | — |

Completion conditioning selects a different population from the unconditional run. In 20 pairs where batch and largest-first both completed, batch had higher J₃ in every case. Across all 64 pairs batch was lower in four. The completion-first offline mean changed sign between the two summaries. In eight other heuristic versus largest-first cells, lower J₃ coincided with greater unresolved value. For seed 704434 under drop-before-add, smallest-first had 899 versus 910 modeled BTC-hours and left 70 versus 44 BTC-equivalent unresolved. The registry preserves the exact satoshi values and plans. The offline solver completed its search in all 64 cells. It knows the realized delays and is a bound on the declared schedule space. It is not a head-to-head online policy.

## Research artifacts

- [Manifest](../reports/phase7c/manifest.json), [paired statistics](../reports/phase7c/summary.json), [validation log](../reports/phase7c/validation.log) and [figure hashes](../reports/phase7c/figures.sha256).
- Compressed records for [structural inputs](../reports/phase7c/structural.jsonl.gz), [factorial architectures](../reports/phase7c/architectures.jsonl.gz), [trajectories](../reports/phase7c/trajectories.jsonl.gz) and [migration](../reports/phase7c/migration.jsonl.gz).
- [Adverse-result and optimizer registry](../reports/phase7c/adverse_registry.jsonl.gz) and [exploratory limit replay](../reports/phase7c/exploratory_limits.jsonl.gz).
