# Phase 19 Final Qualification Report (`v1.9.0` Candidate)

**Active PR:** `https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/38`  
**Branch:** `feat/phase19-v1.9.0` (branched from `main` at `8b7f4fc9c41287136bc9679c8bfe0b3b0cfeaa12`)  
**Normative Manuscript:** *Two-Strand Ledger–Wallet Pairing V4.2*  
**Classification:** Proposed / Modeled — Pre-tag Release Candidate (hosted CI and separate author approval required before merge or tagging)

---

## 1. Executive Summary & Scope Boundaries

Phase 19 delivers two strictly separated qualification tracks under `experiments/phase19/`:
1. **Track A (`experiments/phase19/`):** Zero-dependency Python standard-library verification of Appendix A Table 19 of *Two-Strand Ledger–Wallet Pairing V4.2* (`phase19_appendix_checks.py`, `phase19_appendix_evidence.json`).
2. **Track B (`experiments/phase19/phase19a/`):** Separately implemented supplementary computational campaign using isolated scientific dependencies (`numpy==1.26.3`, `scipy==1.12.0`, `networkx==3.4.2`) confined strictly to `experiments/phase19/phase19a/requirements.txt`.

All frozen prior baselines remain untouched:
- **Phase 17C (`v1.7.1`, commit `d339002fced187a5980116421450bad8b8cf4e3b`):** `verification/phase17/` unmodified.
- **Phase 18 (`v1.8.0`, release commit `8b7f4fc9c41287136bc9679c8bfe0b3b0cfeaa12`):** `experiments/phase18/` unmodified.
- **Core SDK & Contracts:** `SCHEMA_VERSION = "1.0.0"`, all 22 JSON schemas, `crv` assessment algorithms, zero third-party core runtime `dependencies`, and companion `btc_pq_containment` (`0.1.0`) unmodified.

---

## 2. Track B Archival Reproducibility Root-Cause Analysis

On initial PR #38 CI execution, hosted Linux (`Python 3.12.16`, `numpy==1.26.3`, `scipy==1.12.0`, `networkx==3.4.2`) produced canonical digest `af48d812f5b8df5ad047715ac43072be7397739b558694c8a51c0cbf5e44bca9`, differing from the initially archived digest `c8f2ef5e38ad90113d5b0d59a968e31ab9f62d79a8bcbbc8fda912d966e0c455`.

Local reproduction under pinned `Python 3.12` + `requirements.txt` matched the hosted digest **byte-for-byte** (`af48d812...`) and proved the root cause:
- The initial archive was generated under local `scipy 1.18.0` (HiGHS 1.12), while `requirements.txt` and hosted CI ran `scipy 1.12.0` (HiGHS 1.6).
- Exactly `19` scalar fields differed across the entire 2.0 MB JSON payload—all due to HiGHS returning different equally-optimal witnesses on degenerate `maximize_migrated_claim_count` MILPs:
  - `2` fields in `CE2_simultaneous_edf_failure.indivisible_milp.assignments` (between the two valid optimal schedules `(3,1,2,1,2,2)` and `(3,2,2,1,1,2)`).
  - `17` fields in `milp_opt_weight` on partial-completion runs (`opt_completed < 10`), where distinct claim subsets achieve the same optimal claim count `opt_completed`.

**Corrective Engineering Controls:**
1. Solver-invariant fields (`milp_status`, `milp_opt_completed`, `milp_complete_feasible`) are isolated from witness-dependent fields (`milp_assignments`, `witness_migrated_weight`) via `invariant_milp_sha256`.
2. `solve_indivisible_milp` sets `options={"mip_rel_gap": 0.0}` under the pinned HiGHS configuration.
3. Archived `evidence_phase19.json` is generated strictly under the pinned `requirements.txt` stack (`numpy==1.26.3`, `scipy==1.12.0`, `networkx==3.4.2`).
4. Hosted CI (`.github/workflows/phase19.yml`) invokes `python3 experiments/phase19/replay.py --with-phase19a`, verifying:
   - Byte-identical consecutive executions (`run1 == run2`),
   - Byte-identical correspondence between regenerated and archived `evidence_phase19.json`,
   - Canonical SHA-256 digests and full `SHA256SUMS.txt` coverage for both Track A and Track B,
   - Strictly independent differential verification (`phase19_diff_verify.py`).

