# Phase 15A — Independent Scientific Qualification and Adversarial Verification Report

**Research:** *Beyond Cryptographic Failure: Mathematical Foundations of Distributed Quantum-Threat Containment*  
**Author Under Audit:** Don Michael Feeney Jr. (Information Physics Institute)  
**Target Branch / Baseline:** `feat/phase11-quantum-containment` (`a953491b3b31c53f0120c8fc469bb358d3238e02`)  
**Audit Branch:** `feat/phase15a-qualification`  

---

## 1. Executive Verdict

This Phase 15A audit subjected the Phase 11 artifacts, Phase 14 computational ledgers, revised manuscript guarantees, and four constructive open targets to independent clean-room re-implementation, adversarial falsification, complexity-theoretic analysis, Z3 (`4.16.0`) SMT checking, and Lean `4.19.0` theorem proving.

**Summary determination:**
1. **Core theorems survive independent adversarial testing with zero theorem refutations.** Across all eight clean-room computational campaigns (`A`–`H`) executed in [run_phase15a.py](run_phase15a.py), **zero** genuine mathematical theorem violations were found when stated hypotheses hold cleanly.
2. **Primary reproducibility blocker is upstream provenance, not mathematical falsity.** All four Phase 11 JSON files replay byte-for-byte (`PYTHONHASHSEED=1` and `2`), and both Phase 14 JSON ledgers match their Section 10.2 SHA-256 digests and reconcile internally to the exact integers `(129,288 instances; 199,659 comparisons/agreements; 0 final discrepancies; 24,715 infeasible)`. However, **none of the 11 Phase 14 Python source files, `requirements_phase14.txt`, or `SHA256SUMS.txt` are present** on disk or in the repository, blocking source-level replay of original Phase 14 scripts.
3. **Constructive and scope discoveries reshape three major claims:**
   - **Greedy Renewal Dominance:** **True & proved (Lean 4 + Z3 + exhaustive check)** for homogeneous `d = 1` maintenance (both overlap and immediate revocation); **False** under `d ≥ 2` (`(16, 4)` `d=2` revoc: greedy `w_0=9` starves at `t=1` while `[8,0]` survives) and under heterogeneous `d = 1` lane pricing.
   - **Exact Finite-Horizon Reactive Optimality (`OPT = min(C_static, J)`):** **True & proved (Lean 4 forcing lower bound + Z3 + 11,880 games)** for **every** admissible finite horizon `N ≥ 2` under Theorem 13g's hypotheses, tightening the sufficient condition from `N ≥ k J` down to `N ≥ (k - 1) J + 1 ↔ C_static ≥ J`.
   - **General Asynchronous Disjoint-Domain Renewal (`1 ≤ b ≤ m - 2`):** Schedule safety verification is **strongly co-NP-complete** (reduction from Independent Set of size `b`, equal domain sizes `s_d = 4N`); `N = 2` optimization (`cost ≤ 0`) is **co-NP-complete** (reduction from Equal-Cardinality Partition); and even with `m = 3, b = 1, N = 3` and **unit loads**, synchronized vs asynchronous optimal cost exhibits an **infinite multiplicative gap** (`async = 0`, `sync = M`).
   - **Multi-Step Maintenance (`d ≥ 2`) & Nonperiodic Schedules:** Proved necessary thresholds `R ≥ d` (immediate revocation) and `R ≥ 2d` (overlap, for `R < n, S < n`, Lean 4 + Z3), and refuted naive steady-state relaxation `(1 + R/d)(S - R) ≥ n` at `(d=2, R=3, S=6, n=8)`. A zero-truncation Pareto solver proves Campaign E's balanced cyclic `d = 2` bounds `(20, 23, 52, 57)` at `b = a = 1` are **strictly suboptimal** against irregular/gapped schedules, which lower minimal lane counts to **`(16,4)` (`-4`), `(20,6)` (`-3`), `(48,28)` (`-4`), and `(52,31)` (`-5`)**, plus `d = 3` **`(20,5)`** (`[8,1,1]`).
4. **Targeted defects & manuscript errata require surgical corrections** (Section 6), notably Page 38 Section 3.18 (`q = 4` typo vs `q = 6`), JSON `PHASE14_RAW_RECORDS.json` `windows` omission in `explicit_partial_match_interleaving_witness`, Page 32 Section 3.15 `(4,1,1,1)` implicit `P = 0` condition, and the previously documented Campaign E capped-BFS ghost-edge bug (`59` historical discrepancies reproduced independently).

---

## 2. Reproducibility, Provenance & Evidence Integrity Audit

### 2.1 Checksum & Clean-Replay Verification

