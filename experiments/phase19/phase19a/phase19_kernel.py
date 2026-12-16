"""Phase 19A mathematical, optimization, and statistical kernel.

Implements containment family evaluation, HiGHS primal/dual ownership minimax
and partial-distinguishability LPs, window validation, interval cuts, NetworkX
divisible max-flow, HiGHS indivisible MILP, formally specified 4-step
non-blocking skipped-item EDF, w_max slack sufficiency, cluster-level Student-t
and bootstrap CIs, Welch/permutation tests, Fisher exact + Newcombe-Wilson CIs,
and unrestricted Conjecture C.1/C.2 counterexamples.
"""

from __future__ import annotations

import math
from typing import Any

import networkx as nx
import numpy as np
from numpy.random import Generator, PCG64
from scipy import optimize, stats


def r10(val: float) -> float:
    """Round float deterministically to 10 decimal places for stable JSON."""
    return round(float(val), 10)


def r12(val: float) -> float:
    """Round float deterministically to 12 decimal places for stable JSON."""
    return round(float(val), 12)


def evaluate_containment_family(
    v_bar: list[float] | tuple[float, ...],
    admissible_families: list[list[int]] | list[tuple[int, ...]],
) -> dict[str, Any]:
    """Compute C_val^wc = 1 - max_{B in B} sum_{i in B} v_bar_i."""
    if not admissible_families:
        raise ValueError("admissible_families must be non-empty")
    total_v = sum(v_bar)
    if not math.isclose(total_v, 1.0, abs_tol=1e-9):
        raise ValueError(f"v_bar must sum to 1.0, got {total_v}")
    best_subset: list[int] = []
    best_surviving = -1.0
    for subset in admissible_families:
        surv = sum(v_bar[i] for i in subset)
        if surv > best_surviving:
            best_surviving = surv
            best_subset = list(subset)
    c_val_wc = max(0.0, 1.0 - best_surviving)
    return {
        "v_bar": [r12(x) for x in v_bar],
        "best_surviving_subset": best_subset,
        "p_val_max_surviving": r12(best_surviving),
        "C_val_wc": r12(c_val_wc),
    }


def solve_ownership_minimax_lp(
    domains: list[set[str] | list[str] | tuple[str, ...]],
    r: float = 0.0,
) -> dict[str, Any]:
    """Solve primal/dual ownership minimax LPs and compare with binary deterministic refusal."""
    if not (0.0 <= r <= 1.0):
        raise ValueError(f"Refusal probability r must be in [0, 1], got {r}")
    domain_sets = [set(d) for d in domains]
    universe = sorted({w for d in domain_sets for w in d})
    n_owners = len(domain_sets)
    n_omega = len(universe)
    omega_idx = {w: idx for idx, w in enumerate(universe)}

    # 1. Fractional transversal tau*: min sum y_k s.t. sum_{w in D_i} y_k >= 1
    a_trans = np.zeros((n_owners, n_omega), dtype=float)
    for i, d in enumerate(domain_sets):
        for w in d:
            a_trans[i, omega_idx[w]] = -1.0
    res_trans = optimize.linprog(
        c=np.ones(n_omega, dtype=float),
        A_ub=a_trans,
        b_ub=-np.ones(n_owners, dtype=float),
        bounds=(0.0, None),
        method="highs",
    )
    if not res_trans.success:
        raise RuntimeError(f"Transversal LP failed: {res_trans.message}")
    tau_star = float(res_trans.fun)

    # 2. Fractional packing nu*: max sum p_i s.t. sum_{i: w in D_i} p_i <= 1
    a_pack = np.zeros((n_omega, n_owners), dtype=float)
    for i, d in enumerate(domain_sets):
        for w in d:
            a_pack[omega_idx[w], i] = 1.0
    res_pack = optimize.linprog(
        c=-np.ones(n_owners, dtype=float),
        A_ub=a_pack,
        b_ub=np.ones(n_omega, dtype=float),
        bounds=(0.0, None),
        method="highs",
    )
    if not res_pack.success:
        raise RuntimeError(f"Packing LP failed: {res_pack.message}")
    nu_star = float(-res_pack.fun)

    # 3. Primal minimax at refusal r: max v s.t. sum mu_o = 1 - r, sum_{w in D_i} mu_o >= v
    c_primal = np.zeros(n_omega + 1, dtype=float)
    c_primal[-1] = -1.0
    a_ub_primal = np.zeros((n_owners, n_omega + 1), dtype=float)
    for i, d in enumerate(domain_sets):
        for w in d:
            a_ub_primal[i, omega_idx[w]] = -1.0
        a_ub_primal[i, -1] = 1.0
    a_eq_primal = np.zeros((1, n_omega + 1), dtype=float)
    a_eq_primal[0, :n_omega] = 1.0
    res_primal = optimize.linprog(
        c=c_primal,
        A_ub=a_ub_primal,
        b_ub=np.zeros(n_owners, dtype=float),
        A_eq=a_eq_primal,
        b_eq=np.array([1.0 - r], dtype=float),
        bounds=(0.0, None),
        method="highs",
    )
    if not res_primal.success:
        raise RuntimeError(f"Ownership primal LP failed: {res_primal.message}")
    mu_o = res_primal.x[:n_omega]
    v_primal = float(res_primal.x[-1])

    # 4. Dual minimax at refusal r: min (1-r)*lambda s.t. sum pi_i = 1, sum_{i: w in D_i} pi_i <= lambda
    c_dual = np.zeros(n_owners + 1, dtype=float)
    c_dual[-1] = 1.0 - r
    a_ub_dual = np.zeros((n_omega, n_owners + 1), dtype=float)
    for i, d in enumerate(domain_sets):
        for w in d:
            a_ub_dual[omega_idx[w], i] = 1.0
    a_ub_dual[:, -1] = -1.0
    a_eq_dual = np.zeros((1, n_owners + 1), dtype=float)
    a_eq_dual[0, :n_owners] = 1.0
    res_dual = optimize.linprog(
        c=c_dual,
        A_ub=a_ub_dual,
        b_ub=np.zeros(n_omega, dtype=float),
        A_eq=a_eq_dual,
        b_eq=np.array([1.0], dtype=float),
        bounds=(0.0, None),
        method="highs",
    )
    if not res_dual.success:
        raise RuntimeError(f"Ownership dual LP failed: {res_dual.message}")
    v_dual = float(res_dual.fun)
    dual_prior = res_dual.x[:n_owners]

    recoveries = [float(sum(mu_o[omega_idx[w]] for w in d)) for d in domain_sets]
    wrongful = [1.0 - r - rec for rec in recoveries]

    # Strict binary deterministic refusal r in {0, 1} with deterministic omega* choice
    det_r0 = max(
        (min(1.0 if w in d else 0.0 for d in domain_sets) for w in universe),
        default=0.0,
    )
    det_r1 = 0.0
    deterministic_best = max(det_r0, det_r1)

    return {
        "r": r12(r),
        "tau_star": r12(tau_star),
        "nu_star": r12(nu_star),
        "V_star_primal": r12(v_primal),
        "V_star_dual": r12(v_dual),
        "mu_o": {w: r12(mu_o[omega_idx[w]]) for w in universe},
        "correct_recovery": [r12(x) for x in recoveries],
        "wrongful_recovery_W": [r12(x) for x in wrongful],
        "dual_prior": [r12(x) for x in dual_prior],
        "deterministic_binary_refusal_best": r12(deterministic_best),
        "deterministic_r0_best": r12(det_r0),
        "deterministic_r1_best": r12(det_r1),
    }


