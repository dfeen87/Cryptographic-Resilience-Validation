# Phase 8F.4 — Computational scaling, reproducibility and scientific consolidation

## Observed baseline

PR #25 head 31b260abb105aef2210ce06f44377fa820ed2351 passed SDK 49006755232, prospective computational validation 49006755298 and Regtest 49006755210; merged at 05dff11ee950ce86d55adcac40b0403d364cd738. Four SDK jobs each ran 126 passing tests on wheel and sdist, with matching report SHA-256 across Python 3.11–3.14. See [durable baseline evidence](../reports/phase8f/verified_baseline.json) for commits, jobs, six file hashes and 12 Phase 8F archive references. The published v1.2.0 tag predates Phase 8F and remains unchanged.

| Campaign | Verified registered checks |
|---|---|
| 8F.1 | 8 architectures, 5 evidence controls, 4 rejected bindings, 18 matched cells, 45 pairs (15 unknown) |
| 8F.2 | 40 base architectures, 640 cells, 1,120 paired vectors, 3,360 coordinate checks |
| 8F.3 | 640 reference cells, 120 metamorphic checks, 32 sensitivity cells, 24 frontiers, 9 edge controls; no detected discrepancy |

Counts follow successful registered loops and assertions; overlapping observations are not independent samples. Strict-change frequencies and trace totals are not inferred from file hashes.

## Registered scaling controls

Six structural cases: 4, 8, 12, 16, 20, 24 roots. One disjoint component per root; governance requires all components, settlement requires one. Closed-form governance cut n and settlement/composite cut 1. For n<=8 require exact n; for larger cases the reported interval must contain n and the upper witness must contain all n roots. Do not misrepresent bounded results as exact.

Nineteen migration cases: 2, 4, 8 roots crossed with 2, 4, 8 stages and budgets 0,1; additional 8-root, 8-stage, budget-2 cell. Single fixed 100-sat output, conjunctive target of n components, threshold n, initial dwell zero and later one hour each. All roots infrastructure; mobile budget b. Closed-form J1=n-b, J2=(stages-1) if b>0 else 0, J3=100 J2. Check exact metrics, witness replay, conserved value. Record state counts, Cartesian trace candidate counts and conservative cut-work estimates; Cartesian counts are not traces enumerated by the optimizer.

Four genuine public resource-limit rejections: nine migration roots; more than 64 states (8 roots, budget 3); cut-work above 2,000,000 (16 assets, 32 target alternatives, 8 stages, budget 2); sensitivity matrix above 48 cells (8x7). No patched production limits.

## Timing and reproducibility

One warmup and three wall-clock measurements per case per installed distribution. Record median, samples and platform/Python metadata. Shared-runner timing includes validation and receipt generation; exploratory, not a throughput guarantee or asymptotic complexity claim. Compare deterministic results, not timing bytes. CI reads the previous three replay reports and scaling report, verifies registered counts, seed matching and zero detected reference discrepancies, emits actual strict-change and trace totals, prints consolidated JSON to CI logs and uploads deterministic aggregate separately from timings.

## Scientific conclusion and proof boundary

Earlier campaigns support conditional mathematical correspondence for bounded declared models, including structural cuts, lineage, independently enumerated extrema and finite-family frontiers. Not a universal implementation proof. Future formal work should prove residual-cut correspondence, lineage conservation, recurrence correctness, monotonicity and frontier correctness. No novelty, external replication or operational security claim. No new permissions, solver changes, schema changes, version bump or historical artifact modifications.

## Reproduce

Install development checkout and run python examples/scaling_validation.py. Use --timing wheel or --timing sdist for exploratory measurements. Use --consolidate with the directory containing the four named CI replay files. Candidate results remain pending until execution. Post-release qualification is distinct from the published v1.2.0 snapshot.
