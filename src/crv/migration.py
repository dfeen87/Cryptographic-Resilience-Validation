"""Local migration assessment reporting; no wallet access or transaction execution."""
from dataclasses import dataclass, field
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import json
from math import inf

from ._contract import Document, Input, canonical, normalize, read_document
from .api import ResilienceEngine
from .exceptions import ComputationError, ValidationError
from ._migration import METRICS, _adversary
from ._structure import Graph, union_families


def _digest(data):
    return "sha256:" + sha256(canonical(data).encode("ascii")).hexdigest()


@dataclass(frozen=True, init=False)
class MigrationReport:
    """Generated immutable local report. Digests do not authenticate inputs."""
    _json: str = field(repr=False)

    @classmethod
    def _create(cls, data):
        obj = object.__new__(cls)
        object.__setattr__(obj, "_json", canonical(read_document(data, "migration_report")))
        return obj

    def to_dict(self) -> Document:
        return json.loads(self._json)

    def to_json(self) -> str:
        return self._json

    def redacted_summary(self) -> Document:
        data = self.to_dict()
        return {"schema_version": "1.0.0", "stage_count": len(data["timeline"]),
                "completeness": data["assessment"]["completeness"],
                "witness_replay_count": len(data["witness_replays"]),
                "operational_assurance": "not_established"}


@dataclass(frozen=True, init=False)
class MigrationComparison:
    """Generated immutable matched-pair comparison, not a strategy recommendation."""
    _json: str = field(repr=False)

    @classmethod
    def _create(cls, data):
        obj = object.__new__(cls)
        object.__setattr__(obj, "_json", canonical(read_document(data, "migration_comparison")))
        return obj

    def to_dict(self) -> Document:
        return json.loads(self._json)

    def to_json(self) -> str:
        return self._json


def _ledger(model, graph):
    # The original assessment has already validated one-to-one lineage.
    assets = {a["id"]: a for a in model["assets"]}
    successors = {a["predecessor_id"]: a for a in assets.values() if "predecessor_id" in a}
    n = len(model["stages"])
    initial = sum(a["value_sats"] for a in assets.values() if "predecessor_id" not in a)
    elapsed, rows, models = 0, [], []
    for index, stage in enumerate(model["stages"]):
        live = [a for a in assets.values()
                if a.get("confirmed_stage", n if "predecessor_id" in a else 0) <= index
                < successors.get(a["id"], {}).get("confirmed_stage", n)]
        pending = sum(a["value_sats"] for a in successors.values()
                      if a["authorized_stage"] <= index < a.get("confirmed_stage", n))
        confirmed = sum(a["value_sats"] for a in successors.values() if a.get("confirmed_stage") == index)
        tracked = sum(a["value_sats"] for a in live)
        if tracked != initial or pending > tracked:
            raise ComputationError("Migration ledger does not conserve modeled value")
        hours = stage["dwell_hours"]
        rows.append({"stage": index, "start_hour": elapsed, "dwell_hours": hours,
                     "live_output_count": len(live), "tracked_sats": tracked,
                     "unresolved_sats": stage["unresolved_sats"], "pending_sats": pending,
                     "confirmed_transition_sats": confirmed})
        elapsed += hours
        per_output = [(a["value_sats"], union_families([
            graph.family(a["governance_targets"]), graph.family(a["settlement_targets"])]))
            for a in live]
        models.append((hours, union_families([graph.family(stage["governance_targets"]),
                                             *(family for _, family in per_output)]), per_output))
    return rows, models


def _replay(model, trajectory, graph, stage_models, result):
    """Check reported witnesses using direct closure and exhaustive subset enumeration.

    This validates witness feasibility and attained objective values, not global
    optimality independently of the existing dynamic-programming solver.
    """
    states, permits = _adversary(trajectory, graph, len(stage_models), model["assumption_ids"])
    state_set = set(states)
    @lru_cache(maxsize=256)
    def blast(failed):
        closure = set(failed)
        while True:
            expanded = closure | {b for a in closure for b in graph.reductions.get(a, ())}
            if expanded == closure:
                break
            closure = expanded
        return frozenset(name for name, roots in graph.deps.items() if roots & closure)

    @lru_cache(maxsize=8192)
    def cut(family, failed):
        remaining = sorted(set(graph.roots) - failed)
        if not family:
            return inf
        for k in range(len(remaining) + 1):
            for extra in combinations(remaining, k):
                reached = blast(failed | frozenset(extra))
                if any(target <= reached for target in family):
                    return k
        return inf

    replays = []
    threshold = model["target_cut"]
    for objective in METRICS:
        metric = result[objective]
        if metric["kind"] == "unknown":
            continue
        trace = [frozenset(row) for row in metric["witness"]]
        if len(trace) != len(stage_models) or any(state not in state_set for state in trace):
            raise ComputationError("Migration witness has an inadmissible state")
        if any(not permits(i, trace[i-1], trace[i]) for i in range(1, len(trace))):
            raise ComputationError("Migration witness has an inadmissible transition")
        rows, cuts = [], []
        for index, ((hours, composite, live), failed) in enumerate(zip(stage_models, trace)):
            k = cut(composite, failed)
            cuts.append(k)
            exposed = sum(sats for sats, family in live if cut(family, failed) < threshold)
            rows.append({"stage": index, "failed_roots": sorted(failed),
                         "residual_cut": {"kind": "infinite"} if k == inf else {"kind": "exact", "value": k},
                         "below_target": k < threshold, "exposed_sats": exposed,
                         "exposed_satoshi_hours": hours * exposed})
        attained = (min(cuts[1:]) if objective == "J1" else
                    sum(stage_models[i][0] for i, k in enumerate(cuts) if k < threshold) if objective == "J2"
                    else sum(r["exposed_satoshi_hours"] for r in rows))
        expected = inf if metric["kind"] == "infinite" else metric["value"]
        if attained != expected:
            raise ComputationError("Migration witness replay disagrees with solver objective")
        replays.append({"objective": objective, "status": "attainment_verified", "stages": rows})
    return replays