---

## 3. Corrected Provenance & Track Separation

- **Track A (`experiments/phase19/`):** Reproduces all Appendix A Table 19 bounded checks from *Two-Strand Ledger–Wallet Pairing V4.2* using Python stdlib only (`Random(191216)`, `Random(191217)`, exact `Fraction` arithmetic, and exhaustive enumeration). On capacity-slack sufficiency (`Random(191217)`), `500` sampled candidates yield `164` instances satisfying the clipped sufficient-capacity condition (`137` unclipped), with `0` violations across both non-blocking `EDF-asc` and `EDF-desc`.
- **Track B (`experiments/phase19/phase19a/`):** Explicitly classified as a **separately implemented supplementary computational campaign**, **NOT** an exact reproduction of earlier exploratory Gemini experiments (which used different population sizes, migration horizons, weight distributions, and stochastic configurations). No external exploratory Gemini numerical outputs are imported or claimed.
  - MILP campaign (`PCG64(17081)`): `600` runs (`H=6, M=10, w in {1..4}`, `kappa in {5, 8, 9, 10, 11, 12}` with `1.00x–2.40x` headroom and `0.600, 0.625, 0.556, 0.600, 0.636, 0.583` retention). All `600` runs report **solver-reported optimality under the pinned HiGHS configuration** (`scipy==1.12.0`, `mip_rel_gap=0.0`), corroborated by independent schedule-feasibility verification on all `600` returned schedules and `100/100` independent pure-Python recursive DP-versus-HiGHS comparisons on smaller instances (`Random(19999)`, $H \in \{2..4\}, M \in \{2..5\}$); this does **not** constitute an independently checkable formal optimality certificate (e.g. dual/branch-and-bound proof log) for all `600` $H=6, M=10$ instances.
  - Theorem A.4 diagnostic ablation campaign (`PCG64(19003)`): `2,200` runs (`11` configurations x `200` runs) evaluating single-snapshot execution states.
  - Stochastic campaign (`PCG64(19004)`, bootstrap `19009`, permutation `19008`): `1,500` runs (`5` regimes x `30` synthetic statistical clusters x `10` i.i.d. trials).

---

## 4. Theorem A.4 Diagnostic Model, Witness Classification & Stochastic Estimators

### 4.1 Bounded State-Based Diagnostic Scope (Not Temporal-Liveness Verification)

`evaluate_theorem_a4_execution` is a **bounded state-based diagnostic model** of all five Theorem A.4 continuity obligations over single-snapshot execution dictionaries; it is **not** a complete-history transition proof or temporal-liveness verification:
1. **Checkpoint and initial ownership (`O1`):** `checkpoint_corrupted` (`53/2,200`), `ownership_ambiguity` (`70/2,200`).
2. **Final-boundary exclusion (`O2`):** `authorization_violation` (`94/2,200` — PQ signature validity, revoked-credential exclusion, destination binding).
3. **State correspondence (`O3`):** `state_integrity_violation` (`112/2,200` — ledger–wallet digest, epoch, and satoshi matching).
4. **Timely migration and intervention (`O4`):** `deadline_failure` (`93/2,200` — window/capacity feasibility) separated from `intervention_failure` (`106/2,200` — `delay >= delta_preempt`).
5. **Operational liveness (`O5`):** `operational_freeze` (`114/2,200` — post-migration signer quorum availability `post_mig_signers >= post_mig_quorum` and unfrozen escrow flag). Single-snapshot **quorum availability** is explicitly distinct from **eventual finalization** (multi-step mempool relay, block inclusion, and consensus finality over time, which remain unverified).

Across all `2,200` runs (`1,627` all-pass, `573` union fail), the alternating 31-subset inclusion–exclusion sum equals `573` identically.

### 4.2 Exact Classification of `theorem_a4_premise_removal_witnesses`

