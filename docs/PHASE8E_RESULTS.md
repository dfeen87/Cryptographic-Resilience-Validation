# Phase 8E.4 — Scientific consolidation and release preparation

## Observed execution record

The Phase 8E.1–8E.3 implementation was evaluated at PR #21 head `9ccff5c1b3085cf8738b8bc455345eb0e7fb655b` (SDK 1.1.0 development source). Merged at `2213a43c0c69e3e34ed551429e6be37d8064491b` on 2026-12-12. All three PR and all three main-branch workflows passed.

| Stage | SDK | Prospective validation | Regtest |
|---|---|---|---|
| 8E.1 | [49003251702](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49003251702) | [49003251694](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49003251694) | [49003251721](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49003251721) |
| 8E.2 | [49003768159](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49003768159) | [49003768180](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49003768180) | [49003768139](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49003768139) |
| 8E.3 | [49004322473](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49004322473) | [49004322506](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49004322506) | [49004322526](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49004322526) |
| Merged main | [49004562838](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49004562838) | [49004562825](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49004562825) | [49004562824](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49004562824) |

Each of the four Python jobs ran 112 passing SDK tests on the installed wheel and again on the installed sdist. Each of the three Phase 8E examples passed its registered assertions and byte-for-byte wheel/sdist replay. The file SHA-256 printed in all four jobs was identical for each example:

| Report | SHA-256 |
|---|---|
| Migration | `17fcf81358e9ca530e648182bc9f55769083ad2441e5f270fb085f35195194d2` |
| Strategies | `13d5f4b99f31ee11ecb25c7d2fe5351c17659f0f02246e95356d37f23d4485ab` |
| Sensitivity | `aa599de6ce5f63d5c1d1c9380c388602a4ecfdd7a9f037f218064d0fb0e5bf08` |

[Durable aggregate and artifact metadata](../reports/phase8e/verified_aggregate.json) records all 12 archive IDs and archive SHA-256 values, four job IDs, exact commit and workflow identities. The numerical tables below record assertions verified by successful execution, not independently extracted binary artifacts. Archive hashes are Actions metadata, distinct from printed file digests. No individual wallet outpoints are included. Changing the SDK version changes version-bearing receipts and their hashes; these hashes identify the pre-release execution only. Release-candidate CI must generate a fresh record.

## 8E.1 — Migration accounting

On a fixed four-hour schedule with 100 synthetic sats, delayed confirmation produces J3 = 400 satoshi-hours and pending = 100 sats; modeled confirmation produces J3 = 300 and pending = 0. This is a 25% reduction within the fixture, not a general migration benefit estimate. Each objective's own admissible witness is replayed by direct closure and exhaustive residual-root enumeration; this verifies attained values, not global optimality independently of the existing dynamic-programming solver.

## 8E.2 — Matched strategy families

| Strategy | J1 (roots) | J2 (h) | J3 (sat-h) | Declared terminal goal shortfall (sats) |
|---|---:|---:|---:|---:|
| balanced | 1 | 1 | 110 | 0 |
| large-first | 1 | 3 | 30 | 0 |
| early-alternative | 2 | 0 | 0 | 110 |
| deferred | 1 | 4 | 440 | 110 |
| no-op | 1 | 4 | 440 | 110 |
| unresolved | unknown | unknown | unknown | declared-only |

The objective frontier is early-alternative. Adding exact terminal-policy goal shortfall yields balanced, early-alternative and large-first. Both are conditional known-subset frontiers. At static budget two the goal-aware frontier is balanced and large-first. Deferred and no-op tie on objectives but differ in pending value. A zero-pending no-op is not necessarily completion. Exact normalized target-family equality is not semantic equivalence or cryptographic security.

## 8E.3 — Adversarial sensitivity

The two registered studies evaluate 18 budget-sweep cells (six strategies, three scenarios) and 14 rotation cells (two strategies, seven scenarios). Three budget-sweep cells remain unresolved, rather than being imputed.

| Rotation adversary | J2 (h) | J3 (sat-h) |
|---|---:|---:|
| Static, budget 1 | 2 | 200 |
| Persistent, budget 1 | 2 | 200 |
| Mobile, budget 1 | 4 | 400 |
| Mobile, acquisition rate 0 | 2 | 200 |
| Assumed remediation, budget 1 | 4 | 400 |
| Persistent, budget 2 | 3 | 300 |
| Static, restricted to A | 1 | 100 |

Mobile-one and persistent-two are nonnested; a larger simultaneous failure budget does not order the full feasible trajectory families. Rotation alone lies on the declared goal-aware worst-coordinate envelope frontier in this fixture. Unknown strategies are excluded, not assumed favorable. The tests enumerate small traces explicitly, compare trace-family inclusion, independently compute rotation exposure, and inject a monotonicity contradiction.

## Mathematical and methodological assessment

- **Standard mathematics:** Pareto dominance, extrema monotonicity under set inclusion, and coordinatewise worst-case envelopes are established mathematical constructions. No novelty claim is made for these identities.
- **Model-specific reasoning:** all admitted states are initial states and have self-transitions at every stage. Each permitted edge extends to a complete trace by self-transitions before and after it. Thus state and stage-edge inclusion characterize trace inclusion for these fixed-horizon profiles. This reasoning would need revision for constrained initial or terminal states.
- **Methodological integration:** fixed-schedule residual cuts and exposure are joined to confirmation-dependent accounting, exact declared terminal-policy matching, objective-specific witness replay, finite matched strategy frontiers and nested-family sensitivity checks.
- **Scientific observations within declared scope:** numerical exposure preference can diverge from goal attainment; pending value alone cannot measure completion; adversary labels and budgets cannot substitute for trace inclusion; worst-coordinate envelope frontiers need not equal intersections of scenario frontiers. The first three are demonstrated by the registered examples; the last is a mathematical distinction, not a claim of a measured discrepancy in these fixtures.
- **Verification boundaries:** small exhaustive reference controls, witness attainment and repeatable CI establish limited computational correspondence, not independent external replication or universal optimizer correctness. No scholarly novelty or manuscript hypothesis is established merely by software release.

## Release gate and limitations

Candidate SDK version 1.2.0 adds six contracts to the existing sixteen, all independently at schema version 1.0.0. Frozen engine identity and previous release tags remain unchanged. Verify installed packages, all 22 schema resources, replay artifacts, historical integrity and live Regtest again at the exact candidate and merged release commit before tagging. No new software DOI is asserted.

Models remain fixed, bounded, one-to-one value-preserving lineages; no fees, splits/merges, reorgs, availability, actual confirmation, cryptographic authenticity, verified remediation, deployment assurance or probability weights are established. Pareto and robust analysis are finite-family results, not optimization over every possible schedule, investment advice or permission to execute a migration. The authorized mainnet wallet campaign remains unexecuted. No new mainnet access, key custody, transaction signing or broadcasting. Authenticated evidence appraisal remains a separate proposed research direction.
