"""Finite trajectory and settlement experiments under the frozen protocol."""
import itertools
import random
from fractions import Fraction

from experiments.phase7b_cuts import min_finite


def subsets(roots, limit):
    return [frozenset(c) for k in range(limit + 1) for c in itertools.combinations(roots, k)]


def residual(cuts, failed):
    """Direct clutter contraction for explicit initiating-root cut families."""
    return min((len(set(cut) - failed) for cut in cuts), default=None)


def below(cut, threshold):
    return cut is not None and cut < threshold


def stage_metrics(stage, failed, threshold):
    traces = []
    assets = stage["assets"]
    for asset in assets:
        k_u = residual(asset["cuts"], failed)
        if below(k_u, threshold):
            traces.append(asset["id"])
    k_total = min_finite([residual(stage["governance"], failed)] + [
        residual(a["cuts"], failed) for a in assets
    ])
    if len({a["id"] for a in assets}) != len(assets):
        raise ValueError("A stage inventory contains duplicate output identities")
    return k_total, sum(a["sats"] for a in assets if a["id"] in traces), traces


def score(stages, trace, threshold):
    metrics = [stage_metrics(stage, f, threshold) for stage, f in zip(stages, trace)]
    j1 = min_finite([k for k, _, _ in metrics[1:]])
    j2 = sum(stage["hours"] for stage, (k, _, _) in zip(stages, metrics) if below(k, threshold))
    j3 = sum(stage["hours"] * sats for stage, (_, sats, _) in zip(stages, metrics))
    return j1, j2, j3


def reductions_in_trace(name, trace, math_roots, remediation, cap):
    for t, (before, after) in enumerate(zip(trace, trace[1:]), 1):
        dropped = before - after
        if name.startswith("static") and before != after:
            return False
        if name == "persistent" and dropped:
            return False
        if name == "math_irreversible" and dropped & math_roots:
            return False
        if name in {"remediated", "rate_limited", "mixed"} and dropped - remediation.get(t, frozenset()):
            return False
        if name == "rate_limited" and len(after - before) > cap:
            return False
        if name == "mixed" and len(after - before) > 1:
            return False
    return True


MODELS = ("static_full", "static_restricted", "unrestricted_mobile", "persistent",
          "remediated", "rate_limited", "math_irreversible", "mixed")


def trajectory_case(seed, p):
    rng = random.Random(seed)
    roots = sorted(("a", "b", "c", "m", "n"))
    math_roots = frozenset({"m", "n"})
    amounts = [rng.randint(30, 200), rng.randint(10, 130), rng.randint(20, 250)]
    operational = rng.sample(["a", "b", "c"], 3)
    governance = [[operational[0], "n"], [operational[1], "n"], [operational[2], "m"], ["a", "m", "n"]]
    stage_controls = [[operational[0], "m"], [operational[1], "m"], [operational[2], "n"], ["b", "m", "n"]]
    stages = [
        {"hours": 1, "governance": [governance[t]], "assets": [
            {"id": "u1", "sats": amounts[0], "cuts": [stage_controls[t]]},
            {"id": "u2", "sats": amounts[1], "cuts": [["m", "n"] if t < 3 else ["a", "m", "n"]]},
            {"id": "u3", "sats": amounts[2], "cuts": [["a", "b", "c"] if t < 2 else stage_controls[t]]},
        ]}
        for t in range(p["horizon"])
    ]
    states = subsets(roots, p["budget"])
    rem = {1: frozenset([operational[0]]), 2: frozenset([operational[1]])}
    if len(states) ** len(stages) > p["max_candidates"]:
        return {"seed": seed, "status": "resource_limit", "candidates": len(states) ** len(stages)}
    case_result = {name: [] for name in MODELS}
    for trace in itertools.product(states, repeat=len(stages)):
        atom = score(stages, trace, p["threshold"])
        for name in MODELS:
            if name == "static_restricted" and not trace[0] <= {operational[0]}:
                continue
            if reductions_in_trace(name, trace, math_roots, rem, p["acquisition_rate"]):
                case_result[name].append((trace, atom))
    results = {}
    for name, cases in case_result.items():
        objectives = (min_finite([v[0] for _, v in cases]), max(v[1] for _, v in cases), max(v[2] for _, v in cases))
        optimizers = [{t for t, v in cases if v[i] == objectives[i]} for i in range(3)]
        def export(t):
            return [sorted(f) for f in t]
        witnesses = [export(min(ts, key=lambda trace: tuple(tuple(sorted(s)) for s in trace))) for ts in optimizers]
        overlap = len(optimizers[1] & optimizers[2])
        results[name] = {"trace_count": len(cases), "J1": objectives[0], "J2": objectives[1], "J3": objectives[2],
                         "witnesses_J1_J2_J3": witnesses, "optimal_counts": list(map(len, optimizers)),
                         "J2_J3_optimizer_overlap": overlap}
    return {"seed": seed, "status": "optimal", "stages": stages, "math_roots": sorted(math_roots),
            "restricted_root": operational[0], "remediation": {t: sorted(v) for t, v in rem.items()}, "results": results}