def solve_partial_distinguishability_lp(
    P_rows: list[list[float]] | np.ndarray,
    r: float = 0.0,
) -> dict[str, Any]:
    """Solve primal/dual partial distinguishability minimax LPs and compute TV bound."""
    p = np.asarray(P_rows, dtype=float)
    n_owners, n_signals = p.shape
    if not (0.0 <= r <= 1.0):
        raise ValueError(f"Refusal r must be in [0, 1], got {r}")
    for i in range(n_owners):
        if not math.isclose(float(p[i].sum()), 1.0, abs_tol=1e-9):
            raise ValueError(f"Row {i} must sum to 1, got {p[i].sum()}")

    # Primal: vars z_{i,j} for i in 0..n_owners-1, j in 0..n_signals-1, plus v
    n_z = n_owners * n_signals
    c_primal = np.zeros(n_z + 1, dtype=float)
    c_primal[-1] = -1.0

    # Signal sum constraints: sum_i z_{i,j} <= 1 - r for each j
    a_ub_rows = []
    b_ub_vals = []
    for j in range(n_signals):
        row = np.zeros(n_z + 1, dtype=float)
        for i in range(n_owners):
            row[i * n_signals + j] = 1.0
        a_ub_rows.append(row)
        b_ub_vals.append(1.0 - r)

    # Owner payoff constraints: v - sum_j P_{i,j} z_{i,j} <= 0
    for i in range(n_owners):
        row = np.zeros(n_z + 1, dtype=float)
        for j in range(n_signals):
            row[i * n_signals + j] = -p[i, j]
        row[-1] = 1.0
        a_ub_rows.append(row)
        b_ub_vals.append(0.0)

    res_primal = optimize.linprog(
        c=c_primal,
        A_ub=np.vstack(a_ub_rows),
        b_ub=np.asarray(b_ub_vals, dtype=float),
        bounds=(0.0, 1.0),
        method="highs",
    )
    if not res_primal.success:
        raise RuntimeError(f"Partial distinguishability primal LP failed: {res_primal.message}")
    z_mat = res_primal.x[:n_z].reshape((n_owners, n_signals))
    v_primal = float(res_primal.x[-1])

    # Dual: vars pi_i >= 0 (sum = 1), u_j >= 0, min (1-r) * sum_j u_j s.t. pi_i * P_{i,j} <= u_j
    c_dual = np.zeros(n_owners + n_signals, dtype=float)
    c_dual[n_owners:] = 1.0 - r
    a_dual_rows = []
    for i in range(n_owners):
        for j in range(n_signals):
            row = np.zeros(n_owners + n_signals, dtype=float)
            row[i] = p[i, j]
            row[n_owners + j] = -1.0
            a_dual_rows.append(row)
    a_eq_dual = np.zeros((1, n_owners + n_signals), dtype=float)
    a_eq_dual[0, :n_owners] = 1.0
    res_dual = optimize.linprog(
        c=c_dual,
        A_ub=np.vstack(a_dual_rows),
        b_ub=np.zeros(n_owners * n_signals, dtype=float),
        A_eq=a_eq_dual,
        b_eq=np.array([1.0], dtype=float),
        bounds=(0.0, None),
        method="highs",
    )
    if not res_dual.success:
        raise RuntimeError(f"Partial distinguishability dual LP failed: {res_dual.message}")
    v_dual = float(res_dual.fun)
    dual_prior = res_dual.x[:n_owners]

    tv_bound = None
    tv = None
    if n_owners == 2:
        tv = 0.5 * float(np.abs(p[0] - p[1]).sum())
        tv_bound = (1.0 - r) * 0.5 * (1.0 + tv)

    return {
        "r": r12(r),
        "V_primal": r12(v_primal),
        "V_dual": r12(v_dual),
        "z": [[r12(x) for x in row] for row in z_mat],
        "dual_prior": [r12(x) for x in dual_prior],
        "TV": r12(tv) if tv is not None else None,
        "TV_bound": r12(tv_bound) if tv_bound is not None else None,
    }