| Artifact | Verification Result | SHA-256 Digest |
|---|---|---|
| [experiments/phase11/RESULTS.json](../phase11/RESULTS.json) | Matches Table 10 & replays byte-exact (`PYTHONHASHSEED=1,2`) | `889a628c3ba2fd7a28b3b4adb52009215ddf2a69ddaf176b54dbcbe23fdedffb` |
| [experiments/phase11/EXTENSIONS.json](../phase11/EXTENSIONS.json) | Matches Table 10 & replays byte-exact (`PYTHONHASHSEED=1,2`) | `7e7b5bddbf98074e92e97c864b2c631591fe048a70b6e3b9bfe321a9b9940c23` |
| [experiments/phase11/DUAL.json](../phase11/DUAL.json) | Matches Table 10 & replays byte-exact (`PYTHONHASHSEED=1,2`) | `633d23d71f14702e68c35a6632f494d18f2d6a970c193a032e5d8b5ce3d12300` |
| [experiments/phase11/REGTEST.json](../phase11/REGTEST.json) | Matches Table 10 & passes `unittest` (`23/23 OK`) | `0270eea2da70904422c97e13a17a7a9c02ff9a2b30defdcce4d6dba58642c620` |
| `~/Desktop/PHASE14_COMPUTATIONAL_QUALIFICATION_RESULTS.json` | Matches Section 10.2 digest | `97a361f2187bc96e2003ea057cb82a8586790a3e2be73d1118cbd3f001af8ef3` |
| `~/Desktop/PHASE14_RAW_RECORDS.json` | Matches Section 10.2 & internal ledger digest | `cc2e7212c47e640eab8faae77a83967d9a528dc8b0dee8c2998e5fe189d4a3f` |
| 11 Phase 14 `.py` files + `requirements_phase14.txt` + `SHA256SUMS.txt` | **MISSING ON DISK & REPO** (declared in JSON, unverified against source) | Unverifiable due to missing files |

### 2.2 Arithmetic Count Reconciliation & Configuration Multiplicity Audit

Reconciling `PHASE14_COMPUTATIONAL_QUALIFICATION_RESULTS.json` (`reconciled_per_campaign_counts`) against `PHASE14_RAW_RECORDS.json` (`reconciled_campaign_counts`) confirms exact identity (`rc == raw_rc`) summing to `129,288` generated/executed instances, `199,659` comparisons/agreements, `0` final discrepancies, `24,715` infeasible instances, and upper 95% Clopper-Pearson confidence bound `1 - 0.05^(1/199659) ≈ 1.5004e-05` (reported `1.5e-05`).

Crucially, **199,659 comparisons are NOT 199,659 independent mathematical structures**. Auditing multiplicity separates unique mathematical configurations from derived evaluation queries:

| Campaign | Reported Instances | Reported Comparisons | Unique Configurations / Distributions | Exact Decomposition & Audit Finding |
|---|---:|---:|---:|---|
| **A** | `15,312` | `19,824` | `≤ 15,312` | `512` baseline + `4,000` hypergraphs + `5,000` truncated + `2,800` Prop C + `3,000` U1a = `15,312`. **Residual gap:** `19,824 - 15,312 = 4,512` extra checks vs `4,676` claimed P12-10 circuit checks leaves `164` checks unattributable without missing `campaign_a_containment.py`. |
| **B** | `47,768` | `47,768` | `19,096` | `4,096` `(G, M)` pairs × `8` subsets `S` (`32,768`) + `15,000` randomized = `47,768`. Note exact `4,096` `(G, M)` pairs carry repeated `S` evaluations. |
| **C** | `10,000` | `11,602` | `3,800` | Instances: `1,800 × 4` (GF(2) across `K=1..4`) + `400 × 3` (GF(3) across `K=1..3`) + `600` partial + `1,000` nonlinear = `10,000`. Comparisons: `8,400 + 3,200 + 2 = 11,602`. |
| **D** | `32,280` | `56,280` | `20,280` | Instances: `280` + `8,000` (Prop A) + `8,000` (Dedekind SA+R4) + `16,000` (Sites SA+R4) = `32,280`. Comparisons: `280 + 32,000` (`4` regimes × `8,000`) + `8,000 + 16,000 = 56,280`. |
| **E** | `13,436` | `13,436` | `~1,465 + 657×18` | `1,604` threshold scans (`136+136+666+666`) + `6` cyclic witnesses + `11,826` (`657` `(n,q)` pairs × `18` `(b,a,sem)` configs) = `13,436`; `59` historical BFS discrepancies preserved. |
| **F** | `2,725` | `2,950` | `2,725` | `1,512` baseline + `1,200` extended + `13` phase curve points = `2,725`; `+ 225` threshold policy checks = `2,950`. |
| **G** | `3,764` | `3,964` | `3,764` | `1,200` selective + `150` Thm 13h + `400` Thm 13i + `2,000` Thm 13j + `14` witnesses = `3,764`; `+ 200` decoupled `b=m-1` checks = `3,964`. |
| **H** | `4,003` | `43,835` | `4,003` distributions | `2,021` `n=3` distributions × `7` nonempty subsets + `1,979` `n=4` distributions × `15` nonempty subsets = `43,832` subset evaluations + `3` Section 3.14 witnesses = `43,835`. |

### 2.3 Shared-Dependency Audit

