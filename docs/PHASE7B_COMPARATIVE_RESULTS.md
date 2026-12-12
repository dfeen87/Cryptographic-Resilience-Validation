# Phase 7B comparative results

**Proposed / Modeled.** The [frozen protocol 7B.1](PHASE7B_EXPERIMENTAL_PROTOCOL.md) is commit `3d41b0d`. The primary executable is commit `36e653c`. The primary criteria and sample remained fixed. The constructed follow-up is [exploratory addendum 7B.E1](PHASE7B_EXPLORATORY_ADDENDUM.md), commit `1da26cf`.

The main findings are a dwell-time qualification to Proposition C.3(iii), conditional recovery and availability premises, a weakest-path bottleneck across the factorial design, bounded rather than exact results for three large graph queries, and schedule rankings that depend on whether the objective is exposure or completed settlement. The [mathematical audit](PHASE7B_MATHEMATICAL_AUDIT.md) and [counterexample registry](../reports/phase7b/phase7b_mathematical_counterexamples.json) preserve the derivations and proposed corrections separately from the manuscript.

## Matched architecture ablations

The experiments contain 64 factorial cells and 20 full-model sensitivities. The original historical JavaScript fixtures, prior reconstructed D0–D6 models and Phase 7A's hypothetical D7 are three prior provenance classes. They are exported separately from the new synthetic factorial family. The full modeled root inventory, outcome, budget and Layer-1 branch are shared within a matched comparison. The quorum treatment changes both q and the replica host/admin incidence, so its effect is joint. Continuity changes the modeled recovery predicates, including the payload-outage clause.

| Full configuration or paired intervention | Baseline composite cut | Worst-case residual, b = 1 | Modeled spend outage cut |
| --- | ---: | ---: | ---: |
| All five planes, classical direct settlement | 1 | 0 | 2 |
| All five planes, hypothetical three-family direct settlement | 3 | 2 | 2 |
| Three-family settlement, remove continuity | 3 | 2 | 2 |
| Three-family settlement, remove any one of quorum, hardware, parser or family controls | 1 | 0 | Depends on the control |
| Three-family settlement, one partial two-replica dependency | 2 | 1 | 1 |
| Three-family settlement, two partial dependencies with overlapping or disjoint coverage | 2 | 1 | 1 |
| Three-family settlement, shared global host or administrator | 1 | 0 | 1 |
| Three-family settlement, one single-authority rotation, recovery or emergency path | 1 | 0 | 2 |

Every one of the 32 classical direct-settlement cells remained at cut 1. Only masks 29 and 31 attained 3 with hypothetical three-family settlement. In that branch, the 4-way quorum × hardware × parser × family interaction was +2 at the registered all-off background. All lower-order contrasts were zero for the composite cut. Continuity provided a different benefit: on the fully hardened governance case it raised the modeled recovery outage cut from 1 to 2 without changing the safety cut. Exact witnesses in the partial-host case include `{admin2, inject_host}`. Without that injection, three replica-specific admin roots form a minimum witness. The dataset includes six path cuts, typed extensions, outage cuts and all minimum-cardinality witnesses for each modeled cell. Typed residual witnesses in that dataset budget assumed failures within the same declared type. The wider untyped adversary is reported separately in the composite and path results.

## Randomized dependency graphs

The 200 generated graphs used 40 cases per size, covering all five families and eight seeds. Two synthetic completion radii and the original radius were evaluated per input, yielding 600 queries. **597 were proven optimal, 160 of those agreed with exhaustive reference enumeration, and three were bounded.** All three bounded queries were the dense graph with 128 original roots at seed 17351 across the registered radii. Each proved a lower bound of 2 and supplied a verified size-3 witness. The bound-2 search returned UNKNOWN and its result remains in the dataset.

| Original roots | Proven baseline cut 1 | Cut 2 | Cut 3 | Cut 4 | Baseline bounded | Median wall ms, all radii |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 28 | 12 | 0 | 0 | 0 | 21.0 |
| 16 | 26 | 14 | 0 | 0 | 0 | 25.5 |
| 32 | 27 | 9 | 4 | 0 | 0 | 45.9 |
| 64 | 18 | 19 | 3 | 0 | 0 | 107.8 |
| 128 | 16 | 19 | 3 | 1 | 1 | 321.3 |

