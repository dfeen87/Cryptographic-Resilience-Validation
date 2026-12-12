# Phase 8E.1 — Migration assessment and reporting

Status: implementation candidate, based on published v1.1.0 and merged README commit e22805ab84e9387eff82de46894bd1e96029a9ae. This phase is a migration-reporting increment, not the previously proposed authenticated evidence appraisal capability. No release or publication is authorized.

The existing `ResilienceEngine.assess_migration` computes J1 (minimum transition-stage residual cut), J2 (worst time below target), and J3 (worst exposed satoshi-hours) over a fixed modeled schedule. This extension preserves the existing solver, contracts and objectives.

## Public interface

```python
from crv.migration import MigrationReportingEngine

engine = MigrationReportingEngine()
report = engine.assess(specification, trajectory)
comparison = engine.compare(baseline, candidate, trajectory)
```

Both methods accept the existing version 1.0.0 input contracts. New generated JSON reports have distinct version 1.0.0 contracts: migration_report and migration_comparison. Local receipts are immutable and deterministic, include original assessment receipts and SHA-256 content digests, and are not authenticated or deserializable through a trusted constructor. Redacted report summaries omit identities, witness roots, amounts and digests. Comparison receipts are sensitive local data and have no redacted export in this increment.

## Stage accounting and objective witnesses

Each stage records its start hour, dwell, live count, tracked, unresolved, pending and confirmed-transition satoshis. Pending value is a subset of tracked live value; confirmed-transition value is a flow, not an additional stock. One-to-one lineage preserves tracked value. Authorization does not remove the predecessor; modeled confirmation replaces it atomically. Confirmed-transition flow can count the same value on different migrations; it is not unique migrated wealth.

Replay each objective's own solver witness with direct reduction closure and exhaustive residual-root subset enumeration. Verify admissible states and transitions using the original trajectory rules, and confirm attained objective values. This is independent cut computation and witness-attainment verification, not an independent proof of global optimization. Incomplete coverage yields unknown full-horizon metrics and no witness replay; declared-only ledger values remain visible. Infinity is explicit. The original solver's bounded input and workload profile remains in force; the additional replay uses at most three traces, eight stages and eight initiating roots.

## Matched schedule comparison

Require the same scope, graph, initial output identities and policies, initial governance targets, assumptions, target cut, stage clock and adversary. Later governance paths and modeled transitions may differ. J1 is preferred higher, J2/J3 lower. Report objective-wise better/equal/worse/unknown and the three-objective relation; no weighted score or strategy recommendation. Pending and unresolved value are separately visible and not included in the dominance label. Do not interpret objective dominance as operational superiority or authorization to migrate real assets.

## Validation

Run `python examples/migration_reporting.py` from an installed checkout. The synthetic case compares a delayed successor with a modeled confirmed successor using the same initial 100 satoshis and clock. Expected J3 values are 400 and 300 satoshi-hours, respectively; pending value 100 and 0. Test the original receipt, ledger conservation, witness replay, unknown/infinite results, mismatched comparison context, immutability, deterministic order, and adaptive trajectories. Installed wheel and sdist CI must run the example and compare its JSON bytes. Actual execution evidence remains pending until candidate CI succeeds.

No new mainnet access, key handling, signing, migration execution, blockchain transaction generation, real-asset recommendations or automated schedules. The historical research engine, releases and manuscripts remain frozen. The SDK source version remains 1.1.0 during this incremental PR; a distinct release version must be selected before publication of new functionality.

## Verified closure

Candidate notes above are retained for historical provenance. The registered assertions and pre-release execution record are confirmed in [Phase 8E scientific consolidation](PHASE8E_RESULTS.md). The source release preparation now targets SDK 1.2.0; publication remains separate. Scope limitations are unchanged.