To eliminate circular verification where reference code reuses the same structural simplification as the theorem under test, the Phase 15A suite (`experiments/phase15a/`) constructs **independent ground-truth oracles** cleanly separated in [common.py](common.py), [verify_campaigns_a_d.py](verify_campaigns_a_d.py), and [verify_campaigns_e_h.py](verify_campaigns_e_h.py):
- **Campaign A:** Exhaustive world/fiber rank-deficit enumeration (`thm1_forward_reference`, `prop_c_source_fiber_exact`, `u1a_forward_fiber_exact`) verified directly against Hall / quotient / sequential fiber criteria with zero shared DP or RREF code paths.
- **Campaign B:** Brute-force minimum over all independent sets (`brute_force_d_R`) verified against Edmonds unweighted matroid intersection (`edmonds_matroid_intersection` with explicit König/Hall partition certificate `verify_minmax_cert=True`). Note shared GF(`p`) RREF helper only serves as the underlying linear rank oracle, not the quotient reduction logic itself.
- **Campaign C:** Full game-tree expectimax DP (`exact_expectimax_tree`) over `worlds` verified against `prop_d_formula`.
- **Campaign D:** Brute-force check over all candidate `q ∈ {1..n}` and all `166` Dedekind monotone families (`enumerate_monotone_families_n4`) vs Prop A & Theorem 13e formulas.
- **Campaign E:** Zero-truncation Pareto-minimal frontier reachability (`pareto_arbitrary_one_step` / `exact_d_step_arbitrary_pareto`) AND direct lane-by-lane Kuhn bipartite matching (`verify_d_step_witness_bipartite`) over 80 steps vs Theorem 13f's `(W, p)` product condition.
- **Campaign F:** Exact belief-set minimax DP (`exact_reactive_minimax`) vs closed-form `min(C_static, J)`.
- **Campaign G:** Brute-force over all `(b` of `m)` compromises and all renewal schedules + bipartite matching (`max_bipartite_matching`) vs `theorem_8_selective_dp`, `thm13i_sync_dp`, `thm13j_brute_force`.
- **Campaign H:** Exact rational (`Fraction`) marginal/conditional Shannon & MAP `p_guess` computation vs Theorem 13d polymatroid inequalities.

---

## 3. Clean-Room Adversarial Testing Results & Minimized Counterexample Catalog

Clean-room reproduction via `python3 -I experiments/phase15a/run_phase15a.py --phase14-dir ~/Desktop` completed with **`all_discrepancies: 0`** and exact match on all stored witnesses:
- **Campaign A:** `512` baseline exact match (`{0: 247, 1: 231, 2: 33, 3: 1}`), `4,000` heterogeneous hypergraphs, `5,000` truncated matroid circuits (incl. `B_m=0` boundary where strict `< B_m+1` fails), `2,800` Prop C checks (`2,000` GF(2), `800` GF(3)), `5` U1a stored witnesses + manuscript 2-bit witness + `3,000` randomized U1a checks (`0` discrepancies).
- **Campaign B:** All `32,768` GF(2) baseline triples (`max_err_hist = {0: 567, 1: 3232, 2: 296, 3: 1}`), `1,300` randomized GF(`2, 3, 5`) checks, `5` degenerate zero-loop/empty-`S` edge cases (`0` discrepancies).
- **Campaign C:** `1,040` Prop D linear comparisons (`800` GF(2), `240` GF(3)), `5` partial-match collapse witnesses, 5-world interleaving witness (`1` vs `4/5` vs `3/5` once `windows=[[0],[0],[],[]]` is restored), plus adversarial **time-gated capture ablation** (`best_gated = 3/4 < 1`).
- **Campaign D:** `4,000` Prop A comparisons (`1,000 × 4` regimes), `1,000` Dedekind `n=4` evaluations (`500` instances × SA+R4 over all `166` monotone families), and `(4,1,1,1)` site witness audit (`P=0` required).
- **Campaign E:** `1,604` threshold scans reproducing exact minima `(12,3), (14,4), (30,18), (32,19)`, `11,826` `(n,q,b,a,sem)` grid points (`1,030` feasible, `2,846` quadratic integrality gaps), `6` cyclic witnesses + correlated `a=2` witness `(15,5)`, AND exact reproduction of the **59 historical capped-BFS discrepancies** at `n=29, q=18, R4 overlap, max_states=400` (`expanded_nodes=56`, buggy `adj` ghost edge returns `True`, corrected returns `False`).
- **Campaign F:** `1,512` baseline games (`1,402` meeting `N ≥ k J`; all `1,512` satisfying `OPT = min(C_static, J)`), `13` μ-phase-transition points, extended in constructive audit across `10,368` games (`k=2..5, N=2..12`, including `360` intermediate horizons `N < k J, C_static ≥ J`) with `0` discrepancies.
- **Campaign G:** `4` manuscript selective fixtures, Page 38 `q=4` infeasibility vs `q=6` (`66` vs `56`), `300` randomized selective DP brute-force checks, `150` Theorem 13h Vertex Cover reductions, `500` Theorem 13j non-uniform reuse trials (including `c_t=0` trailing steps), `5` open-regime `m=3, b=1` witnesses (`0` discrepancies).
- **Campaign H:** All `3` Section 3.14 witnesses (mixture triple, min-entropy submodularity failure `{000,001,010,100}`, spiked 256-symbol distribution) plus `1,000` randomized finite distributions across `n ∈ {3, 4}` (`0` Shannon polymatroid violations; explicit min-entropy submodularity counterexamples).

### Classification of All Discovered Anomalies (Machine-Readable in [COUNTEREXAMPLES.json](COUNTEREXAMPLES.json))