The sparse family reached cuts 2–4 in 36 of 40 cases. The deliberately shared-dependency family produced 34 singleton cuts in 40 cases. The 50% uncertainty completion reduced the proven baseline cut in 26 matched graphs. Root count varied independently of meaningful hardness. The generator uses only 8–12 components and small targets, and many optima are single-root cuts. Larger cases demonstrate feasibility on the declared synthetic workload, not a scaling law or a worst-case solver benchmark. The uncertainty comparisons use the original versus augmented baseline, with F empty. On an augmented graph, the separately reported worst-case budget can select the synthetic root because that graph's threat universe includes it. An arbitrary unknown completion or a fixed known F would require distinct evidence.

## Adaptive failure trajectories

All eight primary cases had J₁ = 1 for full static and each adaptive family containing the constant trajectories. Restricted static gave J₁ = 2. J₂ was 3 hours across the full static and adaptive families and 1 hour for restricted static. None of the primary J₂ and J₃ maximizing sets was disjoint.

| Adversary relative to full static | J₃ lower / tied / higher out of 8 | Median J₃ delta, satoshi-hours | 95% paired bootstrap interval for mean delta |
| --- | --- | ---: | ---: |
| Restricted static | 8 / 0 / 0 | −427.5 | [−478.1, −312.4] |
| Persistent, no remediation | 0 / 8 / 0 | 0 | [0, 0] |
| Declared remediation with zero new acquisition | 0 / 8 / 0 | 0 | [0, 0] |
| Declared remediation | 0 / 4 / 4 | +34 | [20.8, 141.5] |
| Mathematical irreversibility with operational mobility | 0 / 4 / 4 | +34 | [20.8, 141.5] |
| Mixed irreversibility, remediation and one acquisition | 0 / 4 / 4 | +34 | [20.8, 141.5] |
| Unrestricted mobile control | 0 / 0 / 8 | +195 | [143.1, 257.0] |

With budget one, a cap of one new root per step is redundant. The mixed and remediated trace families therefore agree for the declared schedules. The terminal stage is structurally adequate in this family while earlier assets remain exposed.

The **exploratory** control produced disjoint J₂/J₃ optimizer sets under static and no-drop compromise. Roots a or b maximize duration during two early governance stages. Roots e or f maximize exposure when a valuable asset enters later. Both unrestricted mobility and declared remediation reach J₂ = 3 hours versus 2 for static, persistent or remediation with no acquisition. J₁ stays 1 and maximum J₃ stays 1,000 satoshi-hours in all five control arms. The follow-up witnesses are [archived separately](../reports/phase7b/phase7b_exploratory.json).

## Comparative migration

Each policy was evaluated in 32 matched cells across 8 seed clusters, two capacities and two governance settings. Exact search found a feasible choice in each cell, scored 15,040 feasible assignments in total and found between 7 and 12 distinct Pareto objective vectors per cell. Exact's named ordering prioritizes settlement completion and then J₁, J₂ and J₃. It has advance knowledge of the declared settlement delays. The heuristics use current inventory and cost, so the exact search provides an offline comparison for this bounded model.

| Strategy | Unfinished cells | J₃ lower / tied / higher versus largest-first | Median J₃ delta, BTC-hours |
| --- | ---: | --- | ---: |
| Largest-first | 6 | 0 / 32 / 0 | 0 |
| Smallest-first | 2 | 2 / 0 / 30 | +66 |
| Exposure-risk priority | 6 | 4 / 24 / 4 | 0 |
| Value per resource | 6 | 4 / 20 / 8 | 0 |
| Batch, start in slot two | 22 | 0 / 0 / 32 | +189 |
| Dependency-aware | 6 | 2 / 22 / 8 | 0 |
| Exact lexicographic | 0 | 0 / 14 / 18 | +9 |

For batch versus largest-first, the seed-cluster bootstrap interval for the paired mean ΔJ₃ was [168.7, 219.6] BTC-hours. For dependency-aware it was [−7.6, 29.1] BTC-hours. These are descriptive intervals for the paired synthetic draws. BTC-hours in this table are a unit conversion from exact satoshi-hours, which are retained in the datasets.