def validate_migration_windows(
    claims: list[dict[str, int]],
    horizon: int,
) -> dict[str, Any]:
    """Validate effective migration windows, rejecting d_mig_i < r_i."""
    rejected: list[int] = []
    normalized: list[dict[str, int]] = []
    for idx, claim in enumerate(claims):
        r_i = int(claim["r"])
        if "d_mig" in claim:
            d_mig = int(claim["d_mig"])
        else:
            d_mig = int(claim["Delta"]) - int(claim["c_fin"])
        w_i = int(claim["w"])
        if d_mig < r_i or r_i < 1 or d_mig > horizon:
            rejected.append(idx)
        normalized.append({"idx": idx, "r": r_i, "d_mig": d_mig, "w": w_i})
    return {
        "valid": len(rejected) == 0,
        "rejected_indices": rejected,
        "claims": normalized,
    }


def check_interval_cuts(
    claims: list[dict[str, int]],
    kappa: list[int],
) -> dict[str, Any]:
    """Check contiguous interval cut inequalities over [a, b] in 1..H."""
    horizon = len(kappa)
    win = validate_migration_windows(claims, horizon)
    if not win["valid"]:
        return {"feasible": False, "window_valid": False, "violations": [{"reason": "empty_or_oob_window"}]}
    norm = win["claims"]
    violations: list[dict[str, int]] = []
    for a in range(1, horizon + 1):
        cap_sum = 0
        for b in range(a, horizon + 1):
            cap_sum += int(kappa[b - 1])
            demand = sum(c["w"] for c in norm if a <= c["r"] and c["d_mig"] <= b)
            if demand > cap_sum:
                violations.append({"a": a, "b": b, "demand": demand, "capacity": cap_sum})
    return {
        "feasible": len(violations) == 0,
        "window_valid": True,
        "violations": violations,
    }


def solve_divisible_maxflow(
    claims: list[dict[str, int]],
    kappa: list[int],
) -> dict[str, Any]:
    """Solve divisible claim migration via NetworkX bipartite max-flow."""
    horizon = len(kappa)
    win = validate_migration_windows(claims, horizon)
    norm = win["claims"]
    total_weight = sum(c["w"] for c in norm)
    if not win["valid"]:
        return {
            "feasible": False,
            "window_valid": False,
            "max_flow": 0,
            "total_weight": total_weight,
        }
    graph = nx.DiGraph()
    source = "SOURCE"
    sink = "SINK"
    for c in norm:
        c_node = f"c_{c['idx']}"
        graph.add_edge(source, c_node, capacity=c["w"])
        for t in range(c["r"], c["d_mig"] + 1):
            graph.add_edge(c_node, f"t_{t}", capacity=c["w"])
    for t in range(1, horizon + 1):
        graph.add_edge(f"t_{t}", sink, capacity=int(kappa[t - 1]))
    flow_value, _ = nx.maximum_flow(graph, source, sink)
    return {
        "feasible": flow_value == total_weight,
        "window_valid": True,
        "max_flow": int(flow_value),
        "total_weight": int(total_weight),
    }