| ID | Category | Minimized Witness & Classification |
|---|---|---|
| `ERR_PAGE38_DECOUPLED_Q4_TYPO` | **Manuscript Typo** | Section 3.18 Page 38 states `n=6, q=4, b=1`, prices `(1,1,100),(10,10,10)`, free prefix `2`, `async=56, sync=66`. At `q=4`, `k_i = 1` and `3+1 ≥ 4` is **infeasible at `t=0`**. Correct parameter is **`q=6`** (`k_i = 3`, free prefix `2`, `async=56, sync=66`). Note Phase 14 JSON also omitted `q`. |
| `ERR_JSON_PARTIAL_MATCH_WINDOWS_OMISSION` | **Artifact Omission** | `PHASE14_RAW_RECORDS.json` `explicit_partial_match_interleaving_witness` omits `"windows": [[0],[0],[],[]]`. Without it, `binary_interleaved = 4/5` rather than `3/5` (matching Page 52 prose once restored). |
| `DEFECT_CAMPAIGN_E_CAPPED_BFS_GHOST_EDGE` | **Software Bug** (Historic) | Campaign E's initial `max_states=400` BFS appended `adj[st].append(nxt)` before checking `len(seen) >= max_states`, leaving zero-outdegree ghost vertices exempt from backward Kahn peeling (`n=29, q=18, R4 overlap`: `expanded_nodes=56`, buggy=`True`, exact=`False`). Not a Theorem 13f flaw. |
| `ABL_PROP_D_TIME_GATED_CAPTURE` | **Hypothesis Ablation** | Violating Prop D's "all minimizing captures can precede submissions" via time-gated bit capture (`cap=[0,1]`, `K=2, d*=1`) drops optimal success probability from `1` to `3/4`. |
| `ABL_SITE_4111_MOBILE_CAPTURE` | **Scope Clarification** | Page 32's `(4,1,1,1)` 2-distinct-sites monotone policy survives compromised site `b=1` (`P=0`), but **fails** if a mobile capture `P=1` is present (reaching 2 sites: e.g. `{4}` + lane `5`). |
| `CEX_D2_GREEDY_FAILURE` | **Boundary Refutation** | Greedy maximal oldest-first batching fails at `d=2`: `(16,4,b=1,a=1,revoc)` greedy `w_0=9` starves at `t=1` (`3 < 4`), whereas `[8,0,8,0]` survives forever. |
| `CEX_D2_BALANCED_CYCLIC_SUBOPTIMAL` | **Constructive Tightening** | Campaign E balanced cyclic `d=2` bounds `(20,23,52,57)` at `b=a=1` are strictly improved by irregular/gapped schedules to `(16,20,48,52)`. |
| `CEX_ASYNC_SYNC_INFINITE_GAP_OPEN_REGIME` | **Unbounded Separation** | At `m=3, b=1, N=3` with **unit loads** `loads=[1,1,1]`, `q=6`, prices `[[0,0],[0],[M,M,M]]`: `OPT_async = 0`, `OPT_sync = M` (`ratio = ∞`). |

---

## 4. Constructive Mathematical Investigation: Complete Proofs & Findings

### 4.1 Greedy Renewal Dominance (Homogeneous `d = 1` vs `d ≥ 2` & Weighted Lanes)

**Theorem 1 (Greedy Oldest-First Dominance for Homogeneous `d = 1`).**  
*Consider homogeneous unit-step maintenance (`d = 1`) with any initial monotone online age-suffix state `s^{(0)}`, time-varying safety and offline capacity limits `(R_t, S_t)`, and arbitrary finite or infinite horizon `T`. For feasibility survival (maximizing horizon survival and minimizing residual staleness vector `s^{(T)}` componentwise), selecting the maximal legal oldest-first renewal batch `w^*_t` at every step dominates every admissible renewal sequence.* *(If homogeneous uniform per-lane step prices `p_t ≥ 0` are nonincreasing over time, delaying unnecessary renewals can reduce cumulative spend while preserving feasibility; dominance holds unconditionally for feasibility survival and staleness minimization.)*

**Proof (Formalized in Lean 4 as `greedy_dominates_step` & `greedy_dominates_horizon`).**  
1. Represent state at step `t` by `s(j) = # lanes not renewed during the last j steps` (`s(0) = n`, `s(j)` nonincreasing). By Hall's theorem on `[t - r + 1, t]`, maximum matching `m(out) ≤ r` iff `matchLe r out := ∃ j ≤ r, out(j) ≤ r - j`.
2. Renewing any `w` lanes reduces `s(j)` to `out(j) ≤ s(j)` with `s(j) - out(j) ≤ w` (i.e., `s(j) - w ≤ out(j)` for all `j`), and oldest-first renewal achieves the componentwise minimum `out^*(j) = s(j) - w`. Hence if `out` passes matching bound `≤ r`, `out^*` passes `≤ r` (`oldest_dominates_match`), and monotonicity `s_1 ≤ s_2` implies `legalBatch s_2 w → legalBatch s_1 w` (`legalBatch_mono_state`).
3. For fixed state `s`, the set of legal oldest-first batch sizes `w` is downward-closed in `S`: if `w_1 ≤ w_2` and `w_2` is available (`w_2 + m(out^*_{w_2}) ≤ S`), then `w_1 + m(out^*_{w_1}) ≤ S` (`avail_downward_closed`), and under immediate revocation safety is upward-closed in `w`, making legal `w` a contiguous integer interval `[w_min, w^*]` (`legalBatch_interval_revoc`, `legalBatch_downward_overlap`).
4. Choosing maximal `w^*` at `s_1 ≤ s_2` against ANY legal `w` at `s_2` ensures `w ≤ w^*` (by `legalBatch_mono_state` + maximality of `w^*`), so `nextS n w^* s_1 ≤ nextS n w s_2` componentwise (`nextS_monotone` + `greedy_dominates_step`). Induction on `t = 0..T` completes arbitrary-horizon feasibility dominance (`greedy_dominates_horizon`). $\square$

