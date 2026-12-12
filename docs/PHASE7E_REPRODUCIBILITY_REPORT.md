# Phase 7E clean replay report

**Proposed / Modeled.** The campaign used separate, source-checked snapshot directories and a restricted launch environment with fixed hash seeding and no user-site packages. Direct Git clone was unavailable in the execution environment. The [baseline receipt](../reports/phase7e/baseline_blobs.json) identifies 96 verified files, and the [historical receipt](../reports/phase7e/historical_blob_receipts.json) connects 66 recorded hashes to GitHub files at their claimed commits.

| Run | Reproduction classification |
| --- | --- |
| Original modeled JavaScript fixtures | All seven topology inputs reproduced, including every root, component and target. |
| Pinned pre-7A and corrected 7A | Earlier engine summary, known defects, source hashes and formal statuses reproduce. The independent check totals, experiment fields and named formal outcomes agree. Timing and test output formatting are excluded. |
| 7B primary and exploratory | Architecture, plane contrasts, trajectory and migration datasets are byte-identical. The constructed case reproduces. Two of 600 SMT graph-radius cases changed from certified [2,3] to exact 2 at dense size 128 and seed 17351, radii 0 and 0.5. The remaining radius keeps the certified interval. Replay and historical witnesses were checked against raw coverage. |
| 7C primary and exploratory cap | Three compressed datasets are byte-identical. The architecture, structural and higher-cap replay datasets agree apart from recorded wall times. Paired statistics agree within tolerance. |
| 7D corrected formal | Identical query scripts, statuses and finite projection. 22 UNSAT, 29 SAT and three finite passes. Model valuations and timings can vary. |
| 7D initial attempt | Identical scripts and statuses, including unexpected UNSAT for the initially unreachable epoch mutant. The old harness exits nonzero as expected. |
| Original supplied artifacts | Re-executed the simulator, larger engine, SMT v3 and 11 tests. Full historic parity of the original generated text and HTML scenarios is unavailable because their invocation and environment are incompletely pinned. |

[Comparison ledger](../reports/phase7e/replay_comparison.json) · [Commands and logs](../reports/phase7e/replay_commands.json) · [Original simulator replay](../reports/phase7e/archived_simulator_replay.json)

The original 7B bounds remain intact. Both replay points lie inside their historical certified intervals. Runtime near the timeout changes what can be certified. The discrepancy ledger has no unexplained change to frozen inputs, exact objectives or formal statuses. This was an in-program replay.
