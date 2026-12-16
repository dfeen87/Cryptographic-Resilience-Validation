# Phase 19A Reproducibility Guide

## Environment Isolation

Phase 19A dependencies are intentionally isolated from the zero-dependency core `crv` SDK. Create an isolated virtual environment (Python 3.12 recommended for the pinned wheels):

```sh
python3 -m venv /tmp/phase19a-venv
source /tmp/phase19a-venv/bin/activate
python -m pip install -r experiments/phase19/phase19a/requirements.txt
```

## Integrity & Replay Commands

From the repository root:

```sh
sha256sum -c experiments/phase19/phase19a/SHA256SUMS.txt
python experiments/phase19/phase19a/run_phase19.py --out /tmp/phase19a_run1.json
python experiments/phase19/phase19a/run_phase19.py --out /tmp/phase19a_run2.json
cmp /tmp/phase19a_run1.json /tmp/phase19a_run2.json
python experiments/phase19/phase19a/phase19_diff_verify.py
```

Alternatively, from the repository root via the top-level Phase 19 wrapper (once dependencies are active in the environment):

```sh
python3 experiments/phase19/replay.py --with-phase19a
```

## Registered PRNG Streams

All stochastic and randomized draws use `numpy.random.Generator(PCG64(seed))` as specified in `seed_manifest.json`:

- `17081`: 600 MILP runs (`6` capacities x `100` runs)
- `19003`: 2,200 5-obligation ablation runs (`11` configurations x `200` runs)
- `19004`: 1,500 stochastic cluster runs (`5` regimes x `30` clusters x `10` runs)
- `19005`: 100 LP partial-distinguishability robustness instances
- `19006`: 500 `w_max` slack sufficiency and EDF/MILP checks
- `19007`: 200 unrestricted Conjecture C.1/C.2 counterexample trials
- `19008`: 10,000-permutation two-sample hypothesis tests
- `19009`: 10,000-resample cluster bootstrap 95% confidence intervals