An adverse case is seed 17341, capacity 2, drop-before-add. Largest-first produced 734 BTC-hours and left one 30 BTC-equivalent modeled output unfinished. Dependency-aware produced 818 BTC-hours and left the same output unfinished. The exact completion-first plan settled all four by stage 4 at 800 BTC-hours. Its larger J₃ illustrates the tradeoff imposed by choosing a different objective, and lower-J₃ incomplete alternatives remain on the Pareto front. These amounts are hypothetical.

Make-before-break improved the stand-alone intermediate governance cut from 1 to 3 before applying the failure budget, but the actual composite J₁, J₂ and J₃ tied across all 16 matched governance pairs per strategy. The legacy-output spending path was the bottleneck during the common intermediate interval. A completed three-family terminal inventory can therefore coexist with severe transitional exposure. Originals retain their spending predicates until supplied confirmation, and the successor has separately declared lineage and value. The registered cells had no fee-budget exclusions because all four fees together were at most the 12-unit budget. Capacity and settlement delays did constrain schedules. The exact search is complete over the specified authorization slots, capacity and fee rules, with no conflicting transactions, miner behavior or reorgs.

## Manuscript hypotheses

| Null | What this study establishes |
| --- | --- |
| H01 Plane 1 does not raise measured baseline cut over D0 | **NOT ESTABLISHED.** Classical matched cells show zero composite gain. The prior modeled D0→D1 cut tie is preserved. The new cells are synthetic, and the quorum treatment also changes host/admin incidence. |
| H02 Plane 2 does not reduce restore-rollback failures | **NOT ESTABLISHED.** An outage and arithmetic quorum control cannot replace a matched restore-rollback experiment. |
| H03 Plane 3 does not change the common-mode collapse set | **NOT ESTABLISHED.** Exact synthetic witness differences do not establish the reconstructed/archived interventions with complete fault mappings. |
| H04 Plane 4 does not reduce cross-parser disagreement | **NOT ESTABLISHED.** No runtime parser experiment was conducted in Phase 7B. |
| H05 Plane 5 does not raise per-family residual cut over D4 | **NOT ESTABLISHED.** Typed and family fixture controls lack a complete family-conditioned D4/D5 comparison for the manuscript's intended architecture. |
| H06 D6 does not reduce J₃ relative to D5 | **NOT ESTABLISHED.** Matched governance, Layer-1 cut and hypothetical settlement controls are available, but they do not instantiate exact comparable D5/D6 on-chain policies. |

## Artifacts and reproduction

| Artifact | Contents |
| --- | --- |
| [Run manifest](../reports/phase7b/phase7b_run.json) | Source and dataset SHA-256 hashes, timing and platform, seeds, distribution summaries and paired estimates |
| [Matched architectures](../reports/phase7b/phase7b_architecture.jsonl.gz) and [plane contrasts](../reports/phase7b/phase7b_plane_contrasts.jsonl.gz) | 84 raw cells and 62 factorial contrasts |
| [Hypergraph benchmarks](../reports/phase7b/phase7b_hypergraphs.jsonl.gz) | 200 raw graph inputs and 600 radius queries, bounds and witnesses |
| [Trajectories](../reports/phase7b/phase7b_trajectories.jsonl.gz) | 8 seeded schedules, all admissibility models and optimizing paths |
| [Migration](../reports/phase7b/phase7b_migration.jsonl.gz) | 32 cells, fee/capacity constraints, authorization and confirmation, lineage, heuristics and exact Pareto records |
| [Execution log](../reports/phase7b/phase7b_primary.log) and [validation log](../reports/phase7b/phase7b_validation.log) | Primary run and complete local validation |

```sh
python3 -m unittest -v
node scripts/check_original_js_fixtures.cjs
python3 -m experiments.phase7b_run --verify --output-dir reports/phase7b
python3 -m experiments.phase7b_run --output-dir /tmp/phase7b-replay --implementation-commit 36e653caabe859f28f85b2a39acc4d694b1004ec
python3 -m experiments.phase7b_exploratory
```

Exact outputs can be compared directly where both environments prove optimality. Timing, SMT witness choice and timeout-dependent statuses can vary. CI checks the archived manifest and independent regression suite. It does not rerun the complete 600-query primary benchmark on every push. No new result establishes physical independence, a production guarantee, native Bitcoin post-quantum verification or independent scientific replication.
