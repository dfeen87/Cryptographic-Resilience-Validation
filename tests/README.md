# Regression tests

This directory contains the seven original regression modules, relocated **without changing their bytes**. The archived source manifests, evidence registry and historical Git revisions retain their original root-level path identities.

## Run from the repository root

```sh
python -m experiments.phase7e_replay quick
python -m experiments.phase7e_replay integrity --output-dir reports/phase7e
python -m experiments.phase7f_package verify
```

For individual CI groups, use `python scripts/run_research_checks.py regression` or `python scripts/run_research_checks.py formal`. The Phase 7A report can be generated with `python scripts/run_research_checks.py phase7a --output /tmp/phase7a_report.json`.

The [layout receipt](layout.json) records each original path, current path, Git blob and SHA-256 digest. The [compatibility runner](../scripts/run_research_checks.py) validates those identities and creates a temporary copy of tracked working-tree files, restoring the historical test paths **only inside that workspace**. The archived manifest checkers therefore continue to check the exact original path and source bytes, including the Phase 7C and 7D test hashes.

Use the documented runner rather than direct root-level unittest discovery or direct execution of the relocated modules; some original modules depend on their former location. Historical phase-specific commands in archived reports remain valid at their named Git revisions. Full historical replay still uses the pinned commits in the original replay protocol.

No frozen protocol, model, dataset, solver result, test assertion or archived manifest was changed by this layout adjustment. The validation engine stays at the repository root to preserve its established import and command-line interface.
