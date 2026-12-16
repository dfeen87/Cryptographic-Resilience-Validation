# Phase 19A Corrective Qualification Audit

**Classification:** Proposed / Modeled. Supplementary computational qualification outside the frozen Phase 17C (`v1.7.1`) and Phase 18 (`v1.8.0`) baselines and outside the V3 manuscript's zero-dependency Appendix A Table 19 checks (`experiments/phase19/phase19_appendix_checks.py`).

## Scope & Anti-Inflation Boundaries

- **Preserved frozen baselines:** `verification/phase17/` (`v1.7.1`, commit `d339002fced187a5980116421450bad8b8cf4e3b`), `experiments/phase18/` (`v1.8.0`, release commit `8b7f4fc9c41287136bc9679c8bfe0b3b0cfeaa12`), all 22 JSON schema `1.0.0` contracts, and companion `btc_pq_containment` (`0.1.0`) are untouched.
- **Zero core runtime dependencies:** `numpy==1.26.3`, `scipy==1.12.0`, and `networkx==3.4.2` are confined strictly to `experiments/phase19/phase19a/requirements.txt`. The core `crv` SDK remains zero-dependency.
- **Explicit non-claims:** Phase 19A does **not** establish Tier E7 Bitcoin Core implementation correspondence, native Layer-1 post-quantum security, or production custody assurance.

## Corrective Findings Verified in `evidence_phase19.json`

1. **Divisible vs. indivisible migration separation (CE1 & 600 MILP runs):**
   - Contiguous interval cuts and NetworkX max-flow solve the divisible relaxation exactly, but fail to guarantee indivisible completion. On CE1 (`w=(2,2,2)`, `r=(1,1,1)`, `d_mig=(2,2,2)`, `kappa=(3,3)`), divisible flow routes `6/6` weight units while the exact HiGHS MILP (`maximize_migrated_claim_count`) certifies an indivisible maximum of `2/3` claims.
   - Across `600` certified-optimal MILP runs (`status == 0` on `600/600` runs; `kappa in {5, 8, 9, 10, 11, 12}` with actual headroom ratios `1.00x–2.40x` and actual congestion retention ratios `0.600, 0.625, 0.556, 0.600, 0.636, 0.583`), congested `kappa_9` drops to `27/50` indivisible complete vs. `34/50` divisible feasible (lower than `kappa_8`'s `28/50` indivisible because integer rounding yields `5/9 = 0.556 < 5/8 = 0.625`).
2. **EDF non-optimality without `w_max` slack (CE2 & 500 slack trials):**
   - On CE2 (`r=(2,1,2,1,1,2)`, `d_mig=(3,2,2,3,2,2)`, `w=(4,2,2,4,2,2)`, `kappa=(7,7,7)`), both 4-step non-blocking skipped-item `EDF-asc` and `EDF-desc` complete `5/6` claims, while exact MILP / exhaustive enumeration certifies `6/6` completion via exactly `2` schedules: `(3,1,2,1,2,2)` and `(3,2,2,1,1,2)`.
   - Over `500` seeded candidates (`PCG64(19006)`), all premise-satisfying common-release instances under Theorem A.10 / Eq. (A.29) achieve `0` EDF violations.
3. **Empty effective window rejection:**
   - Any claim with `d_mig_i < r_i` (witnessed by `r_i=2, Delta_i=2, c_fin_i=1 => d_mig_i=1`) is rejected prior to optimization.
4. **Exact ownership, containment, and distinguishability separations:**
   - Theorem A.5: per-claim coverability does not eliminate joint worst-case loss (`C_val^wc = 0.5 > 0` for uniform `(0.5, 0.5)`, `0.3 = 1 - p_val` for `(0.7, 0.3)`).
   - Theorem A.7 triangle overlap (`D1={a,b}, D2={b,c}, D3={a,c}`): primal/dual LP confirms `tau* = nu* = 3/2`, `V*(r) = (2/3)(1-r)`, `W_i = 1 - r - mu_o(D_i) = (1/3)(1-r)`, whereas deterministic binary refusal `r in {0, 1}` attains at most `0`.
   - Proposition A.8 partial distinguishability (`P1=(4/5, 1/5), P2=(2/5, 3/5), r=0`): exact LP minimax is `2/3` (strictly below the TV bound `7/10`).
5. **5-obligation ablation & Obligation 3 state correspondence (`2,200` runs):**
   - Evaluates `O1..O5` simultaneously on every run (`1,565` all-pass, `635` union failure), matching the exact 31-subset alternating inclusion–exclusion sum (`635 == 635`).
6. **Clustered stochastic tail risk (`1,500` runs across `5` regimes x `30` clusters x `10` runs):**
   - `shared_root_tail` exhibits a low delay-breach rate (`25/300 = 8.33%`, near `baseline` `17/300 = 5.67%`) yet produces the highest `CVaR95` (`0.7523`, exceeding `severe_congestion`'s `0.7057` despite `115/300 = 38.33%` breaches).

## Independent Verification Summary

`phase19_diff_verify.py` does not import `phase19_kernel.py` and independently checks `SHA256SUMS.txt`, the canonical digest, all `13/13` verification checks, all `16/16` regression assertions, and all `8/8` mutation witnesses (`M1–M8`) without trusting exported status booleans.
