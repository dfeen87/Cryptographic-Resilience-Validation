# Phase 19A Corrective Qualification Audit

**Classification:** Proposed / Modeled — Separately Implemented Supplementary Campaign. Outside the frozen Phase 17C (`v1.7.1`) and Phase 18 (`v1.8.0`) baselines and outside *Two-Strand Ledger–Wallet Pairing V4.2* Appendix A Table 19 zero-dependency checks (`experiments/phase19/phase19_appendix_checks.py`).

## 1. Root Cause of Hosted CI vs. Initial Archive Digest Mismatch

On initial PR #38 CI execution, hosted Linux (`Python 3.12.16`, `numpy==1.26.3`, `scipy==1.12.0`, `networkx==3.4.2`) produced canonical digest `af48d812f5b8df5ad047715ac43072be7397739b558694c8a51c0cbf5e44bca9` while the initially committed archive had `c8f2ef5e38ad90113d5b0d59a968e31ab9f62d79a8bcbbc8fda912d966e0c455`.

Local reproduction under pinned `Python 3.12` (`numpy==1.26.3`, `scipy==1.12.0`, `networkx==3.4.2`) matched the hosted digest **byte-for-byte** (`af48d812...`) and isolated exactly `19` scalar differences across the entire 2.0 MB JSON payload—every single one caused by HiGHS tie-breaking on degenerate optimal solutions between `scipy 1.12.0` (HiGHS 1.6) and `scipy 1.18.0` (HiGHS 1.12):
- `2` differences in `CE2_simultaneous_edf_failure.indivisible_milp.assignments`: CE2 has two equally optimal schedules `(3,1,2,1,2,2)` and `(3,2,2,1,1,2)`.
- `17` differences in `milp_opt_weight` (now explicitly labeled `witness_migrated_weight`) on partial-completion runs (`opt_completed < 10`) where distinct claim subsets achieve the same optimal count `opt_completed`.

**Resolution:**
1. Solver-invariant optimal objective fields (`milp_opt_completed`, `milp_complete_feasible`, `milp_status`) are separated from witness-dependent fields (`milp_assignments`, `witness_migrated_weight`), and `invariant_milp_sha256` hashes only the solver-invariant projection.
2. `solve_indivisible_milp` sets `options={"mip_rel_gap": 0.0}` for exact integer termination.
3. Archived `evidence_phase19.json` is generated strictly under the pinned `requirements.txt` environment (`numpy==1.26.3`, `scipy==1.12.0`, `networkx==3.4.2`), and CI enforces `python3 experiments/phase19/replay.py --with-phase19a` to require byte-identical correspondence between regenerated and archived evidence.

## 2. Separate Experimental Provenance

Track B (`experiments/phase19/phase19a/`) is a **separately implemented supplementary computational campaign**, NOT a reproduction of earlier exploratory Gemini experiments (which used different population sizes, migration horizons, transaction-weight distributions, and stochastic configurations). All parameters, seeds (`17081`, `19003`–`19009`), pinned dependencies, and denominators (`600` MILP runs at $H=6, M=10, w \in \{1..4\}$; `2,200` Theorem A.4 ablation runs; `1,500` stochastic cluster runs) are self-contained in `experiment_configurations.json` and `seed_manifest.json`.

## 3. Theorem A.4 Obligation Correspondence & Constructive Witnesses

The `2,200`-run ablation campaign implements concrete execution-state evaluation (`evaluate_theorem_a4_execution`) for all five Theorem A.4 normative continuity obligations:
1. **Checkpoint and initial ownership (`O1`):** separates `checkpoint_corrupted` (`53/2,200`) from `ownership_ambiguity` (`70/2,200`).
2. **Final-boundary exclusion (`O2`):** `authorization_violation` (`94/2,200`) covering PQ auth validity, revoked-credential exclusion, and destination binding.
3. **State correspondence (`O3`):** `state_integrity_violation` (`112/2,200`) covering ledger–wallet digest, epoch, and satoshi matching.
4. **Timely migration and intervention (`O4`):** separates `deadline_failure` (`93/2,200`) from `intervention_failure` (`106/2,200`).
5. **Operational liveness (`O5`):** `operational_freeze` (`114/2,200`) covering post-migration signer quorum and escrow freeze.

Across all `2,200` runs (`1,627` all-pass, `573` union fail), the alternating 31-subset inclusion–exclusion sum equals `573` identically. Five constructive premise-removal witness pairs (`theorem_a4_premise_removal_witnesses`) verify that removing a sufficient premise removes the continuity guarantee (`all_pass = False` in the failure witness) without forcing failure in every execution (`all_pass = True` in the benign-execution witness, including `w_max` slack violation `2 < 4` where EDF still completes `2/2`).

## 4. Capacity-Slack, MILP, Stochastic, and Independent Verification Findings

- **Track A capacity-slack (`Random(191217)`):** `500` sampled candidate instances, `164` satisfying the clipped sufficient-capacity condition (`137` unclipped), and `0` EDF-asc/EDF-desc violations on those `164` instances.
- **MILP (`600/600` certified optimal):** `kappa in {5, 8, 9, 10, 11, 12}` (`1.00x–2.40x` headroom, `0.600–0.583` retention). Congested `kappa_9` drops to `27/50` indivisible vs `34/50` divisible (`5/9 = 0.556 < 5/8 = 0.625`).
- **Stochastic cluster tail risk (`1,500` runs):** `shared_root_tail` has `25/300` (`8.33%`) breaches vs `17/300` (`5.67%`) baseline, yet `CVaR95 = 0.7523` (exceeding `severe_congestion`'s `0.7057` despite `115/300 = 38.33%` breaches).
- **Independent differential verifier (`phase19_diff_verify.py`):** does not import `phase19_kernel.py` or `run_phase19.py`; verifies `14/14` independent checks, returned schedule feasibility on all `600` MILP runs, `100/100` freshly generated DP-vs-MILP cross-checks (`Random(19999)`), `20/20` regressions, and `10/10` mutation witnesses (`M1–M10`) without trusting exported status flags.

## 5. Non-Claims & Scope Boundaries

Frozen Phase 17C (`v1.7.1`), frozen Phase 18 (`v1.8.0`), 22 JSON schema `1.0.0` contracts, zero core SDK runtime dependencies, and companion `btc_pq_containment` (`0.1.0`) remain unmodified. Phase 19A is bounded discrete modeling; it does **not** establish specification completeness, Tier E7 Bitcoin Core correspondence, native Layer-1 PQ security, or production custody assurance.
