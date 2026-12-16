# Phase 19A Mathematical Expansion Draft (Conditional Model — V4.2)

This working draft summarizes the generalized finite-horizon mathematical model evaluated by `phase19_kernel.py` and verified independently by `phase19_diff_verify.py` in alignment with *Two-Strand Ledger–Wallet Pairing V4.2*. All claims are conditional on the declared discrete model.

## 1. Migration Window & Indivisible Scheduling

For each migration claim $i \in \{1,\dots,M\}$ with release slot $r_i \ge 1$, latency bound $\Delta_i$, and finalization cost $c_i^{\mathrm{fin}}$, define the effective migration deadline $d_i^{\mathrm{mig}} = \Delta_i - c_i^{\mathrm{fin}}$. A claim is valid only if $1 \le r_i \le d_i^{\mathrm{mig}} \le H$.

- **Prefix criterion (Theorem A.3):** On unit-weight common-release instances ($w_i = 1, r_i = 1$), feasibility is equivalent to $\sum_{d_i^{\mathrm{mig}} \le t} 1 \le \sum_{s=1}^t \kappa_s$ for all $t \in \{1,\dots,H\}$.
- **Divisible relaxation (Theorem A.9):** Under contiguous slot capacities $\kappa = (\kappa_1,\dots,\kappa_H)$, divisible migration is feasible iff $\sum_{i: a \le r_i,\, d_i^{\mathrm{mig}} \le b} w_i \le \sum_{t=a}^b \kappa_t$ for all $1 \le a \le b \le H$, equivalent to bipartite max-flow equaling $\sum_i w_i$.
- **Indivisible MILP:** Binary indicators $x_{i,t} \in \{0,1\}$ for $t \in [r_i, d_i^{\mathrm{mig}}]$ satisfy $\sum_t x_{i,t} \le 1$ and $\sum_{i: r_i \le t \le d_i^{\mathrm{mig}}} w_i x_{i,t} \le \kappa_t$, maximizing $\sum_{i,t} x_{i,t}$ (`maximize_migrated_claim_count`, `mip_rel_gap = 0.0`). Optimal count `opt_completed` is solver-reported optimal under pinned HiGHS (`scipy==1.12.0`); returned schedule `assignments` and `witness_migrated_weight` are witness-dependent when multiple subsets attain `opt_completed`.
- **4-step non-blocking skipped-item EDF & `w_max` slack (Theorem A.10 / Eq. A.29):** Ordering valid claims by $(d_i^{\mathrm{mig}}, \pm w_i, i)$ and packing eligible unscheduled items slot-by-slot guarantees $100\%$ completion when $r_i = 1$ for all $i$ and $\sum_{d_i^{\mathrm{mig}} \le t} w_i \le \sum_{s=1}^t \max(0, \kappa_s - (w_{\max} - 1))$ for all $t \in \{1,\dots,H\}$. Unrestricted Conjecture C.1 fails via CE1 and CE2.

## 2. Theorem A.4 Bounded State-Based Diagnostic Obligations

In the Phase 19A bounded state-based diagnostic model (single-snapshot evaluation, distinct from complete-history or temporal-liveness verification), continuity checks five obligations:
1. **Checkpoint and initial ownership ($O_1$):** historical checkpoint intact (`checkpoint_anchored` and matching root) and unambiguous owner (`resolved_owner == initial_owner`, no `ownership_conflict`).
2. **Final-boundary exclusion ($O_2$):** valid authorization (`pq_auth_valid`), revoked credential excluded (`not revoked_cred_accepted`), and destination bound (`destination_bound == expected_destination`).
3. **State correspondence ($O_3$):** `wallet_digest == ledger_digest`, `wallet_epoch == ledger_epoch`, and `wallet_sats == ledger_sats`.
4. **Timely migration and intervention ($O_4$):** non-empty valid window and capacity-feasible slot schedule (`not deadline_failure`) together with bounded preemption latency `delay < delta_preempt` (`not intervention_failure`).
5. **Operational liveness ($O_5$):** single-snapshot quorum availability (`post_mig_signers >= post_mig_quorum`) and unfrozen escrow (`not post_mig_escrow_frozen`), which does not prove multi-step eventual finalization.

Across $2,200$ runs ($F_j = \neg O_j$), $|\bigcup_{j=1}^5 F_j| = \sum_{\varnothing \ne S \subseteq \{1..5\}} (-1)^{|S|-1} |\bigcap_{j \in S} F_j| = 573$.

## 3. Joint Containment, Ownership Minimax, Distinguishability & Tail Risk

- **Theorem A.5:** $C_{\mathrm{val}}^{\mathrm{wc}} = 1 - \max_{B \in \mathcal{B}} \sum_{i \in B} \bar{v}_i$.
- **Theorem A.7:** Fractional transversal $\tau^* = \nu^*$ yields randomized $V^*(r) = (1-r)/\tau^*$ with $W_i = 1 - r - \mu_o(\mathcal{D}_i)$, whereas strict binary deterministic refusal $r \in \{0,1\}$ collapses to $0$ on the triangle overlap.
- **Proposition A.8:** Minimax partial distinguishability LP strictly tightens the two-party TV upper bound ($2/3 < 7/10$).
- **Proposition A.11 & Section A.10:** Scenario-wise feasibility does not imply coordinatewise-minimum static feasibility; shared-root $\mathrm{CVaR}_\beta = s \min\{1, p/(1-\beta)\}$ ($3/10$) and triangular-jitter mixture ($53/450$) separate tail severity from mean delay-breach probability.