The five witness pairs exported in `theorem_a4_premise_removal_witnesses` are classified strictly according to what each benign case actually omits:
- **`O1`, `O3`, and `O5` benign witnesses (`architectural redundancy witnesses`):** Removing optional secondary checkpoint mirroring (`checkpoint_backup_mirror = False`), auxiliary non-binding memo synchronization (`non_binding_memo_field_synced = False`), or spare standby signer margin (`spare_standby_signer_online = False`) while keeping the underlying normative obligation intact does **not** demonstrate non-necessity of those normative obligations.
- **`O2` benign witness (`non-adversarial execution witness`):** Disabling the static revocation guard while no adversary submits a revoked or unbound transaction shows only that failure need not occur under passive traffic, not that revocation exclusion is unnecessary.
- **`O4` benign witness (`valid weighted-capacity slack non-necessity counterexample`):** Violating the Theorem A.10 / Eq. (A.29) `w_max` sufficient-capacity slack condition (`2 < 4` on `w=(2,2), kappa=(2,2)`) while non-blocking EDF still completes `2/2` claims validly demonstrates that the `w_max` slack premise is sufficient rather than necessary.

### 4.3 Stochastic Campaign Cluster Structure & Estimator Verification Scope

In the `1,500`-run stochastic campaign (`5` regimes x `30` clusters x `10` trials), each trial draws independent i.i.d. uniform values from `PCG64(19004)` and assigns consecutive 10-trial blocks to `cluster_id = 0..29` **without introducing any common cluster-level random variable**. Within-cluster correlation is zero by construction; therefore, these data evaluate cluster-level estimators on i.i.d. statistical blocks and do **not** represent established within-cluster correlated failure.

Estimator verification status in `phase19_diff_verify.py` (`C10`) vs primary replay (`replay.py --with-phase19a`):
- **Independently reconstructed inside `phase19_diff_verify.py` (`C10`) from raw runs:** per-regime breach counts and rates, run-level Wilson 95% CIs, run-level `CVaR95`, cluster-level breach-rate Student-$t$ 95% CI lower bounds, cluster-level breach-rate 10,000-resample bootstrap 95% CI lower bounds (`PCG64(19009)`), pairwise Welch $t$-test `welch_p`, and pairwise Fisher exact `fisher_exact_p`.
- **Reproduced via deterministic primary replay (`run_phase19.py` executed twice and matched byte-exact against archived `evidence_phase19.json`):** `cluster_cvar95_student_t_95`, `cluster_cvar95_bootstrap_95`, `permutation_p` (`PCG64(19008)`), `newcombe_wilson_95`, and upper CI endpoints of `cluster_breach_student_t_95` and `cluster_breach_bootstrap_95`.

---

## 5. Mathematical & Computational Claim Matrix