**Falsification of Extensions (`d ≥ 2` and Heterogeneous Lane Prices):**
- **Ablation `d = 2` (FALSIFIED):** At `n = 16, q = 4, b = 1, a = 1`, immediate revocation (`R = 2, S = 10`), step `t = 0` allows `w_0 ≤ 9` (`9 + min(7, 1) = 10 ≤ S`). Greedy maximal `w_0 = 9` leaves only `7` online lanes at `t = 1` (all still offline from `t=0`), giving `already_off + w_1 + min(7 - w_1, 2) = 9 + w_1 + min(7 - w_1, 2) ≥ 11 > 10` for all `0 ≤ w_1 ≤ 7` (**Z3 Obligation `[A2a]` `unsat`**). By contrast, non-greedy `[8, 0, 8, 0, ...]` maintains `8` online lanes of age `≤ 2` forever (**Z3 `[A2b]` `sat`** and 80-step Kuhn verification).
- **Ablation Heterogeneous `d = 1` Prices (FALSIFIED):** With distinct per-lane prices `c_1 ≠ c_2`, renewing an expensive oldest lane vs two cheaper younger lanes breaks state comparability.

---

### 4.2 Exact Finite-Horizon Reactive Optimality (`OPT = min(C_static, J)`)

**Theorem 2 (Exact Tightening of Theorem 13g for All Finite Horizons `N ≥ 2`).**  
*Under Theorem 13g's exact finite-horizon adversarial reactive game (`N ≥ 2, k ≥ 2, A, μ, φ ≥ 0`, with `OPT ≤ C_static := ⌊(N - 1)/(k - 1)⌋`):*
- *If `A < k`: `OPT = 0`.*
- *If `A ≥ k` and (`μ ≥ k - 1` or `A ≥ N`): `OPT = C_static` (silent or unrestricted bursts behave identically to oblivious worst-case timing).*
- *If `A ≥ k` and `0 ≤ μ ≤ k - 2` and `A < N`: defining `r := k - 1 - μ ≥ 1` and `J := 1 + ⌊(A + φ - k)/r⌋`, **for every** admissible finite horizon `N ≥ 2` (not only `N ≥ k J`),*
  $$\mathrm{OPT} = \min(C_{\mathrm{static}}, J).$$
  *In particular, reactive sensing strictly outperforms static resets (`OPT = J < C_static`) iff `C_static > J`, and matches static resets (`OPT = C_static`) whenever `N ≤ (k - 1) J` (`C_static ≤ J`) — closing the entire Theorem 13g gap `(k - 1) J + 1 ≤ N < k J`.*

**Proof (Lean 4 `cstatic_ge_iff`, `forced_resets_fit_horizon`, `reactive_forcing_lower_bound`; Z3 `[B1]`, `[B2]`).**  
- **Upper bound (`OPT ≤ min(C_static, J)`):** Static resets at steps `k - 1, 2(k - 1), \dots` take `C_static` resets (`static_reset_count_exact`). Resetting on every `r`-th alert until alerts stop achieves `≤ J` resets before `(A + φ - k)` false+real triggers force `r + μ + 1 = k` without breach (`round_forces_reset_window`), so `OPT ≤ min(C_static, J)`.
- **Lower bound (`OPT ≥ target := min(C_static, J)`):** Put `target := min(C_static, J)`. By integer division identity (`cstatic_ge_iff`), `target ≤ ⌊(N - 1)/(k - 1)⌋ ⟺ (k - 1) · target + 1 ≤ N` (`forced_resets_fit_horizon`).  
  Against any deterministic causal defender policy `π`, the adversary runs up to `target` adaptive rounds: in round `j ∈ {0, ..., target - 1}`, starting immediately at step `0` (or at the step of reset `j`), the adversary emits up to `r = k - 1 - μ` alerts (`y = 1`) followed by up to `μ` silent steps (`y = 0`), stopping round `j` as soon as `π` triggers a reset!
  - Either all `target` rounds trigger a reset, each taking at most `k - 1` steps, leaving `(k - 1) · target < N` steps used and forcing `≥ target` resets inside horizon `N`;
  - Or in some round `j ≤ target - 1`, `π` fails to reset across all `k - 1 = r + μ` steps of the round. Let `M_prev` be the total alerts emitted in rounds `0..j - 1`; then `M_prev ≤ (target - 1) r ≤ (J - 1) r ≤ A + φ - k`. By `allocTrue` counterfactual selection (absorbing up to `φ` alerts from prior rounds as false positives and none of prior round silent steps as captures, then executing all `r` alerts and `μ` silent steps of round `j` as genuine captures), the reachable belief before step `t_j + k - 1 < N` contains `(u = k - 1, a = (M_prev - min(M_prev, φ)) + k - 1, fn = μ, fp = min(M_prev, φ))`. Since `M_prev ≤ A + φ - k` and `k ≤ A`, we have `a + 1 ≤ A` (`reactive_counterfactual_budget`), causing deterministic breach at `t_j + k - 1 < N`!

*(Verified computationally across `1,512 + 10,368 = 11,880` games with `0` discrepancies, including `360` exact intermediate-horizon instances satisfying `(k-1) J + 1 ≤ N < k J`.)* $\square$

---

### 4.3 General Asynchronous Disjoint-Domain Renewal (`1 ≤ b ≤ m - 2`)