def solve_indivisible_milp(
    claims: list[dict[str, int]],
    kappa: list[int],
) -> dict[str, Any]:
    """Solve exact indivisible migration MILP maximizing migrated claim count.

    Explicitly separates complete feasibility (``status == 0`` and
    ``opt_completed == M``) from max-cardinality partial completion.
    """
    horizon = len(kappa)
    m = len(claims)
    win = validate_migration_windows(claims, horizon)
    if not win["valid"]:
        return {
            "status": 0,
            "window_valid": False,
            "complete_feasible": False,
            "opt_completed": 0,
            "total_claims": m,
            "opt_weight": 0,
            "assignments": [None] * m,
        }
    norm = win["claims"]
    var_map: list[tuple[int, int]] = []
    for c in norm:
        for t in range(c["r"], c["d_mig"] + 1):
            var_map.append((c["idx"], t))
    n_vars = len(var_map)
    if n_vars == 0:
        return {
            "status": 0,
            "window_valid": True,
            "complete_feasible": m == 0,
            "opt_completed": 0,
            "total_claims": m,
            "opt_weight": 0,
            "assignments": [None] * m,
        }

    # Maximize sum x_{i,t} -> minimize -sum x_{i,t}
    c_obj = -np.ones(n_vars, dtype=float)
    a_rows = []
    ub_vals = []

    # At most 1 slot per claim
    for i in range(m):
        row = np.zeros(n_vars, dtype=float)
        for v_idx, (ci, _) in enumerate(var_map):
            if ci == i:
                row[v_idx] = 1.0
        a_rows.append(row)
        ub_vals.append(1.0)

    # Slot capacity constraints
    for t in range(1, horizon + 1):
        row = np.zeros(n_vars, dtype=float)
        for v_idx, (ci, st) in enumerate(var_map):
            if st == t:
                row[v_idx] = float(norm[ci]["w"])
        a_rows.append(row)
        ub_vals.append(float(kappa[t - 1]))

    constraints = optimize.LinearConstraint(np.vstack(a_rows), -np.inf, np.asarray(ub_vals, dtype=float))
    bounds = optimize.Bounds(np.zeros(n_vars), np.ones(n_vars))
    integrality = np.ones(n_vars, dtype=int)

    res = optimize.milp(
        c=c_obj,
        integrality=integrality,
        bounds=bounds,
        constraints=constraints,
        options={"mip_rel_gap": 0.0},
    )
    status = int(res.status)
    assignments: list[int | None] = [None] * m
    if status == 0 and res.x is not None:
        for v_idx, val in enumerate(res.x):
            if val > 0.5:
                ci, st = var_map[v_idx]
                assignments[ci] = st
        opt_completed = int(sum(1 for a in assignments if a is not None))
        opt_weight = int(sum(norm[i]["w"] for i, a in enumerate(assignments) if a is not None))
    else:
        opt_completed = 0
        opt_weight = 0

    return {
        "status": status,
        "window_valid": True,
        "complete_feasible": bool(status == 0 and opt_completed == m),
        "partial_only": bool(status == 0 and opt_completed < m),
        "opt_completed": opt_completed,
        "total_claims": m,
        "witness_migrated_weight": opt_weight,
        "assignments": assignments,
    }


def run_edf_scheduler(
    claims: list[dict[str, int]],
    kappa: list[int],
    order: str = "asc",
) -> dict[str, Any]:
    """Formally specified 4-step non-blocking skipped-item EDF scheduler.

    Step 1: Validate claim windows and initialize remaining slot capacities.
    Step 2: Order valid claims by (d_mig, w, idx) for 'asc' or (d_mig, -w, idx) for 'desc'.
    Step 3: For each slot t = 1..H, scan unscheduled active claims (r <= t <= d_mig)
            in order; assign if w <= rem[t-1], otherwise skip without blocking.
    Step 4: Return completion status, completed count, migrated weight, and schedule.
    """
    if order not in {"asc", "desc"}:
        raise ValueError(f"Unsupported EDF order: {order}")
    horizon = len(kappa)
    m = len(claims)

    # Step 1: Validate windows and initialize state
    win = validate_migration_windows(claims, horizon)
    if not win["valid"]:
        return {
            "order": order,
            "window_valid": False,
            "complete_feasible": False,
            "completed": 0,
            "total_claims": m,
            "migrated_weight": 0,
            "assignments": [None] * m,
            "remaining_capacity": [int(x) for x in kappa],
        }
    norm = win["claims"]
    rem = [int(x) for x in kappa]
    assignments: list[int | None] = [None] * m

    # Step 2: EDF sort with asc/desc weight tie-breaker
    ordered = sorted(
        norm,
        key=lambda c: (c["d_mig"], -c["w"] if order == "desc" else c["w"], c["idx"]),
    )

    # Step 3: Non-blocking skipped-item slot packing
    for t in range(1, horizon + 1):
        for c in ordered:
            idx = c["idx"]
            if assignments[idx] is None and c["r"] <= t <= c["d_mig"]:
                if c["w"] <= rem[t - 1]:
                    rem[t - 1] -= c["w"]
                    assignments[idx] = t

    # Step 4: Summarize output
    completed = sum(1 for a in assignments if a is not None)
    migrated_weight = sum(norm[i]["w"] for i, a in enumerate(assignments) if a is not None)
    return {
        "order": order,
        "window_valid": True,
        "complete_feasible": completed == m,
        "completed": completed,
        "total_claims": m,
        "migrated_weight": migrated_weight,
        "assignments": assignments,
        "remaining_capacity": rem,
    }


