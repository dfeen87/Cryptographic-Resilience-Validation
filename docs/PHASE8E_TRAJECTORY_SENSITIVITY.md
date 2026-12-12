# Phase 8E.3 — Adversarial trajectory sensitivity and stress testing

Candidate on merged Phase 8E.2, 39dba9c62885d6106e118f003e83ef2a238dd42e. Prior PR #20 workflows 49003768180, 49003768159 and 49003768139 succeeded. These are not execution evidence for this candidate.

## Interface and semantics

```python
from crv.migration_sensitivity import MigrationSensitivityEngine
result = MigrationSensitivityEngine().assess(study)
```

The migration_sensitivity_study contract supplies the same matched strategy family and terminal goals as Phase 8E.2, plus two to eight named adversarial trajectories. Evaluate each scenario with the existing strategy engine; retain compact per-cell metric witnesses, input/report digests, pending, goal-shortfall and unresolved value, scenario frontier membership and full scenario-assessment digest. Reproduce full underlying receipts using the original study and trajectory. Results are generated local data, not authenticated evidence. Counts-only redaction omits identities and amounts.

At most eight strategies, eight scenarios and 48 cells; aggregate conservative cut-work bound 8,000,000 (individual existing bounds also apply). Input/output parser caps remain 1 MiB and 40,000 nodes. Invalid or oversized studies fail, not partial success. No probability weights or scenario likelihoods.

## Trace-family ordering

For each trajectory, obtain admissible initial states and stage-specific transition edges from the existing solver semantics. All states are admissible initially; every state has a self-transition at every stage. Therefore every permitted edge extends to a complete trace, and trace-family inclusion is equivalent to initial-state inclusion plus inclusion of each stage's edge set. Compare actual finite families, not mode names. Distinguish equal, proper subset in either direction, nonnested and empty. Empty is reported separately because existing full-horizon metrics are unknown.

For nonempty nested families A subset B, adversarial worst J1(B) <= J1(A), J2(B) >= J2(A), J3(B) >= J3(A). Check all known cells, both directions for equal families; a contradiction fails closed. Unknown cells are not checked. The checked count is strategies, not individual objective assertions. Independent explicit trace enumeration on small controls checks this inclusion method and objective values for the rotation fixture. This is not a universal proof of solver correctness.

## Cross-scenario stability

Per strategy retain known/unknown scenario IDs and objective/goal-aware nondominated scenario IDs. Frontier membership is conditional on known subsets; membership counts are not probabilities. Compute worst-case envelopes only when every declared scenario has known metrics: minimum J1, maximum J2 and J3, with all attaining scenario IDs per coordinate. Different coordinates may attain their worst values in different scenarios and along different traces. Envelopes are not single realizable trajectories. Compute objective and goal-aware Pareto frontiers over these envelope vectors; preserve ties and explicitly exclude strategies with any unknown scenario. These are not the intersection of scenario frontiers or an optimizer over unenumerated schedules.

## Registered synthetic stress experiments

Budget sweep: reuse the six-strategy Phase 8E.2 fixture under static budgets zero, one and two. Expected goal-aware frontier at budget zero: balanced, early-alternative, large-first; at budget two: balanced and large-first. Incomplete inventory stays unresolved. This is a prospective assertion until CI.

Rotation control: same 100 sats, target one, four hours of dwell (0,1,2,1); the modeled live settlement rule changes A to B to C at confirmation, versus a no-transition stay-on-A control. Three infrastructure roots, each incident only to its own rule. Expected worst J2/J3 for rotation:

| Scenario | J2 hours | J3 satoshi-hours |
|---|---:|---:|
| Static budget one | 2 | 200 |
| Persistent budget one | 2 | 200 |
| Mobile budget one | 4 | 400 |
| Mobile budget one, acquisition rate zero | 2 | 200 |
| Assumed remediation at transitions 2 and 3, budget one | 4 | 400 |
| Persistent budget two | 3 | 300 |
| Static budget one restricted to A | 1 | 100 |

Persistent-two and mobile-one trace families are nonnested. Remediation is adversarial feasibility under declared assumptions, not verified restoration or a guarantee of lower risk. Zero acquisition does not prohibit removal in the mobile profile. The expected robust goal-aware frontier is rotation only for this declared family. No real wallet or transaction.

Run python examples/migration_sensitivity.py after SDK installation. The CI matrix compares installed wheel/sdist output byte-for-byte and uploads only synthetic reports. Additional controls cover empty trace sets, infinity, resource limits, malformed references, deterministic ordering, privacy and injected monotonicity failure. Record actual computed results and digests only after successful execution.

No frozen engine changes, new mainnet permissions, signing, automated migration execution, real-asset advice, or authenticated evidence appraisal. Source version stays 1.1.0 during this development increment; published tag remains unchanged.

## Verified closure

Candidate notes above are retained for historical provenance. The registered assertions and pre-release execution record are confirmed in [Phase 8E scientific consolidation](PHASE8E_RESULTS.md). The source release preparation now targets SDK 1.2.0; publication remains separate. Scope limitations are unchanged.