**Theorem 3 (Intractability and Unbounded Synchrony Penalty in `1 ≤ b ≤ m - 2`).**
1. **Strong co-NP-completeness of schedule safety:** Given domain sizes `(s_d)`, compromise budget `b`, threshold `q`, non-negative refresh profile `(nd[d][j])` of a candidate asynchronous schedule, and slot loads `(c_t)`, deciding whether the schedule is safe (`∀ B ⊆ [m], |B| = b`, Hall matching in `[0, t]` stays `< q - ∑_{d ∈ B} s_d`) is **strongly co-NP-complete**, even when all domains have **equal size `s_d = 4N`**, `1 ≤ b ≤ m - 2`, and all inputs are polynomial (`O(m N)`).
   *Proof:* Reduce from `IndependentSet(G, b)` on `G = (V, E)` (`|V| = m`, `b ≤ m - 2`). Set `N = |E| + 1`, `s_d = 4N`, `nd[d][0] = 4N`, `nd[d][j] = 4(N - j) - 1_{d ∈ e_{j-1}}` for `j = 1..N - 1` (using 1 additional refresh at step `j` for endpoints of edge `e_{j-1}`), loads `c_0 = 4(m - b) + 1`, `c_1 = ... = c_{N-2} = 4(m - b)`, `c_{N-1} = 2`, and `q = 4mN - 4(m - b) + 3`.  
   For `t < N - 1`, total load capacities + `D_B` are strictly `< q` (because `c_{N-1} = 2` is missing), so the unique possible breach step is `t = N - 1`. At `t = N - 1`, `j = 0` gives `D_B + ∑ c = 4bN + 4(m - b)(N - 1) + 3 = q - 4(m - b) + 0 < q`, while for `1 ≤ j ≤ N - 1` (`indep_set_reduction_exact` proved in Lean 4):
   $$D_B + \sum_{d \notin B} (s_d - nd[d][j]) + \sum_{i = j}^{N - 1} c_i = 4mN - 4(m - b) + 2 + |e_{j-1} \setminus B|.$$
   Thus adversary `B` breaches `≥ q` iff **every** edge `e_{j-1}` has at least one endpoint outside `B` (`|e_{j-1} \setminus B| ≥ 1`), which holds if and only if **no** edge has both endpoints inside `B` — i.e., `B` is an independent set of size `b` in `G`. (Conversely, if `B` contains both endpoints of some `e_{j-1}`, then `|e_{j-1} \setminus B| = 0` gives `D_B + mob = q - 1 < q` on step `j`, so `B` fails to breach.) Hence the schedule is safe iff `G` has no independent set of size `b`. Since all integers are bounded by `O(m^3)`, the problem is strongly co-NP-complete. $\square$
2. **co-NP-completeness of `N = 2` optimization (`cost ≤ 0`):** Reducing from Equal-Cardinality Partition (`2M`, `b = m/2`, `L = 2M + 1`, `s_d = 2L + a_d`, price `0` on `[r_d]` free slots and `1` otherwise where `r_d = L - a_d`), `cost = 0` schedule safety holds iff no equal-cardinality subset of size `b` sums to `M` (verified across `4` partition instances in `run_async_disjoint_audit`). Note that **if all domain sizes `s_d` are equal AND `N = 2` with unit loads**, `|D_B|` is constant over all `B`, collapsing the adversary to sorting domains—no `N = 2` separation can arise from equal domain sizes with unit loads (and `0` separations appeared in tested symmetric `[2,2,2]` / `[3,3,3]` `N = 3` unit-load grids).
3. **Unbounded Sync/Async Multiplicative Gap (Even Unit Loads):** With **heterogeneous** domain sizes `m = 3, b = 1, N = 3, q = 6`, **`loads = [1, 1, 1]`**, and prices `[[0, 0], [0], [M, M, M]]`:
   - `OPT_async = 0` (renew zero-cost lanes `d_0, d_1` across steps `1, 2`; **Z3 `[D1]` `sat`**);
   - `OPT_sync = M` (every uniform sync cap `τ ≥ 1` hitting `K + τ ≥ 3` forces ≥ 1 expensive `d_2` lane; **Z3 `[D2]` `unsat` for `< M`**).
   Thus `OPT_sync / OPT_async = ∞` even under unit loads in the minimal open regime `(m = 3, b = 1, N = 3)`. *(Verified alongside all `5` Campaign G `m=3, b=1` JSON witnesses.)*

**Open Conjectures for Future Work:** Tight additive/multiplicative approximation ratio of `OPT_sync / OPT_async` under **uniform** domain sizes `s_1 = \dots = s_m` across `N ≥ 3`, and parameterized (`b`-FPT) exact dynamic programming complexity over general `N`.

---

### 4.4 Multi-Step Maintenance (`d ≥ 2`) and Nonperiodic Schedules

**Theorem 4 (Exact Necessary Conditions and Strict Suboptimality of Balanced Cyclic `d = 2` Schedules).**
1. **Necessary Safety Bounds:**
   - Under `d`-step immediate revocation (`d ≥ 1`) with `S < n` (`n - q - b - a < n`, i.e., `q + b + a ≥ 1`), feasibility requires **`R ≥ d`** (`multistep_revoc_min_R` proved in Lean 4 + Z3 `[E1a]`: at `t = d - 1`, `off = W` and `m_out = min(n - W, d)` force `min(n - W, d) = d ≤ R` since `W + (n - W) = n > S`).
   - Under `d`-step overlap (`d ≥ 1`) with `R < n` and `S < n`, feasibility requires **`R ≥ 2d`** (`multistep_overlap_min_R` proved in Lean 4 + Z3 `[E1b]` via strong induction on the right-closed Hall bottleneck index `j` across steps `R` and `u + d`).
   - *Counterexample to naive steady-state relaxation `(1 + R/d)(S - R) ≥ n`:* Although tight at `(n = 16, d = 2, R = 2, S = 10)` (where `(1 + 2/2)(10 - 2) = 16` matches the global minimum `n = 16`), `(1 + R/d)(S - R) ≥ n` is **not** a universal necessary condition when `R > m_out`: for `(d = 2, R = 3, S = 6)`, `(1 + 3/2)(6 - 3) = 7.5 < 8`, yet `n = 8` survives with period-2 schedule `[4, 0]` (`m_out ∈ {1, 2} < R = 3`).