def check_wmax_slack_sufficient(
    claims: list[dict[str, int]],
    kappa: list[int],
) -> dict[str, Any]:
    """Check Theorem A.10 / Eq. A.29 common-release w_max slack sufficiency."""
    horizon = len(kappa)
    win = validate_migration_windows(claims, horizon)
    if not win["valid"]:
        return {"sufficient_clipped": False, "sufficient_unclipped": False, "common_release_1": False}
    norm = win["claims"]
    common_r1 = all(c["r"] == 1 for c in norm)
    if not common_r1:
        return {"sufficient_clipped": False, "sufficient_unclipped": False, "common_release_1": False}
    if not norm:
        return {"sufficient_clipped": True, "sufficient_unclipped": True, "common_release_1": True}
    w_max = max(c["w"] for c in norm)
    clipped_ok = all(
        sum(c["w"] for c in norm if c["d_mig"] <= t)
        <= sum(max(0, int(kappa[s - 1]) - (w_max - 1)) for s in range(1, t + 1))
        for t in range(1, horizon + 1)
    )
    unclipped_ok = all(
        sum(c["w"] for c in norm if c["d_mig"] <= t)
        <= sum(int(kappa[s - 1]) for s in range(t)) - t * (w_max - 1)
        for t in range(1, horizon + 1)
    )
    return {
        "sufficient_clipped": clipped_ok,
        "sufficient_unclipped": unclipped_ok,
        "common_release_1": True,
        "w_max": w_max,
    }


def cluster_student_t_ci(cluster_values: list[float] | np.ndarray, alpha: float = 0.05) -> dict[str, float]:
    """Compute cluster-level mean and two-sided Student-t CI."""
    arr = np.asarray(cluster_values, dtype=float)
    n = len(arr)
    mean = float(arr.mean())
    sd = float(arr.std(ddof=1))
    se = sd / math.sqrt(n)
    t_crit = float(stats.t.ppf(1.0 - alpha / 2.0, df=n - 1))
    half = t_crit * se
    return {
        "mean": r10(mean),
        "std": r10(sd),
        "se": r10(se),
        "ci_low": r10(mean - half),
        "ci_high": r10(mean + half),
        "df": n - 1,
    }


def cluster_bootstrap_ci(
    cluster_values: list[float] | np.ndarray,
    seed: int = 19009,
    resamples: int = 10000,
    alpha: float = 0.05,
) -> dict[str, float]:
    """Compute percentile cluster bootstrap CI using PCG64(seed)."""
    arr = np.asarray(cluster_values, dtype=float)
    n = len(arr)
    rng = Generator(PCG64(seed))
    idx = rng.integers(0, n, size=(resamples, n))
    boot_means = arr[idx].mean(axis=1)
    lo = float(np.quantile(boot_means, alpha / 2.0))
    hi = float(np.quantile(boot_means, 1.0 - alpha / 2.0))
    return {
        "seed": seed,
        "resamples": resamples,
        "ci_low": r10(lo),
        "ci_high": r10(hi),
    }


def wilson_ci(successes: int, total: int, alpha: float = 0.05) -> tuple[float, float]:
    """Compute Wilson score confidence interval for a binomial proportion."""
    if total <= 0:
        raise ValueError("total must be positive")
    z = float(stats.norm.ppf(1.0 - alpha / 2.0))
    p = successes / total
    denom = 1.0 + (z * z) / total
    center = (p + (z * z) / (2.0 * total)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * total)) / total)) / denom
    return (r10(max(0.0, center - half)), r10(min(1.0, center + half)))


def welch_and_permutation_test(
    group_a: list[float] | np.ndarray,
    group_b: list[float] | np.ndarray,
    seed: int = 19008,
    resamples: int = 10000,
) -> dict[str, float]:
    """Compute two-sided Welch t-test and 10,000-permutation p-value."""
    a = np.asarray(group_a, dtype=float)
    b = np.asarray(group_b, dtype=float)
    t_res = stats.ttest_ind(a, b, equal_var=False)
    obs_diff = float(a.mean() - b.mean())
    pooled = np.concatenate([a, b])
    na = len(a)
    rng = Generator(PCG64(seed))
    diffs = np.empty(resamples, dtype=float)
    for k in range(resamples):
        perm = rng.permutation(pooled)
        diffs[k] = float(perm[:na].mean() - perm[na:].mean())
    perm_p = float((np.sum(np.abs(diffs) >= abs(obs_diff) - 1e-12) + 1) / (resamples + 1))
    return {
        "mean_diff": r10(obs_diff),
        "welch_t": r10(float(t_res.statistic)),
        "welch_p": r10(float(t_res.pvalue)),
        "permutation_p": r10(perm_p),
        "resamples": resamples,
        "seed": seed,
    }


