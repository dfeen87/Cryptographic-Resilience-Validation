# Phase 8E.2 — Multi-strategy comparison and Pareto analysis

Implementation candidate on merged Phase 8E.1, 5d534e16d40b915613fe3f3de432f30c3f03e186. No release publication or operational migration authorization.

## Model and public interface

```python
from crv.migration_strategies import MigrationStrategyEngine

report = MigrationStrategyEngine().assess(strategy_family)
print(report.to_json())
```

The versioned migration_strategy_family contract supplies two to eight named existing asset_migration specifications, a common adversarial_trajectory, and terminal goals for exactly the initial asset cohort. Every strategy must match scope, graph, initial asset identities/value/policies, initial governance, assumptions, target cut and stage clock. Coverage and subsequent modeled policies may differ. Each strategy is evaluated once via the unchanged Phase 8E.1 reporting API. The existing per-strategy parser, state and computation caps remain; the family is capped at eight and existing 1 MiB/40,000-node JSON limits apply to the entire request and output. Oversized inputs or outputs fail without a partial receipt.

For exact numerical results, minimize the vector (-J1,J2,J3). Infinity is ordered explicitly and never serialized as a number. A dominates B iff no coordinate is worse and at least one is strictly better. Equal vectors remain separate frontier members. The complete pairwise relation and dominators/ties are reported. Unknown objectives are never imputed; such strategies are excluded from numerical frontiers and listed separately. Any nonempty known-subset frontier with excluded strategies is conditional, not a claim about the whole family. An all-unknown family has no evaluable frontier.

## Goal-aware comparison

A shared terminal goal gives exact normalized governance and settlement target families for every initial output. Follow the confirmed one-to-one lineage to its final live output, count initial satoshis once, and compare its declared policies with that goal. This measures exact target-family matching, not logical equivalence, actual confirmation, or post-quantum security. An initially matching output need not move. A zero-pending no-op does not count as completion unless its terminal policy actually matches. Pending value, unresolved value by stage and goal shortfall are separate measures; incomplete coverage makes terminal accounting declared-only/unresolved and excludes the strategy from numeric frontiers.

The second frontier minimizes (-J1,J2,J3,goal shortfall sats), using the same known subset. It is not a weighted score. No claim of global optimum over unenumerated schedules, operational superiority, or a recommendation to migrate real assets.

## Registered synthetic example

Common initial value 110 sats (100 and 10), four-hour horizon, budget zero, target cut two, fixed graph. Goals are declared two-root policies. A competing two-root policy is deliberately different from the registered goal.

| Strategy | Expected J1 | Expected J2 h | Expected J3 sat-h | Expected goal shortfall sats |
|---|---:|---:|---:|---:|
| balanced | 1 | 1 | 110 | 0 |
| large-first | 1 | 3 | 30 | 0 |
| early-alternative | 2 | 0 | 0 | 110 |
| deferred | 1 | 4 | 440 | 110 |
| no-op | 1 | 4 | 440 | 110 |
| unresolved | unknown | unknown | unknown | declared-only |

Expected known-subset objective frontier: early-alternative. Expected goal-aware frontier: balanced, early-alternative, large-first. Balanced and large-first disagree on time versus value-time exposure; early-alternative improves all three numerical objectives but misses the registered policy goal. Deferred and no-op tie on numerical and goal-aware vectors while pending balances differ. These are prospective assertions until candidate CI succeeds.

`python examples/migration_strategies.py` emits a deterministic synthetic family report. CI compares wheel/sdist report bytes and uploads only synthetic results. Tests independently enumerate dominance comparisons over a small finite vector grid, check equal ties, trade-offs, unknowns, infinity, mismatched context, exact goal coverage, privacy, limits and replay. This is verification of finite-family dominance and attained solver values, not an independent proof of global schedule optimization.

## Limitations

No automatic schedule search, real wallet access, transaction signing, broadcasting, migration execution, fee/price modeling, splits or merges, reorg modeling, independent physical assurance or authenticated provenance. Local full receipts may contain sensitive model identifiers and amounts; redacted summaries are counts only. The frozen engine, existing schemas and v1.1.0 tag remain unchanged. Source package version remains 1.1.0 until a later release-preparation decision.

## Verified closure

Candidate notes above are retained for historical provenance. The registered assertions and pre-release execution record are confirmed in [Phase 8E scientific consolidation](PHASE8E_RESULTS.md). The source release preparation now targets SDK 1.2.0; publication remains separate. Scope limitations are unchanged.
