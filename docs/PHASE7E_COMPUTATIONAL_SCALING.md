# Phase 7E computational scaling

**Proposed / Modeled.** The frozen workload contains 90 graph instances tested at both zero and one fixed initiating failure, 12 temporal inputs and 12 migration inputs. Each graph cell has three deterministic seed draws. Thirty-six 16-root queries also have whole-set enumerated witness families.

| Roots | Cut queries | Exact with cardinality enumeration | Exact with SMT | Exact after intersecting bounds | Worker wall median, enumeration / SMT |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 36 | 36 | 36 | 36 | 0.14 / 31.37 ms |
| 64 | 36 | 30 | 36 | 36 | 0.75 / 53.97 ms |
| 128 | 36 | 20 | 36 | 36 | 2.62 / 113.66 ms |
| 256 | 36 | 15 | 36 | 36 | 4.62 / 289.89 ms |
| 512 | 36 | 7 | 28 | 31 | 12.19 / 859.23 ms |

Counting a cut as exact requires matching bounds. Cardinality counting for its full witness family can still stop. Both principal methods independently certified the same point on 107 queries. All 36 small-case oracle comparisons passed, including witness-set membership and complete counts where reported. Only 21 merged exact cuts were singletons. The largest certified lower cut was 21. Peak recorded Python worker RSS was about 22 MB. The largest solver-child peak RSS was 125.6 MB. These are per-process resident high water marks, not total simultaneous memory. Wall medians include model construction and solver subprocess launches inside the worker. The raw records separately contain worker CPU time, construction, search, witness-check time and candidate or SMT decision counts.

Five 512-root rows retain certified intervals.

| Incidence family | Seed | Fixed failures | Certified interval |
| --- | ---: | --- | --- |
| Sparse | 79111 | ∅ | [3, 11] |
| Sparse | 79133 | r0 | [3, 10] |
| Dense | 79101 | r0 | [2, 3] |
| Dense | 79133 | ∅ | [2, 3] |
| Clustered | 79133 | ∅ | [2, 8] |

Eight SMT bound decisions returned UNKNOWN. The affected rows keep their established bounds rather than imputing a solution. Available feasible witnesses were checked against the original target incidences. Uncertainty from multiple valid certificates is combined by interval intersection. No inconsistent certificates were observed. The [separate exploratory repeat](../reports/phase7e/exploratory_scaling_replay.json) repeats ten selected controls, including all five unresolved cases. Its overlaps are a check on rerun consistency and do not replace the primary bounds.

The independent temporal enumerator matched all three dynamic objectives in the six complete cases. Six larger budget-two cells reached the 24,000-candidate cap. Their partial search bounds contain the dynamic values, whose witness trajectories were checked separately. For the (7 roots, budget 2, 7 stages) family the unfiltered space contains 17.25 billion candidate sequences. Comparing two nominal graph sizes alone would miss this horizon and state-space growth. All 12 migration cases agreed on the Pareto objective set, with up to 6,000 Cartesian assignments before resource filtering.

![Scaling by root inventory and method](../reports/phase7e/cut_scaling.svg)

![Certification by graph family](../reports/phase7e/cut_bound_status.svg)

[Raw cut cases](../reports/phase7e/cuts.jsonl.gz) · [Trajectory cases](../reports/phase7e/trajectories.jsonl.gz) · [Migration cases](../reports/phase7e/migration.jsonl.gz) · [Bounds and discrepancy ledger](../reports/phase7e/resource_and_discrepancy_registry.json)

Regenerate the figures with `python -m experiments.phase7e_figures reports/phase7e --output-dir /tmp/scaling-figures`. Distributions are conditional on the frozen incidence generator and stopping budgets. No asymptotic complexity law or performance ranking for operational workloads follows.

## Phase 7E gate

All 22 historical replay comparisons were classified. The two changes in 7B proof status stay within the old intervals. The 7D initial failure and corrected 54 outcomes were independently re-executed at their respective source identities. Current historical artifact manifests and Phase 7E report hashes verify. The cut, trajectory and migration comparisons have no unexplained objective mismatch. Incomplete original archival parity, OS pinning and the five intervals remain explicit. Phase 7F starts after this report and evidence are committed.