def fisher_and_newcombe_wilson(
    s1: int, n1: int, s2: int, n2: int, alpha: float = 0.05
) -> dict[str, Any]:
    """Compute Fisher exact p-value and Newcombe-Wilson CI for p1 - p2."""
    table = [[s1, n1 - s1], [s2, n2 - s2]]
    odds_ratio, p_val = stats.fisher_exact(table, alternative="two-sided")
    p1 = s1 / n1
    p2 = s2 / n2
    l1, u1 = wilson_ci(s1, n1, alpha=alpha)
    l2, u2 = wilson_ci(s2, n2, alpha=alpha)
    delta = p1 - p2
    ci_lo = max(-1.0, delta - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2))
    ci_hi = min(1.0, delta + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2))
    return {
        "p1": r10(p1),
        "p2": r10(p2),
        "diff_p1_minus_p2": r10(delta),
        "newcombe_wilson_95": [r10(ci_lo), r10(ci_hi)],
        "fisher_exact_p": r10(float(p_val)),
        "odds_ratio": r10(float(odds_ratio)) if math.isfinite(float(odds_ratio)) else None,
    }


def generate_unrestricted_conjecture_counterexamples(seed: int = 19007) -> dict[str, Any]:
    """Construct and verify unrestricted Conjecture C.1 and C.2 counterexamples."""
    rng = Generator(PCG64(seed))

    # Conjecture C.1 counterexample (unrestricted: interval cuts pass != indivisible feasible,
    # and EDF fails without w_max slack).
    ce1_claims = [
        {"r": 1, "d_mig": 2, "w": 2},
        {"r": 1, "d_mig": 2, "w": 2},
        {"r": 1, "d_mig": 2, "w": 2},
    ]
    ce1_kappa = [3, 3]
    ce1_cuts = check_interval_cuts(ce1_claims, ce1_kappa)
    ce1_flow = solve_divisible_maxflow(ce1_claims, ce1_kappa)
    ce1_milp = solve_indivisible_milp(ce1_claims, ce1_kappa)

    ce2_claims = [
        {"r": 2, "d_mig": 3, "w": 4},
        {"r": 1, "d_mig": 2, "w": 2},
        {"r": 2, "d_mig": 2, "w": 2},
        {"r": 1, "d_mig": 3, "w": 4},
        {"r": 1, "d_mig": 2, "w": 2},
        {"r": 2, "d_mig": 2, "w": 2},
    ]
    ce2_kappa = [7, 7, 7]
    ce2_edf_asc = run_edf_scheduler(ce2_claims, ce2_kappa, "asc")
    ce2_edf_desc = run_edf_scheduler(ce2_claims, ce2_kappa, "desc")
    ce2_milp = solve_indivisible_milp(ce2_claims, ce2_kappa)

    # Randomized search witnesses under seed 19007
    c1_gap_witnesses = 0
    c2_positive_exposure_witnesses = 0
    for _ in range(200):
        c1_w = [int(x) for x in rng.integers(2, 5, size=4)]
        c1_d = [int(x) for x in rng.integers(1, 4, size=4)]
        c2_v = [float(x) for x in rng.dirichlet([1.5, 1.5, 1.5])]
        trial_claims = [{"r": 1, "d_mig": d, "w": w} for w, d in zip(c1_w, c1_d)]
        trial_cap = [5, 5, 5]
        if check_interval_cuts(trial_claims, trial_cap)["feasible"] and not solve_indivisible_milp(trial_claims, trial_cap)["complete_feasible"]:
            c1_gap_witnesses += 1
        # Theorem A.5 style family where singletons are covered but no single set covers all 3
        fam = evaluate_containment_family(c2_v, [[0], [1], [2], [0, 1]])
        if fam["C_val_wc"] > 0.0:
            c2_positive_exposure_witnesses += 1

    # Conjecture C.2 canonical counterexamples:
    # (a) Per-claim containment holds, joint containment fails (C_val_wc = 0.5)
    c2_a = evaluate_containment_family([0.5, 0.5], [[], [0], [1]])
    # (b) Deterministic ownership policy gets 0 while randomized gets 2/3
    c2_b = solve_ownership_minimax_lp([{"a", "b"}, {"b", "c"}, {"a", "c"}], r=0.0)

    return {
        "seed": seed,
        "conjecture_C1_counterexample": {
            "CE1_interval_cuts_feasible": ce1_cuts["feasible"],
            "CE1_divisible_feasible": ce1_flow["feasible"],
            "CE1_indivisible_complete": ce1_milp["complete_feasible"],
            "CE1_indivisible_max_claims": ce1_milp["opt_completed"],
            "CE2_edf_asc_completed": ce2_edf_asc["completed"],
            "CE2_edf_desc_completed": ce2_edf_desc["completed"],
            "CE2_milp_opt_completed": ce2_milp["opt_completed"],
            "randomized_gap_witnesses": c1_gap_witnesses,
        },
        "conjecture_C2_counterexample": {
            "joint_containment_C_val_wc": c2_a["C_val_wc"],
            "triangle_deterministic_best": c2_b["deterministic_binary_refusal_best"],
            "triangle_randomized_V_star": c2_b["V_star_primal"],
            "randomized_positive_exposure_witnesses": c2_positive_exposure_witnesses,
        },
    }