| Result / Claim | Manuscript Ref (V4.2) | Evidence Type | Verification Scope & Observed Count | Status |
| --- | --- | --- | --- | --- |
| Unit deadline prefix criterion ($M=4, H=3, \kappa=(1,1,2)$) | Theorem A.3, Table 19 | Analytical proof + **Exhaustive finite check** | `81/81` 3-way agreement (`27` feasible, `54` infeasible), stdlib | Verified (bounded) |
| Weighted interval cuts = divisible flow | Theorem A.9, Table 19 | Analytical proof + **Bounded computational corroboration** | `500/500` (`Random(191216)`) `0` mismatches vs memoized oracle; `500/500` (`PCG64(19006)`) vs NetworkX max-flow | Verified (bounded) |
| Unit release windows = EDF optimality | Table 19 | Analytical proof + **Bounded computational corroboration** | `500/500` (`Random(191216)`) `0` 3-way mismatches (cuts, exact, EDF) | Verified (bounded) |
| Weight-slack sufficiency for non-blocking EDF | Theorem A.10 / Eq. A.29, Table 19 | Analytical proof + **Bounded computational corroboration** | Track A (`Random(191217)`): `500` sampled, `164` clipped (`137` unclipped), `0` EDF-asc/desc violations; Track B (`PCG64(19006)`): `123` clipped, `0` violations | Verified (bounded) |
| Indivisibility gap (CE1), EDF failure (CE2), empty window | Table 19 | **Constructive witnesses** | CE1: `6/6` divisible vs `2/3` indivisible; CE2: `5/6` EDF vs `2` schedules `(3,1,2,1,2,2)`, `(3,2,2,1,1,2)`; `d_mig=1<r=2` rejected | Verified (exact) |
| Joint containment, ownership minimax, distinguishability, scenario separation, CVaR/jitter | Theorems A.5, A.7; Props A.8, A.11; Sec. A.10 | Analytical proof + **Exact rational & LP check** | Exact `Fraction` (Track A) + HiGHS primal/dual LP + `100` Dirichlet perturbations (`PCG64(19005)`, max gap `< 1e-8`) | Verified (bounded) |
| Theorem A.4 diagnostic ablation & architectural/slack witnesses | Theorem A.4 | **Bounded state-based diagnostic model** | `2,200` runs (`1,627` pass, `573` fail, exact 31-subset inclusion–exclusion), `3` architectural redundancy witnesses (`O1,O3,O5`), `1` non-adversarial execution witness (`O2`), `1` valid `w_max` slack non-necessity counterexample (`O4`) | Verified (diagnostic model) |
| Congestion & headroom MILP sweep | Sec. A / Track B | **Supplementary computational campaign** | `600/600` solver-reported optimal HiGHS MILP (`scipy==1.12.0`, `mip_rel_gap=0.0`), `600/600` schedules verified feasible; `100/100` fresh `Random(19999)` DP-vs-MILP checks | Verified (modeled; no formal certificate for $M=10$) |
| Delay & shared-root CVaR95 simulation | Sec. A.10 / Track B | **Supplementary computational campaign** | `1,500` i.i.d. runs in `5 x 30 x 10` synthetic statistical clusters (zero within-cluster correlation); core breach/CVaR95/Welch/Fisher/lower-CI checks in `C10`, remaining intervals/permutation via byte-exact primary replay | Verified (modeled; i.i.d. blocks) |
| Static `QF_LIA` & single-intent transition invariants | Phase 17C (`v1.7.1`) | **Mechanized formal verification (inherited frozen baseline)** | `48` Z3 obligations + `17` transition obligations + `34` Lean 4.19.0 declarations (unchanged; zero new Lean/Z3 in Phase 19) | Frozen (`v1.7.1`) |

---

## 6. Independent Verification Audit & Correlated Assumptions

`phase19_diff_verify.py` is strictly decoupled from `phase19_kernel.py` and `run_phase19.py` (enforced by runtime `sys.modules` guards) and passes `14/14` checks, `20/20` regressions, `10/10` mutation witnesses (`M1–M10`), `600/600` schedule feasibility checks, and `100/100` fresh `Random(19999)` pure-Python DP-vs-HiGHS cross-checks.

**Audit of remaining correlated assumptions & limits:**
- For $M=10, H=6$ MILPs (`600` runs), both primary and differential verifiers rely on SciPy's HiGHS `milp` solver for optimality, backed by independent schedule-feasibility verification and the `100`-instance pure-Python DP oracle on smaller $H \le 4, M \le 5$ instances; no independently checkable formal optimality proof log is produced for the `600` $M=10$ instances.
- Both implementations evaluate the same discrete finite-slot mathematical model (*Two-Strand Ledger–Wallet Pairing V4.2*); passing `phase19_diff_verify.py` and hosted CI establishes internal consistency and deterministic reproducibility within that model, **not** specification completeness, temporal eventual finalization, or Bitcoin Core code equivalence.

---

## 7. Unresolved Obligations & Explicit Non-Claims

1. **No Tier E7 implementation correspondence:** No Bitcoin Core C++/script execution, PSBT signing, or consensus-rule refinement is established by Phase 19.
2. **No complete-history or temporal-liveness verification:** Theorem A.4 ablation models single-snapshot state diagnostic predicates (quorum availability vs eventual finalization remain distinct).
3. **No new mechanized Lean 4 / SMT proofs:** Phase 19 adds zero new Lean 4 or Z3 proofs; mechanized proofs remain restricted to the frozen Phase 17C (`v1.7.1`) baseline.
4. **No established within-cluster correlated failure:** The `1,500` stochastic runs use i.i.d. trials grouped into statistical blocks without a common cluster random variable.
5. **No native Layer-1 post-quantum security or production custody assurance:** All Phase 19 artifacts are `Proposed / Modeled` research evidence unsuitable for safeguarding real assets.
6. **Pre-release status:** PR #38 remains unmerged and untagged (`v1.9.0` tag must NOT be created until author approval).
