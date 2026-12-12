"""Assess declared value-time exposure for a fixed modeled schedule."""

from functools import lru_cache
from itertools import combinations
from math import comb, inf

from appendix_bcd_validation_engine import BTC_MAX_SUPPLY_SATS, solve_min_cut_id_mhs

from ._contract import MAX_SAFE_INTEGER
from ._structure import Graph, require_refs, union_families, unique_rows
from .exceptions import ResourceLimitError, ValidationError

MAX_CUT_WORK = 2_000_000

METRICS = {"J1": "initiating_roots", "J2": "hours", "J3": "satoshi_hours"}


def _lineage(document: dict, graph: Graph) -> tuple[list, int]:
    assets = unique_rows(document["assets"], "id")
    stages = document["stages"]
    successors = {}
    for asset in assets.values():
        predecessor = asset.get("predecessor_id")
        authorized = asset.get("authorized_stage")
        confirmed = asset.get("confirmed_stage")
        if predecessor is None:
            if authorized is not None or confirmed is not None:
                raise ValidationError("Initial outputs cannot carry a migration transition")
            continue
        if predecessor not in assets or predecessor == asset["id"] or predecessor in successors:
            raise ValidationError("Lineage requires one declared distinct predecessor per successor")
        prior = assets[predecessor]
        prior_start = prior.get("confirmed_stage", 0)
        if "predecessor_id" in prior and "confirmed_stage" not in prior:
            raise ValidationError("A pending successor cannot serve as a live predecessor")
        if authorized is None or not prior_start <= authorized < len(stages):
            raise ValidationError("Authorization must reference a stage with a live predecessor")
        if confirmed is not None and not authorized < confirmed < len(stages):
            raise ValidationError("Confirmation must follow authorization within the modeled horizon")
        if asset["value_sats"] != prior["value_sats"]:
            raise ValidationError("This lineage model requires value-preserving successors")
        successors[predecessor] = asset

    asset_families = {
        asset_id: (graph.family(asset["governance_targets"]), graph.family(asset["settlement_targets"]))
        for asset_id, asset in assets.items()
    }
    stage_models = []
    max_value_time = 0
    for index, stage in enumerate(stages):
        governance = graph.family(stage["governance_targets"])
        live = []
        for asset_id, asset in assets.items():
            start = asset.get("confirmed_stage", len(stages) if "predecessor_id" in asset else 0)
            end = successors.get(asset_id, {}).get("confirmed_stage", len(stages))
            if not start <= index < end:
                continue
            per_output_gov, per_output_settlement = asset_families[asset_id]
            require_refs(per_output_gov, governance, "live output governance targets in the stage")
            live.append((asset["value_sats"], union_families([per_output_gov, per_output_settlement])))
        tracked = sum(value for value, _ in live)
        if tracked + stage["unresolved_sats"] > BTC_MAX_SUPPLY_SATS:
            raise ValidationError("Stage inventory exceeds the integer-satoshi supply limit")
        hours = stage["dwell_hours"]
        max_value_time += hours * (tracked + stage["unresolved_sats"])
        combined = union_families([governance, *(family for _, family in live)])
        stage_models.append((hours, combined, live))
    if max_value_time > MAX_SAFE_INTEGER:
        raise ResourceLimitError("Inventory value-time exceeds the JSON exact-integer range")
    if not any(hours for hours, _, _ in stage_models):
        raise ValidationError("The modeled horizon must have positive elapsed time")
    pending = sum(assets[predecessor]["value_sats"] for predecessor, successor in successors.items()
                  if "confirmed_stage" not in successor)
    return stage_models, pending


