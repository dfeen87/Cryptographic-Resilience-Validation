"""Module 3: Exact Theorem 8 reactive-vs-static minimax & Proposition M7 sizing.

Applies:
1. Theorem 8 (Section 8): Exact finite-horizon reactive-vs-static minimax value
   OPT = min(C_static, J) and silent-threat boundary mu >= k - 1 over a
   multi-epoch Bitcoin BIP-361 migration horizon, with independent belief-set
   minimax DP cross-checking and the prior-alert guard overpayment witness.
2. Proposition M7 (Section 7.2 / Appendix A.3): Exact clean-start exclusion-regime
   custodian transition sizing n(rev, d) = 4d + 8 (q = d + 2) vs.
   n(ov, d) = 6d + 8 (q = 2d + 2), with exact Proposition M1-M3 nested-Hall
   cycle certification and Pareto-pruned BFS minimality checks at n - 1.

All outputs are conditional finite-world witnesses under granted failure Q.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from functools import lru_cache
from typing import Any, Sequence

from .core import CONDITIONAL_DISCLAIMER, CONDITIONAL_WITNESS_TAGS


@dataclass(frozen=True)
class Theorem8Result:
    """Exact Theorem 8 minimax solution for one finite horizon instance."""

    N: int
    k: int
    A: int
    mu: int
    phi: int
    c_static: int | None
    r: int | None
    J: int | None
    opt: int | None
    branch: str
    reactive_strictly_better: bool
    crossover_n_ge: int | None
    strict_savings_n_min: int | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "N": self.N,
            "k": self.k,
            "A": self.A,
            "mu": self.mu,
            "phi": self.phi,
            "c_static": self.c_static,
            "r": self.r,
            "J": self.J,
            "opt": self.opt,
            "branch": self.branch,
            "reactive_strictly_better": self.reactive_strictly_better,
            "crossover_n_ge": self.crossover_n_ge,
            "strict_savings_n_min": self.strict_savings_n_min,
        }


def solve_theorem8(N: int, k: int, A: int, mu: int, phi: int) -> Theorem8Result:
    """Exact closed-form Theorem 8 minimax value for every finite horizon N >= 0."""
    if N < 0 or k < 1 or A < 0 or mu < 0 or phi < 0:
        raise ValueError("Parameters must satisfy N>=0, k>=1, A>=0, mu>=0, phi>=0")
    if N == 0:
        return Theorem8Result(N, k, A, mu, phi, 0, None, None, 0, "ZERO_HORIZON", False, None, None)
    if k == 1:
        if A >= 1:
            return Theorem8Result(
                N, k, A, mu, phi, None, None, None, None, "UNSAFE_K1_POSITIVE_BUDGET", False, None, None
            )
        return Theorem8Result(N, k, A, mu, phi, 0, None, None, 0, "SUBTHRESHOLD_BUDGET", False, None, None)

    c_static = (N - 1) // (k - 1)
    if A < k:
        return Theorem8Result(
            N, k, A, mu, phi, c_static, None, None, 0, "SUBTHRESHOLD_BUDGET", False, None, None
        )
    if A >= N:
        return Theorem8Result(
            N, k, A, mu, phi, c_static, None, None, c_static, "FULL_TEMPO_STATIC", False, None, None
        )
    if mu >= k - 1:
        return Theorem8Result(
            N, k, A, mu, phi, c_static, 0, None, c_static, "SILENT_THREAT_COLLAPSE", False, None, None
        )

    r = k - 1 - mu
    j_bound = 1 + (A + phi - k) // r
    opt = min(c_static, j_bound)
    crossover = (k - 1) * j_bound + 1
    strict_min = (k - 1) * (j_bound + 1) + 1
    return Theorem8Result(
        N=N,
        k=k,
        A=A,
        mu=mu,
        phi=phi,
        c_static=c_static,
        r=r,
        J=j_bound,
        opt=opt,
        branch="REACTIVE_BOUNDED",
        reactive_strictly_better=(j_bound < c_static),
        crossover_n_ge=crossover,
        strict_savings_n_min=strict_min,
    )


def verify_theorem8_belief_dp(N: int, k: int, A: int, mu: int, phi: int) -> int | None:
    """Independent exact belief-state causal-policy minimax DP for small horizons.

    States in belief set are (u, a, fn, fp) where:
    - u in 0..k-1: captures accumulated in current epoch
    - a in 0..A: total captures used
    - fn in 0..mu: false negatives used
    - fp in 0..phi: false positives used
    """
    if N == 0:
        return 0
    if k == 1:
        return 0 if A == 0 else None

    INF = 10**9

    def step_belief(belief: frozenset[tuple[int, int, int, int]], signal: int) -> frozenset[tuple[int, int, int, int]] | None:
        nxt: set[tuple[int, int, int, int]] = set()
        for u, a, fn, fp in belief:
            if signal == 0:
                # Idle (no capture, true negative)
                nxt.add((u, a, fn, fp))
                # Capture with missed detection (false negative)
                if a + 1 <= A and fn + 1 <= mu:
                    if u + 1 >= k:
                        return None  # Reachable counterfactual breach!
                    nxt.add((u + 1, a + 1, fn + 1, fp))
            else:
                # Idle with false positive
                if fp + 1 <= phi:
                    nxt.add((u, a, fn, fp + 1))
                # Detected capture
                if a + 1 <= A:
                    if u + 1 >= k:
                        return None  # Reachable counterfactual breach!
                    nxt.add((u + 1, a + 1, fn, fp))
        return frozenset(nxt)

    @lru_cache(maxsize=None)
    def solve(t: int, belief: frozenset[tuple[int, int, int, int]]) -> int:
        if t == 0:
            # First decision has no reset option.
            worst = 0
            for sig in (0, 1):
                nxt = step_belief(belief, sig)
                if nxt is None:
                    return INF
                if nxt:
                    worst = max(worst, solve(1, nxt))
            return worst
        if t == N:
            return 0

        best_cost = INF
        for reset in (0, 1):
            cur_belief = (
                frozenset((0, a, fn, fp) for _, a, fn, fp in belief) if reset == 1 else belief
            )
            worst_branch = 0
            possible = True
            for sig in (0, 1):
                nxt = step_belief(cur_belief, sig)
                if nxt is None:
                    possible = False
                    break
                if nxt:
                    sub = solve(t + 1, nxt)
                    if sub >= INF:
                        possible = False
                        break
                    worst_branch = max(worst_branch, sub)
            if possible:
                best_cost = min(best_cost, reset + worst_branch)
        return best_cost

    ans = solve(0, frozenset({(0, 0, 0, 0)}))
    return None if ans >= INF else ans


def simulate_alert_counting_policies(
    N: int, k: int, A: int, mu: int, phi: int
) -> dict[str, Any]:
    """Compare guarded vs unguarded r-th-alert policies (Section 8, p. 16)."""
    res = solve_theorem8(N, k, A, mu, phi)
    if res.r is None or res.r == 0:
        return {"applicable": False, "reason": res.branch}
    r = res.r
    guard_limit = A + phi - k

    def worst_cost_for_policy(use_guard: bool) -> int:
        best_worst = 0

        def dfs(t: int, u: int, a: int, fn: int, fp: int, epoch_alerts: int, prior_alerts: int, resets: int) -> None:
            nonlocal best_worst
            if t == N:
                best_worst = max(best_worst, resets)
                return
            if t > 0:
                should_reset = epoch_alerts >= r and (not use_guard or prior_alerts <= guard_limit)
                if should_reset:
                    resets += 1
                    u = 0
                    prior_alerts += epoch_alerts
                    epoch_alerts = 0
            # Adversary moves at decision t:
            # 1) idle + TN
            dfs(t + 1, u, a, fn, fp, epoch_alerts, prior_alerts, resets)
            # 2) idle + FP
            if fp + 1 <= phi:
                dfs(t + 1, u, a, fn, fp + 1, epoch_alerts + 1, prior_alerts, resets)
            # 3) capture + detected (provided u + 1 < k; policy prevents breach)
            if a + 1 <= A and u + 1 < k:
                dfs(t + 1, u + 1, a + 1, fn, fp, epoch_alerts + 1, prior_alerts, resets)
            # 4) capture + FN
            if a + 1 <= A and fn + 1 <= mu and u + 1 < k:
                dfs(t + 1, u + 1, a + 1, fn + 1, fp, epoch_alerts, prior_alerts, resets)

        dfs(0, 0, 0, 0, 0, 0, 0, 0)
        return best_worst

    guarded = worst_cost_for_policy(use_guard=True)
    unguarded = worst_cost_for_policy(use_guard=False)
    return {
        "applicable": True,
        "N": N,
        "k": k,
        "A": A,
        "mu": mu,
        "phi": phi,
        "theorem8_opt": res.opt,
        "guarded_cost": guarded,
        "unguarded_cost": unguarded,
        "unguarded_overpays": unguarded > guarded,
    }


# ---------------------------------------------------------------------------
# Proposition M7: Clean-start exclusion-regime custodian sizing (4d+8 vs 6d+8)
# ---------------------------------------------------------------------------

def nested_hall_rank(ages: Sequence[int]) -> int:
    """Exact Proposition M1 nested-window Hall matching rank m(A)."""
    if not ages:
        return 0
    max_age = max(ages)
    suffix = [0] * (max_age + 3)
    for age in ages:
        if age < 1:
            raise ValueError("Credential ages must be >= 1")
        suffix[age] += 1
    for j in range(max_age, 0, -1):
        suffix[j] += suffix[j + 1]
    return min(k - 1 + suffix[k] for k in range(1, max_age + 2))


@dataclass(frozen=True)
class M7SizingResult:
    """Exact Proposition M7 custodian transition sizing for duration d."""

    d: int
    b: int
    a: int
    n_rev: int
    q_rev: int
    R_rev: int
    S_rev: int
    batch_rev: int
    n_ov: int
    q_ov: int
    R_ov: int
    S_ov: int
    batch_ov: int
    overlap_premium_lanes: int
    rev_cycle_verified: bool
    ov_cycle_verified: bool
    rev_max_service_slack: int
    ov_max_service_slack: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "d": self.d,
            "b": self.b,
            "a": self.a,
            "immediate_revocation": {
                "n": self.n_rev,
                "q": self.q_rev,
                "R": self.R_rev,
                "S": self.S_rev,
                "half_batch_width": self.batch_rev,
                "cycle_verified": self.rev_cycle_verified,
                "min_service_slack": self.rev_max_service_slack,
            },
            "overlap": {
                "n": self.n_ov,
                "q": self.q_ov,
                "R": self.R_ov,
                "S": self.S_ov,
                "half_batch_width": self.batch_ov,
                "cycle_verified": self.ov_cycle_verified,
                "min_service_slack": self.ov_max_service_slack,
            },
            "overlap_premium_lanes": self.overlap_premium_lanes,
        }


def verify_clean_start_cycle(
    n: int,
    q: int,
    d: int,
    overlap: bool,
    widths: Sequence[int],
    b: int = 1,
    a: int = 1,
    horizon_cycles: int = 4,
) -> tuple[bool, int]:
    """Simulate Proposition M3 exact clean-start pipeline and verify safety & service."""
    R = q - b - 1
    S = n - q - b - a
    if R < 0 or S < 1:
        return False, -1
    cap = 1 + max(0, R, S)
    online_ages: list[int] = [1] * n
    # d - 1 slots ordered by remaining downtime (slot 0 returns before next step).
    # For revocation store counts; for overlap store descending old ages.
    rev_slots: list[int] = [0] * max(0, d - 1)
    ov_slots: list[list[int]] = [[] for _ in range(max(0, d - 1))]

    min_slack = S
    period = len(widths)
    total_steps = period * horizon_cycles
    for step in range(total_steps):
        w = widths[step % period]
        if w < 0 or w > len(online_ages):
            return False, -1
        started_ages = online_ages[:w]
        rem_online = online_ages[w:]
        m_out = nested_hall_rank(rem_online)
        if overlap:
            all_valid = rem_online + [age for slot in ov_slots for age in slot] + started_ages
            m_all = nested_hall_rank(all_valid)
            safety_ok = m_all <= R
            offline_pop = w + sum(len(slot) for slot in ov_slots)
        else:
            safety_ok = m_out <= R
            offline_pop = w + sum(rev_slots)

        service_load = offline_pop + m_out
        if not safety_ok or service_load > S:
            return False, -1
        min_slack = min(min_slack, S - service_load)

        # Transition: increment with lossless cap K = 1 + max(0, R, S), return slot 0.
        nxt_online = [min(age + 1, cap) for age in rem_online]
        if d == 1:
            nxt_online.extend([1] * w)
        else:
            if overlap:
                ret_count = len(ov_slots[0])
                nxt_online.extend([1] * ret_count)
                new_ov = [
                    [min(age + 1, cap) for age in ov_slots[i]]
                    for i in range(1, d - 1)
                ]
                new_ov.append([min(age + 1, cap) for age in started_ages])
                ov_slots = new_ov
            else:
                ret_count = rev_slots[0]
                nxt_online.extend([1] * ret_count)
                rev_slots = rev_slots[1:] + [w]
        online_ages = sorted(nxt_online, reverse=True)
    return True, min_slack


def certify_m7_below_minimum_infeasible(
    n_test: int,
    d: int,
    overlap: bool,
    b: int = 1,
    a: int = 1,
    max_depths: int = 128,
) -> dict[str, Any]:
    """Exact Proposition M3 Pareto-pruned BFS checking all thresholds q at n_test."""
    feasible_qs: list[int] = []
    for q in range(1, n_test + 1):
        R = q - b - 1
        S = n_test - q - b - a
        if R < 0 or S < 1:
            continue
        # Proposition M5 startup constraint check, still verified cleanly via BFS if skipped.
        cap = 1 + max(0, R, S)
        if not overlap:
            init_state = (tuple([1] * n_test), tuple([0] * max(0, d - 1)))
        else:
            init_state = (tuple([1] * n_test), tuple(() for _ in range(max(0, d - 1))))

        def pareto_dominates(older: Any, younger: Any) -> bool:
            # younger <= older componentwise on online and every slot of matching length.
            on_old, sl_old = older
            on_yng, sl_yng = younger
            if len(on_old) != len(on_yng):
                return False
            if any(y > o for y, o in zip(on_yng, on_old)):
                return False
            if not overlap:
                return sl_old == sl_yng
            for a_old, a_yng in zip(sl_old, sl_yng):
                if len(a_old) != len(a_yng) or any(y > o for y, o in zip(a_yng, a_old)):
                    return False
            return True

        def shape_key(state: Any) -> tuple[int, ...]:
            on, sl = state
            if not overlap:
                return (len(on),) + sl
            return (len(on),) + tuple(len(x) for x in sl)

        seen_by_shape: dict[tuple[int, ...], list[Any]] = {shape_key(init_state): [init_state]}

        # Store ancestor chain on each queue item to detect recurrence.
        queue: deque[tuple[Any, tuple[Any, ...]]] = deque([(init_state, (init_state,))])
        survived = False
        unresolved = False
        for _depth in range(max_depths):
            if not queue:
                break
            next_layer: list[tuple[Any, tuple[Any, ...]]] = []
            for state, chain in queue:
                online_ages, slots = state
                max_w = min(len(online_ages), S)
                for w in range(0, max_w + 1):
                    rem_online = list(online_ages[w:])
                    m_out = nested_hall_rank(rem_online)
                    if overlap:
                        offline_pop = w + sum(len(s) for s in slots)
                    else:
                        offline_pop = w + sum(slots)
                    if offline_pop + m_out > S:
                        # Proposition M3: safe to stop width scan at failed availability.
                        break
                    if overlap:
                        all_valid = rem_online + [age for s in slots for age in s] + list(online_ages[:w])
                        if nested_hall_rank(all_valid) > R:
                            continue
                    else:
                        if m_out > R:
                            continue

                    nxt_on = [min(age + 1, cap) for age in rem_online]
                    if d == 1:
                        nxt_on.extend([1] * w)
                        nxt_state = (tuple(sorted(nxt_on, reverse=True)), ())
                    elif overlap:
                        nxt_on.extend([1] * len(slots[0]))
                        nxt_slots = tuple(
                            tuple(min(age + 1, cap) for age in slots[i])
                            for i in range(1, d - 1)
                        ) + (tuple(min(age + 1, cap) for age in online_ages[:w]),)
                        nxt_state = (tuple(sorted(nxt_on, reverse=True)), nxt_slots)
                    else:
                        nxt_on.extend([1] * slots[0])
                        nxt_slots = slots[1:] + (w,)
                        nxt_state = (tuple(sorted(nxt_on, reverse=True)), nxt_slots)

                    # Recurrence check against ancestors of matching pipeline shape (M3).
                    if any(pareto_dominates(anc, nxt_state) for anc in chain):
                        survived = True
                        break
                    sk = shape_key(nxt_state)
                    bucket = seen_by_shape.setdefault(sk, [])
                    # Prune nxt_state if a previously retained state is already no older.
                    if any(pareto_dominates(nxt_state, prev) for prev in bucket):
                        continue
                    bucket.append(nxt_state)
                    next_layer.append((nxt_state, chain + (nxt_state,)))
                if survived:
                    break
            if survived:
                break
            queue = deque(next_layer)
        else:
            if queue:
                unresolved = True

        if survived or unresolved:
            feasible_qs.append(q)

    return {
        "n_tested": n_test,
        "d": d,
        "overlap": overlap,
        "all_thresholds_infeasible": len(feasible_qs) == 0,
        "feasible_or_unresolved_qs": feasible_qs,
    }


def solve_proposition_m7(d: int, b: int = 1, a: int = 1) -> M7SizingResult:
    """Exact Proposition M7 clean-start minima (b=a=1): 4d+8 vs 6d+8."""
    if d < 1:
        raise ValueError("Duration d must be >= 1")
    if b != 1 or a != 1:
        raise ValueError("Proposition M7 exact formulas require b=1, a=1")

    n_rev, q_rev = 4 * d + 8, d + 2
    R_rev, S_rev = d, 3 * d + 4
    batch_rev = 2 * d + 4
    widths_rev = [batch_rev] + [0] * (d - 1)
    rev_ok, rev_slack = verify_clean_start_cycle(n_rev, q_rev, d, False, widths_rev, b, a)

    n_ov, q_ov = 6 * d + 8, 2 * d + 2
    R_ov, S_ov = 2 * d, 4 * d + 4
    batch_ov = 3 * d + 4
    widths_ov = [batch_ov] + [0] * (d - 1)
    ov_ok, ov_slack = verify_clean_start_cycle(n_ov, q_ov, d, True, widths_ov, b, a)

    return M7SizingResult(
        d=d,
        b=b,
        a=a,
        n_rev=n_rev,
        q_rev=q_rev,
        R_rev=R_rev,
        S_rev=S_rev,
        batch_rev=batch_rev,
        n_ov=n_ov,
        q_ov=q_ov,
        R_ov=R_ov,
        S_ov=S_ov,
        batch_ov=batch_ov,
        overlap_premium_lanes=n_ov - n_rev,
        rev_cycle_verified=rev_ok,
        ov_cycle_verified=ov_ok,
        rev_max_service_slack=rev_slack,
        ov_max_service_slack=ov_slack,
    )


def run_sunset_analysis() -> dict[str, Any]:
    """Evaluate Theorem 8 multi-epoch sunset minimax and Proposition M7 sizing."""
    # 1. Preprint Table 1 + multi-epoch BIP-361 migration horizon sweep (k=4, A=6, phi in {0, 1}).
    k_val, a_val = 4, 6
    mu_sweep_n100_phi0 = [solve_theorem8(100, k_val, a_val, mu, 0).to_dict() for mu in range(0, 5)]
    mu_sweep_n16_phi0 = [solve_theorem8(16, k_val, a_val, mu, 0).to_dict() for mu in range(0, 5)]
    mu_sweep_n100_phi1 = [solve_theorem8(100, k_val, a_val, mu, 1).to_dict() for mu in range(0, 5)]
    # 130 two-week epochs ~ 5-year BIP-361 Phase B sunset horizon.
    mu_sweep_n130_phi0 = [solve_theorem8(130, k_val, a_val, mu, 0).to_dict() for mu in range(0, 5)]

    # Independent belief-state DP cross-check on small horizon N=10, k=4, A=6, phi=0.
    dp_checks = [
        {
            "N": 10,
            "k": 4,
            "A": 6,
            "mu": mu,
            "phi": 0,
            "closed_form_opt": solve_theorem8(10, 4, 6, mu, 0).opt,
            "belief_dp_opt": verify_theorem8_belief_dp(10, 4, 6, mu, 0),
        }
        for mu in range(0, 4)
    ]

    # Section 8 prior-alert guard overpayment witness (k=A=4, mu=1, phi=0, N=5).
    guard_witness = simulate_alert_counting_policies(N=5, k=4, A=4, mu=1, phi=0)

    # 2. Proposition M7 custodian transition sizing for d in {1, 2, 3, 4}.
    m7_table = [solve_proposition_m7(d).to_dict() for d in (1, 2, 3, 4)]

    # Exact M3 BFS minimality certificates for d = 1 and d = 2 (confirming n - 1 infeasible).
    m7_minimality_certs = [
        certify_m7_below_minimum_infeasible(4 * 1 + 7, d=1, overlap=False),
        certify_m7_below_minimum_infeasible(6 * 1 + 7, d=1, overlap=True),
        certify_m7_below_minimum_infeasible(4 * 2 + 7, d=2, overlap=False),
        certify_m7_below_minimum_infeasible(6 * 2 + 7, d=2, overlap=True),
    ]

    return {
        "module": "sunset",
        "theorem8": {
            "silent_threat_boundary": "mu >= k - 1",
            "horizon_N100_k4_A6_phi0": mu_sweep_n100_phi0,
            "horizon_N16_k4_A6_phi0": mu_sweep_n16_phi0,
            "horizon_N100_k4_A6_phi1": mu_sweep_n100_phi1,
            "horizon_N130_bip361_5yr_phi0": mu_sweep_n130_phi0,
            "belief_dp_verification": dp_checks,
            "prior_alert_guard_witness": guard_witness,
        },
        "proposition_m7": {
            "formulas": {
                "immediate_revocation": "n = 4d + 8, q = d + 2",
                "overlap": "n = 6d + 8, q = 2d + 2",
                "overlap_premium": "2d lanes",
            },
            "sizing_by_duration": m7_table,
            "exact_m3_minimality_certificates": m7_minimality_certs,
        },
        "metadata": CONDITIONAL_WITNESS_TAGS,
        "disclaimer": CONDITIONAL_DISCLAIMER,
    }
