# Phase 19 — Conditional Legacy-Network Continuity Qualification

**Release candidate:** v1.9.0. **Normative manuscript:** *Two-Strand Ledger–Wallet Pairing V4.2*. **Classification:** Proposed / Modeled; supplementary computational qualification, not specification completeness, formal Bitcoin Core implementation correspondence (Tier E7), temporal-liveness verification, native Layer-1 post-quantum security, or production custody assurance. See [FINAL_QUALIFICATION_REPORT.md](FINAL_QUALIFICATION_REPORT.md).

Frozen prior baselines remain untouched:
- Phase 17C (`v1.7.1`, commit `d339002fced187a5980116421450bad8b8cf4e3b`) in `verification/phase17/`
- Phase 18 (`v1.8.0`, release commit `8b7f4fc9c41287136bc9679c8bfe0b3b0cfeaa12`, candidate commit `e24fca5ac72c7be8242d46997a5b847964b3524d`) in `experiments/phase18/`
- All 22 JSON schema `1.0.0` contracts and companion `btc_pq_containment` (`0.1.0`)

## Two Cleanly Separated Tracks

### Track A — Zero-Dependency Appendix A Bounded Checks (`experiments/phase19/`)

Uses only the Python standard library (`random.Random`, `fractions.Fraction`, `itertools`, `functools.lru_cache`, `json`, `hashlib`) to verify every check in Appendix A Table 19 of *Two-Strand Ledger–Wallet Pairing V4.2*:

- [phase19_appendix_checks.py](phase19_appendix_checks.py) and [phase19_appendix_evidence.json](phase19_appendix_evidence.json):
  1. Exhaustive `81` unit deadline profiles (`M=4, H=3, kappa=(1,1,2)`, Theorem A.3): `81/81` 3-way agreement (`27` feasible, `54` infeasible).
  2. `500` seeded weighted interval-cut instances (`Random(191216)`): `0` mismatches against exact recursive memoized weight-unit oracle (Theorem A.9).
  3. `500` seeded unit release-window instances (`Random(191216)`): `0` mismatches across interval cuts, exact assignment, and EDF.
  4. `500` sampled capacity-slack candidates (`Random(191217)`, Theorem A.10 / Eq. A.29): `164` instances satisfy the clipped sufficient-capacity condition (`137` unclipped), with `0` violations across both non-blocking `EDF-asc` and `EDF-desc` on those `164` instances.
  5. Counterexamples `CE1` (`6/6` divisible vs `2/3` indivisible), `CE2` (`5/6` EDF-asc & EDF-desc failure vs `2` exact feasible schedules `(3,1,2,1,2,2)` and `(3,2,2,1,1,2)`), and empty effective window rejection (`d_mig = 1 < r = 2`).
  6. Exact rational witnesses for Theorem A.5 (`1/2`, `3/10 = 1 - p_val`), Theorem A.7 (`tau* = nu* = 3/2`, `V*(r) = 2/3*(1-r)`, deterministic `0`), Proposition A.8 (`TV` bound `7/10` vs exact minimax `2/3`), Proposition A.11 (`(1,0)`/`(0,1)` vs `(0,0)`), and Section A.10 (`3/10` CVaR, `53/450` triangular-jitter mixture).

Reproduce Track A from the repository root with zero third-party dependencies:

```sh
sha256sum -c experiments/phase19/SHA256SUMS.txt
python3 experiments/phase19/replay.py
```

### Track B — Separately Implemented Supplementary Phase 19A Campaign (`experiments/phase19/phase19a/`)

Track B is a **separately implemented supplementary computational campaign** (outside V4.2 Appendix A Table 19 stdlib checks, outside frozen Phase 17C/18 baselines, and **not** an exact reproduction of earlier exploratory Gemini experiments). Scientific dependencies (`numpy==1.26.3`, `scipy==1.12.0`, `networkx==3.4.2`) are confined strictly to [phase19a/requirements.txt](phase19a/requirements.txt):

- `600/600` solver-reported optimal HiGHS MILP runs (`scipy==1.12.0`, `maximize_migrated_claim_count`, `mip_rel_gap=0.0`) across `kappa in {5, 8, 9, 10, 11, 12}` (`1.00x–2.40x` headroom, `0.600–0.583` actual congestion retention), corroborated by independent schedule-feasibility checks on all `600` returned schedules and `100/100` independent DP-vs-HiGHS checks on smaller instances (`Random(19999)`).
- `2,200` runs in a bounded state-based diagnostic model of Theorem A.4's five continuity obligations (distinguishing single-snapshot quorum availability from eventual finalization), separating `checkpoint_corrupted`, `ownership_ambiguity`, `authorization_violation`, `state_integrity_violation`, `deadline_failure`, `intervention_failure`, and `operational_freeze`, with exact 31-subset same-run inclusion–exclusion (`573 == 573`), `3` architectural redundancy witnesses (`O1,O3,O5`), `1` non-adversarial execution witness (`O2`), and `1` valid `w_max` slack non-necessity counterexample (`O4`).
- `1,500` i.i.d. stochastic runs (`5` regimes x `30` synthetic statistical clusters x `10` trials; zero within-cluster correlation by construction), with core breach/CVaR95/Welch/Fisher/lower-CI checks independently reconstructed in `phase19_diff_verify.py` (`C10`) and remaining intervals/permutation reproduced via byte-exact primary replay.
- Strictly independent differential verifier [phase19a/phase19_diff_verify.py](phase19a/phase19_diff_verify.py): `14/14` checks, `20/20` regressions, `10/10` mutation witnesses (`M1–M10`), and `100/100` fresh DP-vs-HiGHS cross-checks (`Random(19999)`).

See [phase19a/REPRODUCIBILITY.md](phase19a/REPRODUCIBILITY.md), [phase19a/CORRECTIVE_AUDIT.md](phase19a/CORRECTIVE_AUDIT.md), and [FINAL_QUALIFICATION_REPORT.md](FINAL_QUALIFICATION_REPORT.md).