def _adversary(document: dict, graph: Graph, stages: int, assumptions: list) -> tuple:
    mode = document["mode"]
    allowed = sorted(document.get("allowed_roots", graph.roots))
    require_refs(allowed, graph.roots, "adversarial initiating roots")
    budget = min(document["failure_budget"], len(allowed))
    rate = document.get("acquisition_rate")
    math_roots = frozenset(root for root, stratum in graph.roots.items() if stratum == "math")
    if mode == "static" and rate is not None:
        raise ValidationError("An acquisition rate is defined only for mobile trajectories")
    if "static_failure_sets" in document and mode != "static":
        raise ValidationError("Explicit failure sets are supported only for static trajectories")
    if "assumed_remediations" in document and mode != "remediated":
        raise ValidationError("Remediation assumptions require remediated mode")
    remediations = {}
    for stage, row in unique_rows(document.get("assumed_remediations", []), "stage").items():
        require_refs([row["assumption_id"]], assumptions, "remediation assumptions")
        if stage >= stages or any(graph.roots.get(root) not in {"auth", "infra"} for root in row["roots"]):
            raise ValidationError("Remediation requires an incoming stage and infrastructure or authority roots")
        require_refs(row["roots"], allowed, "admissible remediation roots")
        remediations[stage] = frozenset(row["roots"])

    if "static_failure_sets" in document:
        states = [frozenset(state) for state in document["static_failure_sets"]]
        if len(set(states)) != len(states):
            raise ValidationError("Duplicate static failure set")
        for state in states:
            require_refs(state, allowed, "static failure set")
            if len(state) > budget:
                raise ValidationError("Static failure set exceeds the failure budget")
    else:
        if sum(comb(len(allowed), size) for size in range(budget + 1)) > 64:
            raise ResourceLimitError("Undeclared trajectory family exceeds 64 failure states")
        states = [frozenset(state) for size in range(budget + 1) for state in combinations(allowed, size)]

    def permits(stage: int, before: frozenset[str], after: frozenset[str]) -> bool:
        if mode == "static":
            return before == after
        removed = before - after
        if document["math_irreversible"] and removed & math_roots:
            return False
        if rate is not None and len(after - before) > rate:
            return False
        if mode == "mobile":
            return True
        return removed <= remediations.get(stage, frozenset())

    return states, permits


def _optimize(stage_models: list, graph: Graph, states: list, permits, threshold: int) -> dict:
    @lru_cache(maxsize=8192)
    def residual(family, failed):
        result = solve_min_cut_id_mhs(graph.spec(family), failed)
        return inf if result.kappa is None else result.kappa

    # Each objective tracks its own optimal prefix and witness, with stable state order for ties.
    values = [{state: (inf if key == "J1" else 0, []) for state in states} for key in METRICS]
    for index, (hours, composite, live) in enumerate(stage_models):
        next_values = [{} for _ in METRICS]
        for state in states:
            cut = residual(composite, state)
            exposure = sum(sats for sats, family in live if residual(family, state) < threshold)
            rewards = (cut if index else inf, hours if cut < threshold else 0, hours * exposure)
            for objective, prefixes in enumerate(values):
                options = (
                    ((min(previous, rewards[0]) if objective == 0 else previous + rewards[objective]), trace)
                    for prior, (previous, trace) in prefixes.items()
                    if not index or permits(index, prior, state)
                )
                choose = min if objective == 0 else max
                best = choose(options, key=lambda option: option[0], default=None)
                if best is not None:
                    score, trace = best
                    next_values[objective][state] = (score, [*trace, sorted(state)])
        values = next_values

    output = {}
    for objective, (key, unit) in enumerate(METRICS.items()):
        choose = min if objective == 0 else max
        value, trace = choose(values[objective].values(), key=lambda option: option[0])
        result = {"unit": unit, "witness": trace, "kind": "infinite" if value == inf else "exact"}
        if value != inf:
            result["value"] = value
        output[key] = result
    return output


def assess(document: dict, trajectory: dict) -> tuple[dict, str, list[str]]:
    graph = Graph.load(document)
    if len(graph.roots) > 8:
        raise ResourceLimitError("Migration assessment supports at most eight initiating roots")
    stage_models, pending = _lineage(document, graph)
    states, permits = _adversary(trajectory, graph, len(stage_models), document["assumption_ids"])
    unresolved = [stage["unresolved_sats"] for stage in document["stages"]]
    limitations = ["availability_unevaluated", "physical_independence_unestablished",
                   "fixed_schedule_only", "financial_loss_unevaluated"]
    blockers = []
    if any(document[field] == "incomplete" for field in ("dependency_coverage", "route_coverage")):
        blockers.append("omitted_dependencies_or_routes")
    if document["asset_coverage"] == "incomplete" or any(unresolved):
        blockers.append("unknown_or_unresolved_asset_value")
    if not states:
        blockers.append("empty_feasible_family")
    # A conservative work bound counts root subsets times targets over all state queries.
    target_work = sum(max(1, len(composite)) + sum(max(1, len(family)) for _, family in live)
                      for _, composite, live in stage_models)
    if not blockers and target_work * len(states) * (1 << len(graph.roots)) > MAX_CUT_WORK:
        raise ResourceLimitError("Migration residual-cut workload exceeds the exact search profile")
    metrics = ({key: {"kind": "unknown", "unit": unit} for key, unit in METRICS.items()}
               if blockers else _optimize(stage_models, graph, states, permits, document["target_cut"]))
    result = {**metrics, "pending_migration_sats": pending, "unresolved_sats_by_stage": unresolved,
              "target_cut": document["target_cut"], "trajectory_mode": trajectory["mode"],
              "admissible_state_count": len(states), "dwell_hours_by_stage": [stage[0] for stage in stage_models]}
    return result, "unresolved" if blockers else "complete", limitations + blockers
