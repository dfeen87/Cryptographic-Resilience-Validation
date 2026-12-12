"""Finite matched strategy families and conditional Pareto frontiers."""
from dataclasses import dataclass, field
from itertools import combinations
import json
from math import inf

from ._contract import Document, Input, canonical, normalize, read_document
from .exceptions import ValidationError
from .migration import MigrationReportingEngine, _comparison_context, _digest
from ._structure import Graph, unique_rows


@dataclass(frozen=True, init=False)
class MigrationStrategyAssessment:
    """Generated local result, not a recommendation or authenticated evidence."""
    _json: str = field(repr=False)

    @classmethod
    def _create(cls, data):
        obj = object.__new__(cls)
        object.__setattr__(obj, "_json", canonical(read_document(data, "migration_strategy_assessment")))
        return obj

    def to_dict(self) -> Document:
        return json.loads(self._json)

    def to_json(self) -> str:
        return self._json

    def redacted_summary(self) -> Document:
        d = self.to_dict()
        return {"schema_version": "1.0.0", "strategy_count": len(d["strategies"]),
                "unresolved_count": len(d["unresolved_strategy_ids"]),
                "objective_frontier_count": len(d["objective_frontier"]["strategy_ids"]),
                "goal_aware_frontier_count": len(d["goal_aware_frontier"]["strategy_ids"]),
                "operational_assurance": "not_established"}


def _terminal_accounting(model, goals, report):
    """Account for each initial lineage exactly once, at the modeled terminal stage."""
    initial = [a for a in model["assets"] if "predecessor_id" not in a]
    confirmed = {a["predecessor_id"]: a for a in model["assets"] if "confirmed_stage" in a}
    reached = 0
    for asset in initial:
        terminal = asset
        while terminal["id"] in confirmed:
            terminal = confirmed[terminal["id"]]
        goal = goals[asset["id"]]
        if all(terminal[key] == goal[key] for key in ("governance_targets", "settlement_targets")):
            reached += asset["value_sats"]
    total = sum(a["value_sats"] for a in initial)
    return {"initial_sats": total, "declared_goal_matched_sats": reached,
            "declared_goal_shortfall_sats": total - reached,
            "pending_sats": report["timeline"][-1]["pending_sats"],
            "unresolved_sats_by_stage": report["assessment"]["migration"]["unresolved_sats_by_stage"],
            "coverage_status": "declared_only" if report["assessment"]["completeness"] == "complete" else "unresolved"}


def _vector(row, goal_aware):
    metrics = row["report"]["assessment"]["migration"]
    if any(metrics[k]["kind"] == "unknown" for k in ("J1", "J2", "J3")):
        return None
    # Minimize every coordinate; infinity is internal only.
    j1 = inf if metrics["J1"]["kind"] == "infinite" else metrics["J1"]["value"]
    v = (-j1, metrics["J2"]["value"], metrics["J3"]["value"])
    return (*v, row["terminal"]["declared_goal_shortfall_sats"]) if goal_aware else v


def _dominates(a, b):
    return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))


def _frontier(rows, goal_aware):
    vectors = {row["id"]: _vector(row, goal_aware) for row in rows}
    known = {k: v for k, v in vectors.items() if v is not None}
    relations = []
    for a, b in combinations(sorted(known), 2):
        x, y = known[a], known[b]
        relation = ("equal" if x == y else "left_dominates" if _dominates(x, y)
                    else "right_dominates" if _dominates(y, x) else "tradeoff")
        relations.append({"left_id": a, "right_id": b, "relation": relation})
    members = [{"id": k, "dominated_by": sorted(j for j in known if _dominates(known[j], v)),
                "tied_with": sorted(j for j in known if j != k and known[j] == v)}
               for k, v in sorted(known.items())]
    return {"status": "no_evaluable_strategies" if not known else
            "conditional_known_subset" if len(known) != len(rows) else "complete_declared_family",
            "strategy_ids": [m["id"] for m in members if not m["dominated_by"]],
            "members": members, "pairwise_relations": relations}


class MigrationStrategyEngine:
    """Assess at most eight matched strategies and two explicit Pareto fronts.

    Neither frontier is an operational assurance claim or an optimizer over
    unenumerated schedules. Unknown outcomes never enter numerical comparisons.
    """

    def assess(self, family: Input) -> MigrationStrategyAssessment:
        data = normalize(read_document(family, "migration_strategy_family"))
        strategies = unique_rows(data["strategies"], "id")
        goals = unique_rows(data["terminal_goals"], "initial_asset_id")
        t = data["trajectory"]
        first = next(iter(strategies.values()))["specification"]
        context = _comparison_context(first, t)
        for row in strategies.values():
            if _comparison_context(row["specification"], t) != context:
                raise ValidationError("Strategy family requires matched graph, initial assets, assumptions, target, clock and adversary")
        initial = {a["id"] for a in first["assets"] if "predecessor_id" not in a}
        if set(goals) != initial:
            raise ValidationError("Terminal goals must cover exactly the initial cohort")
        graph = Graph.load(first)
        for goal in goals.values():
            graph.family(goal["governance_targets"])
            graph.family(goal["settlement_targets"])
        engine = MigrationReportingEngine()
        rows = []
        for name, row in sorted(strategies.items()):
            model = row["specification"]
            report = engine.assess(model, t).to_dict()
            rows.append({"id": name, "report": report,
                         "terminal": _terminal_accounting(model, goals, report)})
        unresolved = [row["id"] for row in rows if _vector(row, False) is None]
        output = {"schema_version": "1.0.0", "contract": "migration_strategy_assessment",
                  "family_digest": _digest(data), "context_digest": _digest(context),
                  "terminal_goals": data["terminal_goals"], "strategies": rows,
                  "unresolved_strategy_ids": unresolved,
                  "objective_frontier": _frontier(rows, False),
                  "goal_aware_frontier": _frontier(rows, True),
                  "operational_assurance": "not_established",
                  "limitations": ["finite_declared_strategy_family", "not_a_strategy_recommendation",
                                  "goal_match_is_exact_declared_target_family_not_semantic_equivalence",
                                  "pending_and_unresolved_value_reported_separately",
                                  "unknown_strategies_excluded_from_numeric_frontiers",
                                  "local_sensitive_report"]}
        output["assessment_digest"] = _digest(output)
        return MigrationStrategyAssessment._create(output)
