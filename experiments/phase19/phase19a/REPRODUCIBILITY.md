# Phase 19A Reproducibility Guide

## Environment & Cross-Version Determinism

Phase 19A dependencies are isolated from the zero-dependency core `crv` SDK. Archived `evidence_phase19.json` is generated under the exact pinned environment in `requirements.txt`:

```sh
python3 -m venv /tmp/phase19a-venv
source /tmp/phase19a-venv/bin/activate
python -m pip install -r experiments/phase19/phase19a/requirements.txt
```

**Note on HiGHS witness tie-breaking across SciPy versions:** `solve_indivisible_milp` uses `scipy.optimize.milp` (`maximize_migrated_claim_count`, `mip_rel_gap=0.0`). On degenerate instances where multiple optimal schedules attain the same maximum claim count `opt_completed`, `scipy 1.12.0` (HiGHS 1.6, pinned here) and newer releases (e.g. `scipy 1.18.0` / HiGHS 1.12) produce the exact same solver-invariant `invariant_milp_sha256` (`782f529c3556fc76a0f67174391a77533fa13c8aa4b7ea272bfb3ce1b2621101`) and pass `phase19_diff_verify.py`, while witness-specific `milp_assignments` and `witness_migrated_weight` can select different valid optimal witnesses. Byte-identical archive reproduction (`bf5a60414c99243ecf77f6d47137902ed32cffb5e302ff4b48e3520b08c82317`) requires the pinned `requirements.txt` solver stack (`numpy==1.26.3`, `scipy==1.12.0`, `networkx==3.4.2`).

## Integrity & Replay Commands

From the repository root using the pinned virtual environment:

```sh
sha256sum -c experiments/phase19/SHA256SUMS.txt
sha256sum -c experiments/phase19/phase19a/SHA256SUMS.txt
python3 experiments/phase19/replay.py --with-phase19a
```

`replay.py --with-phase19a` executes:
1. Full SHA-256 manifest verification (`experiments/phase19/SHA256SUMS.txt` and `experiments/phase19/phase19a/SHA256SUMS.txt`).
2. Track A stdlib `phase19_appendix_checks.py` twice in isolation and byte-exact match against `phase19_appendix_evidence.json`.
3. Track B `run_phase19.py` twice in isolation, consecutive byte-exact comparison, byte-exact match against archived `evidence_phase19.json`, and `phase19_diff_verify.py` (`14/14` independent checks, `20/20` regressions, `10/10` mutants, `600/600` returned schedule-feasibility & solver-reported optimality checks, `100/100` fresh DP-vs-MILP checks).

## Registered PRNG Streams (`PCG64`)

Track B is a separately implemented supplementary campaign (not an exact replay of earlier exploratory Gemini experiments):

- `17081`: 600 MILP runs (`6` capacities x `100` runs)
- `19003`: 2,200 Theorem A.4 bounded state-based diagnostic ablation runs (`11` configurations x `200` runs)
- `19004`: 1,500 i.i.d. stochastic runs grouped into `5` regimes x `30` synthetic statistical clusters x `10` trials (zero within-cluster correlation)
- `19005`: 100 LP partial-distinguishability robustness instances
- `19006`: 500 `w_max` slack sufficiency and EDF/MILP checks
- `19007`: 200 unrestricted Conjecture C.1/C.2 counterexample trials
- `19008`: 10,000-permutation two-sample hypothesis tests
- `19009`: 10,000-resample bootstrap 95% confidence intervals on synthetic cluster means
- Verifier independent seed `random.Random(19999)`: 100 fresh DP-vs-MILP cross-check instances in `phase19_diff_verify.py`