def inventory(seed, protocol):
    rng = random.Random(seed)
    p = protocol["migration"]
    assets = []
    for i in range(p["asset_count"]):
        identity = f"u{i + 1}"
        risk_set = rng.sample(("m0", "m1", "m2"), 1 + i % 2)
        assets.append({"id": identity, "successor": f"{identity}-successor", "sats": rng.randint(5, 85) * 10**8,
                       "legacy_cut": sorted(risk_set), "terminal_cut": ["m0", "m1", "m2"],
                       "weight": rng.randint(1, 2), "fee": rng.randint(1, 3),
                       "delay": rng.randint(p["confirm_delay_min"], p["confirm_delay_max"])})
    return assets


def fits(indices, assets, capacity, funds):
    return (
        sum(assets[i]["weight"] for i in indices) <= capacity
        and sum(assets[i]["fee"] for i in indices) <= funds
    )


def heuristic(assets, strategy, capacity, funds, horizon):
    unscheduled = set(range(len(assets)))
    schedule = [0] * len(assets)
    popularity = {r: sum(r in a["legacy_cut"] for a in assets) for r in ("m0", "m1", "m2")}
    def rank(i):
        a = assets[i]
        value = a["sats"]
        risk = 3 if len(a["legacy_cut"]) == 1 else len(a["legacy_cut"])
        priority = {
            "smallest_first": -value, "largest_first": value, "exposure_risk": value * risk,
            "value_per_resource": Fraction(value, a["weight"]),
            "dependency_aware": value * sum(popularity[r] for r in a["legacy_cut"]) / len(a["legacy_cut"]),
        }[strategy]
        return -priority, a["id"]

    for t in range(1, horizon - 1):
        if strategy == "batch":
            if t == 1:
                continue
            options = [ii for k in range(len(unscheduled) + 1)
                       for ii in itertools.combinations(sorted(unscheduled), k) if fits(ii, assets, capacity, funds)]
            picked = min(options, key=lambda ii: (-len(ii), -sum(assets[i]["sats"] for i in ii), ii))
        else:
            picked = ()
            for i in sorted(unscheduled, key=rank):
                if fits(picked + (i,), assets, capacity, funds):
                    picked += (i,)
        for i in picked:
            schedule[i] = t
            funds -= assets[i]["fee"]
            unscheduled.remove(i)
    return tuple(schedule)