def _comparison_context(model, trajectory):
    # Exact same initial inventory, clock, graph, assumptions and adversary.
    # Only subsequent governance targets and modeled transition schedules may vary.
    return {"scope_id": model["scope_id"], "graph": model["graph"],
            "assumption_ids": model["assumption_ids"], "target_cut": model["target_cut"],
            "initial_assets": [a for a in model["assets"] if "predecessor_id" not in a],
            "initial_governance": model["stages"][0]["governance_targets"],
            "dwell_hours": [s["dwell_hours"] for s in model["stages"]],
            "trajectory": trajectory}


class MigrationReportingEngine:
    """Report and compare explicitly declared fixed migration schedules locally."""

    def assess(self, specification: Input, trajectory: Input) -> MigrationReport:
        model = normalize(read_document(specification, "asset_migration"))
        adversary = normalize(read_document(trajectory, "adversarial_trajectory"))
        receipt = ResilienceEngine().assess_migration(model, adversary).to_dict()
        graph = Graph.load(model)
        timeline, stage_models = _ledger(model, graph)
        metrics = receipt["migration"]
        if timeline[-1]["pending_sats"] != metrics["pending_migration_sats"]:
            raise ComputationError("Migration ledger disagrees with pending value")
        replays = _replay(model, adversary, graph, stage_models, metrics)
        data = {"schema_version": "1.0.0", "contract": "migration_report",
                "assessment": receipt, "timeline": timeline, "witness_replays": replays,
                "operational_assurance": "not_established",
                "limitations": ["declared_lineage_only", "witness_attainment_not_independent_optimality",
                                "no_transaction_execution", "local_sensitive_report",
                                "unresolved_metrics_not_imputed"]}
        data["report_digest"] = _digest(data)
        return MigrationReport._create(data)

    def compare(self, baseline: Input, candidate: Input, trajectory: Input) -> MigrationComparison:
        a = normalize(read_document(baseline, "asset_migration"))
        b = normalize(read_document(candidate, "asset_migration"))
        t = normalize(read_document(trajectory, "adversarial_trajectory"))
        if _comparison_context(a, t) != _comparison_context(b, t):
            raise ValidationError("Matched comparison requires equal initial inventory, graph, assumptions, clock and adversary")
        left, right = self.assess(a, t).to_dict(), self.assess(b, t).to_dict()
        old, new = left["assessment"]["migration"], right["assessment"]["migration"]
        comparisons = []
        for name in METRICS:
            x, y = old[name], new[name]
            def value(metric):
                return inf if metric["kind"] == "infinite" else metric["value"]
            if "unknown" in (x["kind"], y["kind"]):
                direction = "unknown"
            else:
                p, q = value(x), value(y)
                direction = "equal" if p == q else "better" if (q > p if name == "J1" else q < p) else "worse"
            comparisons.append({"objective": name, "direction": direction})
        directions = {row["direction"] for row in comparisons}
        relation = ("unknown" if "unknown" in directions else "tradeoff" if {"better", "worse"} <= directions
                    else "candidate_dominates" if "better" in directions else
                    "baseline_dominates" if "worse" in directions else "equal")
        data = {"schema_version": "1.0.0", "contract": "migration_comparison",
                "context_digest": _digest(_comparison_context(a, t)),
                "baseline_report": left, "candidate_report": right, "objectives": comparisons,
                "objective_relation": relation, "operational_assurance": "not_established",
                "limitations": ["objective_relation_excludes_pending_and_unresolved_value",
                                "not_a_strategy_recommendation", "matched_declared_models_only"]}
        data["comparison_digest"] = _digest(data)
        return MigrationComparison._create(data)