2. **Exact Arbitrary-Schedule Minimal Architectures (`b = 1, a = 1`, Verified 80 Steps by Kuhn Matching):**

| Regime & Semantics | Campaign E Balanced Cyclic `n` | Phase 15A Exact Arbitrary Minimum `(n, q)` | Improvement | Witnessing Prefix + Period Cycle |
|---|---:|---:|---:|---|
| `R3` Immediate Revoc (`d=2`) | `20` | **`(16, 4)`** | **`-4` lanes** | `[7, 1] + [7, 1]` (also `[] + [8, 0]`) |
| `R3` Overlap (`d=2`) | `23` | **`(20, 6)`** | **`-3` lanes** | `[9, 1, 9] + [1, 9]` |
| `R4` Immediate Revoc (`d=2`) | `52` | **`(48, 28)`** | **`-4` lanes** | `[7, 9, 6, 8, 5, ...] + [6]` |
| `R4` Overlap (`d=2`) | `57` | **`(52, 31)`** | **`-5` lanes** | `[8, 9, 7, 8, 6, 7, ...] + [6, 7]` |
| `R3` Immediate Revoc (`d=3`) | *(unreported cyclic baseline)* | **`(20, 5)`** | — | `[8, 1, 1] + [8, 1, 1]` |

   *Note:* In `R4_revoc_d2` (`(48, 28)`) and `R4_overlap_d2` (`(52, 31)`), complete prefix+cycle vectors are archived in [COUNTEREXAMPLES.json](COUNTEREXAMPLES.json).

*Note on `(15, 4)` lower bound (`d = 2` revoc):* `n = 15, q = 4` (`R = 2, S = 9`) has **zero** surviving schedules of length `≥ 5` (**Z3 `[E3]` `unsat`**; Pareto DFS returns `None`), proving `(16, 4)` is the exact global minimum over ALL periodic and nonperiodic `d = 2` immediate-revocation schedules.

---

## 5. Formal Verification Scope (`Lean 4.19.0` & `Z3 4.16.0`)

### 5.1 Lean 4.19.0 Kernel Proofs ([QualificationProofs.lean](../../verification/phase15a/QualificationProofs.lean) & [audit.py](../../verification/phase15a/audit.py))

All **27** theorems compile cleanly under `Lean 4.19.0`, pass `audit.py` with **0 banned tokens** (`sorry`, `admit`, `sorryAx`, `axiom`, `unsafe`, `native_decide`, `run_tac`), and use strictly standard axioms `⊆ {propext, Classical.choice, Quot.sound}`:
- **Greedy Renewal Dominance (`9 theorems`):** `oldest_dominates_match`, `nextS_monotone`, `matchLe_mono_state`, `avail_downward_closed`, `legalBatch_mono_state`, `legalBatch_interval_revoc`, `legalBatch_downward_overlap`, `greedy_dominates_step`, `greedy_dominates_horizon`. *Verified scope:* full arbitrary-horizon state dominance over abstract Hall matching (`matchLe`); Hall's theorem linking bipartite matching sizes to `matchLe` is treated as the verified combinatorial model (matching Section 1 of our audit).
- **Exact Finite-Horizon Reactive Optimality (`12 theorems`):** `cstatic_ge_iff`, `reactive_counterfactual_budget`, `round_forces_reset_window`, `forced_resets_fit_horizon`, `static_reset_count_exact`, `totalResets_cons_le`, `totalResets_cons_reset`, `runRoundAux_props`, `runRoundAux_ok_trace`, `runRoundAux_fail_trace`, `simRounds_spec`, `reactive_forcing_lower_bound`. *Verified scope:* full constructive deterministic causal policy (`CausalPolicy`) game simulation proving ANY deterministic causal policy either suffers `≥ min(C_static, J)` resets within horizon `N` or leaves a concrete unreset belief tuple `(u = k - 1, a + 1 ≤ A, fn ≤ μ, fp ≤ φ)` breaching at `< N`.
- **Prop A Regime 4 (`1 theorem`):** `propA_regime4_exact` (`∃ q` characterization `⟺ G + 2H + 3P < n`).
- **Multi-Step & Async Reductions (`5 theorems`):** `multistep_revoc_min_R` (`R ≥ d`), `prefixSum_mono`, `multistep_overlap_min_R` (`R ≥ 2d` via Hall cutoff invariants), `indep_set_reduction_exact` (exact Independent Set gadget arithmetic equality), `offset_gadget_monotone`. *Boundary note:* `multistep_overlap_min_R` takes the Hall right-closed interval cutoff properties (`hall_R`, `hstep_dm1`, `hstep_on`) as explicit hypotheses; Independent Set & Partition NP-hardness reductions themselves beyond algebraic gadget equivalence remain mathematical prose + exhaustive Python verification on small instances (`C4, K4, C5`, etc.).

### 5.2 Z3 `4.16.0` SMT Verification ([phase15a_obligations.smt2](../../verification/phase15a/phase15a_obligations.smt2))