def schedule_record(assets, schedule, policy, threshold, budget, horizon, include_trace=False):
    confirmations = [t + a["delay"] if t else None for t, a in zip(schedule, assets)]
    stage_data = []
    controls = [["m0", "m1"], ["m0"] if policy == "drop_before_add" else ["m0", "m1", "m2"]]
    for t in range(horizon):
        gov = controls[t] if t < 2 else ["m0", "m1", "m2"]
        items = []
        for a, at in zip(assets, confirmations):
            confirmed = at is not None and at <= t
            items.append({"id": a["successor"] if confirmed else a["id"], "sats": a["sats"],
                          "cuts": [a["terminal_cut"] if confirmed else a["legacy_cut"]]})
        stage_data.append({"hours": 1, "governance": [gov], "assets": items})
    # All three threat roots are mathematical and irreversible. Every admissible
    # trajectory is dominated by the constant trajectory equal to its final set.
    failures = subsets(("m0", "m1", "m2"), budget)
    scores = [(score(stage_data, (f,) * horizon, threshold), f) for f in failures]
    j1 = min_finite([v[0] for v, _ in scores])
    j2 = max(v[1] for v, _ in scores)
    j3 = max(v[2] for v, _ in scores)
    optimizing_failure = next(f for v, f in scores if v[2] == j3)
    remaining = [a for a, at in zip(assets, confirmations) if at is None or at >= horizon]
    record = {"J1": j1, "J2": j2, "J3": j3, "remaining_outputs": len(remaining),
              "remaining_sats": sum(a["sats"] for a in remaining),
              "completion_time": None if remaining else max(confirmations),
              "fee_units": sum(a["fee"] for a, t in zip(assets, schedule) if t),
              "resource_units": sum(a["weight"] for a, t in zip(assets, schedule) if t),
              "authorization": dict(zip((a["id"] for a in assets), schedule)),
              "confirmation": dict(zip((a["id"] for a in assets), confirmations))}
    if include_trace:
        record["optimizing_constant_failure"] = sorted(optimizing_failure)
        record["stages"] = [
            {"stage": t, "outputs": stage["assets"], "governance": stage["governance"],
             "exposed_ids": stage_metrics(stage, optimizing_failure, threshold)[2]}
            for t, stage in enumerate(stage_data)
        ]
    return record


def dominates(a, b):
    return all(x <= y for x, y in zip(a, b)) and a != b


def objective_vector(row, horizon):
    return (-row["J1"], row["J2"], row["J3"], row["remaining_outputs"],
            row["completion_time"] if row["completion_time"] is not None else horizon + 1, row["fee_units"],
            row["resource_units"], row["remaining_sats"])


def optimize_schedules(assets, policy, capacity, p):
    horizon = p["horizon"]
    assignments = (horizon - 1) ** len(assets)
    if assignments > p["max_exact_assignments"]:
        return {"status": "resource_limit", "assignments": assignments, "pareto": [], "optimum": None}
    front = {}
    best = None
    visited = 0
    params = (policy, p["threshold"], p["budget"], horizon)
    for plan in itertools.product(range(horizon - 1), repeat=len(assets)):
        restricted = [tuple(i for i, x in enumerate(plan) if x == t) for t in range(1, horizon - 1)]
        fees = sum(a["fee"] for a, t in zip(assets, plan) if t)
        if fees > p["fee_budget"] or not all(fits(group, assets, capacity, p["fee_budget"]) for group in restricted):
            continue
        visited += 1
        row = schedule_record(assets, plan, *params)
        vector = objective_vector(row, horizon)
        exact_key = (row["remaining_outputs"], *vector[:3], vector[4], vector[5], plan)
        if best is None or exact_key < best[0]:
            best = exact_key, plan
        if vector not in front and not any(dominates(candidate, vector) for candidate in front):
            front = {v: old for v, old in front.items() if not dominates(vector, v)}
            front[vector] = row
    return {"status": "optimal", "assignments": assignments, "feasible_assignments": visited,
            "pareto": [front[v] for v in sorted(front)],
            "optimum": schedule_record(assets, best[1], *params, include_trace=True)}


def migration_rows(protocol):
    p = protocol["migration"]
    for seed, capacity, policy in itertools.product(protocol["seeds"], p["capacities"], p["governance"]):
        assets = inventory(seed, protocol)
        rows = {}
        for strategy in p["strategies"]:
            if strategy == "exact_lexicographic":
                continue
            plan = heuristic(assets, strategy, capacity, p["fee_budget"], p["horizon"])
            rows[strategy] = schedule_record(assets, plan, policy, p["threshold"], p["budget"], p["horizon"],
                                             include_trace=True)
        exact = optimize_schedules(assets, policy, capacity, p)
        yield {"seed": seed, "capacity": capacity, "governance": policy, "assets": assets,
               "fee_budget": p["fee_budget"], "horizon": p["horizon"], "strategies": rows, "exact": exact}