def evaluate_theorem_a4_execution(state: dict[str, Any]) -> dict[str, Any]:
    """Evaluate all 5 Theorem A.4 continuity obligations from concrete state fields.

    Explicitly separates:
    - checkpoint_corrupted (historical checkpoint preservation)
    - ownership_ambiguity (initial ownership disambiguation)
    - authorization_violation (final-boundary exclusion: auth, revocation, destination)
    - state_integrity_violation (ledger-wallet digest, epoch, and value correspondence)
    - deadline_failure (effective migration window & slot capacity schedule)
    - intervention_failure (timely preemption delay >= delta_preempt)
    - operational_freeze (post-migration signer quorum shortfall or escrow freeze)
    """
    checkpoint_corrupted = not (
        bool(state["checkpoint_anchored"])
        and state["checkpoint_root"] == state["expected_checkpoint_root"]
    )
    ownership_ambiguity = not (
        state["resolved_owner"] == state["initial_owner"]
        and not bool(state["ownership_conflict"])
    )
    o1 = not (checkpoint_corrupted or ownership_ambiguity)

    authorization_violation = not (
        bool(state["pq_auth_valid"])
        and not bool(state["revoked_cred_accepted"])
        and state["destination_bound"] == state["expected_destination"]
    )
    o2 = not authorization_violation

    state_integrity_violation = not (
        state["wallet_digest"] == state["ledger_digest"]
        and int(state["wallet_epoch"]) == int(state["ledger_epoch"])
        and int(state["wallet_sats"]) == int(state["ledger_sats"])
    )
    o3 = not state_integrity_violation

    d_mig = int(state["Delta"]) - int(state["c_fin"])
    slot = state["assigned_slot"]
    deadline_failure = (
        d_mig < int(state["r"])
        or slot is None
        or int(slot) < int(state["r"])
        or int(slot) > d_mig
        or int(state["slot_load"]) > int(state["slot_capacity"])
    )
    intervention_failure = float(state["delay"]) >= float(state["delta_preempt"])
    o4 = not (deadline_failure or intervention_failure)

    operational_freeze = not (
        int(state["post_mig_signers"]) >= int(state["post_mig_quorum"])
        and not bool(state["post_mig_escrow_frozen"])
    )
    o5 = not operational_freeze

    all_pass = bool(o1 and o2 and o3 and o4 and o5)
    return {
        "O1": o1,
        "O2": o2,
        "O3": o3,
        "O4": o4,
        "O5": o5,
        "all_pass": all_pass,
        "any_fail": not all_pass,
        "failure_modes": {
            "checkpoint_corrupted": checkpoint_corrupted,
            "ownership_ambiguity": ownership_ambiguity,
            "authorization_violation": authorization_violation,
            "state_integrity_violation": state_integrity_violation,
            "deadline_failure": deadline_failure,
            "intervention_failure": intervention_failure,
            "operational_freeze": operational_freeze,
        },
    }


def _baseline_a4_state() -> dict[str, Any]:
    return {
        "checkpoint_anchored": True,
        "checkpoint_root": "chk-root-01",
        "expected_checkpoint_root": "chk-root-01",
        "resolved_owner": "owner-alpha",
        "initial_owner": "owner-alpha",
        "ownership_conflict": False,
        "pq_auth_valid": True,
        "revoked_cred_accepted": False,
        "destination_bound": "dest-pq-01",
        "expected_destination": "dest-pq-01",
        "wallet_digest": "digest-e10",
        "ledger_digest": "digest-e10",
        "wallet_epoch": 10,
        "ledger_epoch": 10,
        "wallet_sats": 100000,
        "ledger_sats": 100000,
        "r": 1,
        "Delta": 4,
        "c_fin": 1,
        "assigned_slot": 2,
        "slot_load": 3,
        "slot_capacity": 5,
        "delay": 46.0,
        "delta_preempt": 120.0,
        "post_mig_signers": 2,
        "post_mig_quorum": 2,
        "post_mig_escrow_frozen": False,
    }