All **13** `QF_LIA` checks match expected verdicts:
- `[A1]` (`unsat`): `n = 6` greedy oldest-first dominance against arbitrary non-oldest matching batches.
- `[A2a]` (`unsat`), `[A2b]` (`sat`): `d = 2` greedy `w_0 = 9` starvation at `t = 1` vs steady `[8, 0]` survival at `(16, 4)`.
- `[B1]` (`unsat`): Unbounded `QF_LIA` (`k = 4, μ = 1`) proof of forcing preconditions across all `N ≥ 2, A ≥ 4, φ ≥ 0`.
- `[B2]` (`unsat`): Exhaustive causal policy search over intermediate horizon `(N = 7, k = 4, A = 6, μ = 1, φ = 0)` showing `≤ 1` reset without breach is unsatisfiable.
- `[C1a]` (`unsat`), `[C1b]` (`unsat`): bidirectional Prop A Regime 4 integer parity equivalence.
- `[D1]` (`sat`), `[D2]` (`unsat`): `m = 3, b = 1, N = 3, q = 6` unit-load async zero-cost schedule vs sync impossibility `< M`.
- `[E1a]` (`unsat`), `[E1b]` (`unsat`): `R < d` (`d=3`) and `R < 2d` (`d=2, R=3`) impossibility.
- `[E2]` (`sat`), `[E3]` (`unsat`): `(16, 4)` `[8, 0]` cyclic invariant vs impossibility of any 5-step survival at `(15, 4)`.

---

## 6. Surgical Manuscript Correction Recommendations

*(Per Phase 15A governance constraints, neither the `.docx`/`.pdf` manuscript nor any Phase 10/11 frozen artifacts have been modified.)*

1. **[High Priority — Parameter Typo] Section 3.18, Page 38 ("Decoupled case and synchronization price"):** Correct `"q = 4"` to **`"q = 6"`** in the two-domain `(1,1,100), (10,10,10)`, `n = 6, b = 1` example (and explicitly add `q: 6` to any companion JSON metadata) so free prefix length `2`, `async = 56`, and `sync = 66` match the text mathematically.
2. **[High Priority — Theorem Scope & Tightening] Theorem 13g (Reactive Optimality):** Tighten `"for horizons N ≥ k J"` to **`"for all finite horizons N ≥ 2, OPT = min(C_static, J)"`**, noting `C_static ≥ J ⟺ N ≥ (k - 1) J + 1` makes the reactive formula `OPT = J` exact even inside `(k - 1) J + 1 ≤ N < k J`.
3. **[High Priority — Table 6c / Section 3.16 Scope Clarification] Multi-step `d ≥ 2`:** Clarify explicitly that the `(20, 23, 52, 57)` bounds at `d = 2, b = a = 1` hold for **balanced cyclic schedules** (`w_t ≈ w`), whereas **arbitrary/gapped schedules** strictly lower the minimal thresholds to **`(16, 20, 48, 52)`**, and include the newly proved `R ≥ d` (revoc) and `R ≥ 2d` (overlap) necessary bounds plus Greedy Dominance failure at `d ≥ 2`.
4. **[Medium Priority — Clarify Implicit Assumption] Section 3.15, Page 32:** Explicitly note that the `(4, 1, 1, 1)` 2-distinct-sites monotone policy applies for **`P = 0`** (pure site compromise/outage without mobile capture).
5. **[Medium Priority — Provenance & Raw Record Completeness]:** Restore `windows: [[0], [0], [], []]` into the companion JSON record for `explicit_partial_match_interleaving_witness` (so JSON and Page 52 prose match `3/5`), publish the 11 missing Phase 14 Python source files + `requirements_phase14.txt` + `SHA256SUMS.txt` referenced by Section 10.2, and clarify configuration vs evaluation multiplicity (`3,800` unique configs in Campaign C, `19,096` in Campaign B, `20,280` in Campaign D, `4,003` distributions in Campaign H).

---

## 7. Reproducibility Guide & Artifact Manifest

To reproduce the complete Phase 15A verification suite from a clean environment:
```bash
# 1. Phase 11 unit suite & checksums (23 tests)
python3 -I -m unittest discover -s experiments/phase11 -v

# 2. Phase 15A clean-room unit + formal suite (13 tests, 0 skips when lean & z3 installed)
python3 -I -m unittest discover -s experiments/phase15a -v

# 3. Full Campaign A-H & Constructive Suite (writes RESULTS.json and COUNTEREXAMPLES.json)
python3 -I experiments/phase15a/run_phase15a.py --phase14-dir ~/Desktop

# 4. Lean 4.19.0 standalone theorem & axiom audit (27 theorems)
TMPDIR=$(mktemp -d) && lean -o "$TMPDIR/QualificationProofs.olean" verification/phase15a/QualificationProofs.lean > "$TMPDIR/lean.log"
python3 -I verification/phase15a/audit.py verification/phase15a/QualificationProofs.lean "$TMPDIR/lean.log" && rm -rf "$TMPDIR"

# 5. Z3 SMT obligations (13 QF_LIA checks)
z3 -smt2 verification/phase15a/phase15a_obligations.smt2

# 6. Verify all Phase 15A SHA-256 digests
shasum -a 256 -c experiments/phase15a/SHA256SUMS.txt
```

Execution logs are stored under [experiments/phase15a/logs/](logs/): `phase11_unittest.txt`, `phase15a_unittest.txt`, `phase15a_run.txt`, `lean4_audit.txt`, and `z3_audit.txt`.
