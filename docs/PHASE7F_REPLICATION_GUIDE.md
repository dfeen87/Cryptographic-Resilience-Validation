# Phase 7F independent replication guide

**Proposed / Modeled.** This package is ready for independent computational challenge. The replay records do not document independent completion.

Use a clean clone containing the PR branch history. The reference environment recorded Python 3.14.6, Node 24.3.0, Z3 4.16.0 and Matplotlib 3.11.1 for figures. The computational core uses Python's standard library plus the Node and Z3 executables. See the [environment manifest](../reports/phase7e/provenance.json) for platform and binary digests. A compatible Python virtual environment is appropriate. To match renderer output use the pinned figure package with its installed transitive dependencies. A portable CI definition is provided with separate defaults and may differ in timing or bounded decisions. A clean clone must contain all immutable source commits, so fetch full branch history.

```sh
python -m experiments.phase7e_replay quick
python -m experiments.phase7e_replay integrity --output-dir reports/phase7e
python -m experiments.phase7f_package verify
python -m experiments.phase7e_replay formal --output-dir /tmp/crv-formal
python -m experiments.phase7e_replay replay --output-dir /tmp/crv-replay
python -m experiments.phase7e_scale --output-dir /tmp/crv-scaling
python -m pip install -r requirements-figures.txt
python -m experiments.phase7e_figures reports/phase7e --output-dir /tmp/crv-figures
python -m experiments.phase7f_figures --output-dir /tmp/crv-figures
```

Commands write new outputs separately from archived data. The experimental replay uses Git archive at the named immutable revisions. A prepared source-checked alternative accepts `--worktrees` with subdirectories legacy, 7a, 7b, 7c, 7d and 7d-first. Record exactly how bytes were verified. The frozen first 7D mutation exits nonzero and the replay harness treats that result as expected. The benchmark CLI checks the frozen configuration digest. Figure assembly reads the archived datasets and writes an explicit source map. To rerender the frozen Phase 7C SVGs without writing to its archive, copy `reports/phase7c/summary.json` to an empty directory and pass that directory to `python -m experiments.phase7c_figures`. Use a new directory every time you compare two runs so that commands cannot consume stale outputs.

## Current repository layout

The regression sources now reside in [tests/](../tests/README.md), unchanged byte for byte. The quick and integrity entry points reconstruct their historical paths inside a temporary compatibility workspace; the frozen Phase 7C and 7D source manifests remain unchanged. Run those entry points from a full Git checkout. Direct phase-specific historical commands should be run at the corresponding pinned revision, not by treating the relocated source tree as the old layout.

## Phase 7F figure correction

The original figure and renderer are preserved for historical replay. To verify the corrected display figure, run `python scripts/verify_phase7f_figure_correction.py`. To reproduce the label-only correction into a fresh destination, run `python scripts/verify_phase7f_figure_correction.py --output /tmp/evidence_overview_corrected.svg`. See the [figure erratum](PHASE7F_FIGURE_ERRATUM.md) for the exact correction and source hashes.

## Challenge and extend

- Compare raw input identities before comparing timings or inferred results. JSONL order, gzip bytes, resource limits and individual SAT witnesses can have different portability rules. Validate a returned witness against target coverage and its bound interval. Report mismatched exact outcomes separately from overlapping intervals.
- For a standalone SMT query, decompress the Phase 7D solver archive and extract the row's script or use the published representative model. Record options such as event path, budget, evidence flags and timeout. Start by checking whether Init and a relevant legitimate path can reach the property under test.
- Define alternative graph families in a new versioned configuration and new destination. Vary reduction direction, cost, target composition and omitted roots independently when possible. If weighted roots replace unit costs, restate the cut and test its identities. Compare the independent small-case oracle before extending sizes.
- Define a new admissibility family explicitly. State its relation to earlier families, which transitions survive remediation and whether all constant trajectories remain legal. Keep J₁, J₂ and J₃ separate. Include terminal convention, lineage, holdings, fees, incomplete exposure and parameter seeds.
- Report discrepancies with source commit, frozen protocol hash, environment and executable identities, exact command, case identifiers, solver exit, valid witnesses or intervals, and the smallest reproduction. Preserve both result versions and identify any exclusions. Never include real keys, personal paths or operational customer data in discrepancy reports.

[Artifact index](../reports/phase7f/artifact_index.json) · [Counterexample catalogue](PHASE7F_COUNTEREXAMPLE_CATALOGUE.md) · [Limitations](PHASE7F_RESEARCH_LIMITATIONS.md)