def build_theorem_a4_premise_removal_witnesses() -> list[dict[str, Any]]:
    """Construct 5 premise-removal witness pairs (one per Theorem A.4 obligation).

    Each pair demonstrates that removing a sufficient premise removes the
    guarantee (failure_witness) without necessarily causing failure in every
    execution (benign_execution_witness).
    """
    base = _baseline_a4_state()
    witnesses: list[dict[str, Any]] = []

    # O1: Checkpoint and initial ownership
    w1_fail = {**base, "checkpoint_anchored": False, "resolved_owner": "owner-rogue", "ownership_conflict": True}
    w1_benign_relaxed = {**base, "checkpoint_backup_mirror": False}  # optional backup mirror removed; primary intact
    witnesses.append({
        "obligation": "O1_checkpoint_and_initial_ownership",
        "removed_premise": "Anchored historical checkpoint & unique initial-owner resolution",
        "failure_witness": {"state": w1_fail, "eval": evaluate_theorem_a4_execution(w1_fail)},
        "benign_execution_witness": {
            "note": "Secondary backup mirror omitted, yet primary anchored checkpoint and owner remain intact.",
            "state": w1_benign_relaxed,
            "eval": evaluate_theorem_a4_execution(w1_benign_relaxed),
        },
    })

    # O2: Final-boundary exclusion
    w2_fail = {**base, "revoked_cred_accepted": True, "destination_bound": "dest-attacker"}
    w2_benign_relaxed = {**base, "static_revocation_guard_enabled": False}  # guard disabled, no adversary submits revoked tx
    witnesses.append({
        "obligation": "O2_final_boundary_exclusion",
        "removed_premise": "Final-boundary revoked-credential exclusion and destination binding",
        "failure_witness": {"state": w2_fail, "eval": evaluate_theorem_a4_execution(w2_fail)},
        "benign_execution_witness": {
            "note": "Static revocation guard disabled, yet no revoked credential or unbound destination was submitted in this execution.",
            "state": w2_benign_relaxed,
            "eval": evaluate_theorem_a4_execution(w2_benign_relaxed),
        },
    })

    # O3: State correspondence
    w3_fail = {**base, "wallet_epoch": 8, "wallet_digest": "digest-stale-08"}
    w3_benign_relaxed = {**base, "non_binding_memo_field_synced": False}  # metadata memo unsynced, canonical digest/epoch/sats match
    witnesses.append({
        "obligation": "O3_state_correspondence",
        "removed_premise": "Ledger-wallet canonical digest, epoch, and satoshi correspondence",
        "failure_witness": {"state": w3_fail, "eval": evaluate_theorem_a4_execution(w3_fail)},
        "benign_execution_witness": {
            "note": "Auxiliary metadata memo unsynchronized, yet canonical ledger-wallet digest, epoch, and satoshis still match.",
            "state": w3_benign_relaxed,
            "eval": evaluate_theorem_a4_execution(w3_benign_relaxed),
        },
    })

    # O4: Timely migration and intervention (plus explicit w_max slack premise removal witness!)
    w4_fail = {**base, "delay": 132.0}  # intervention failure while deadline holds
    w4_benign_claims = [{"r": 1, "d_mig": 2, "w": 2}, {"r": 1, "d_mig": 2, "w": 2}]
    w4_benign_kappa = [2, 2]  # violates w_max slack: sum(max(0, k - 1)) = 2 < 4, yet EDF finishes!
    w4_benign_edf = run_edf_scheduler(w4_benign_claims, w4_benign_kappa, "asc")
    w4_benign_slack = check_wmax_slack_sufficient(w4_benign_claims, w4_benign_kappa)
    witnesses.append({
        "obligation": "O4_timely_migration_and_intervention",
        "removed_premise": "Bounded preemption delay (delta_preempt) and Theorem A.10 w_max capacity slack",
        "failure_witness": {"state": w4_fail, "eval": evaluate_theorem_a4_execution(w4_fail)},
        "benign_execution_witness": {
            "note": "Theorem A.10 w_max capacity slack premise is violated (2 < 4), yet non-blocking EDF still completes 2/2 claims.",
            "wmax_slack_check": w4_benign_slack,
            "edf_result": w4_benign_edf,
            "state": base,
            "eval": evaluate_theorem_a4_execution(base),
        },
    })

    # O5: Operational liveness
    w5_fail = {**base, "post_mig_signers": 1, "post_mig_escrow_frozen": True}
    w5_benign_relaxed = {**base, "spare_standby_signer_online": False, "post_mig_signers": 2, "post_mig_quorum": 2}
    witnesses.append({
        "obligation": "O5_operational_liveness",
        "removed_premise": "Post-migration signer quorum availability and non-frozen escrow liveness",
        "failure_witness": {"state": w5_fail, "eval": evaluate_theorem_a4_execution(w5_fail)},
        "benign_execution_witness": {
            "note": "Redundant standby signer offline (redundant margin removed), yet primary 2-of-2 quorum remains live and unfrozen.",
            "state": w5_benign_relaxed,
            "eval": evaluate_theorem_a4_execution(w5_benign_relaxed),
        },
    })

    return witnesses
