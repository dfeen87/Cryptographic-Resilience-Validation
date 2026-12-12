"""Bounded sensitivity of matched migration strategies to declared adversary families."""
from dataclasses import dataclass, field
from itertools import combinations
import json
from math import inf

from ._contract import Document, Input, canonical, normalize, read_document
from .exceptions import ComputationError, ResourceLimitError, ValidationError
from ._migration import _adversary, _lineage
from ._structure import Graph, unique_rows
from .migration import _digest
from .migration_strategies import MigrationStrategyEngine, _dominates

MAX_CELLS = 48
MAX_MATRIX_CUT_WORK = 8_000_000
OBJECTIVES = ("J1", "J2", "J3")


@dataclass(frozen=True, init=False)
class MigrationSensitivityAssessment:
    """Generated compact local scenario report; not a deployment assurance result."""
    _json: str = field(repr=False)

    @classmethod
    def _create(cls, data):
        obj = object.__new__(cls)
        object.__setattr__(obj, "_json", canonical(read_document(data, "migration_sensitivity_assessment")))
        return obj

    def to_dict(self) -> Document:
        return json.loads(self._json)

    def to_json(self) -> str:
        return self._json

    def redacted_summary(self) -> Document:
        d = self.to_dict()
        return {"schema_version": "1.0.0", "scenario_count": len(d["scenarios"]),
                "strategy_count": len(d["stability"]),
                "unresolved_cell_count": sum(len(s["unresolved_strategy_ids"]) for s in d["scenarios"]),
                "robust_evaluable_count": len(d["robust_envelopes"]),
                "operational_assurance": "not_established"}


def _trace_profile(trajectory, graph, stages, assumptions):
    states, permits = _adversary(trajectory, graph, stages, assumptions)
    states = frozenset(states)
    # Every admissible state is available initially and has a self-loop at
    # every stage. Thus each permitted edge extends to a full trace.
    edges = tuple(frozenset((a, b) for a in states for b in states if permits(i, a, b))
                  for i in range(1, stages))
    if any((a, a) not in edge for edge in edges for a in states):
        raise ComputationError("Trajectory profile lacks required self transitions")
    return states, edges


def _inclusion(a, b):
    if not a[0] or not b[0]:
        return "empty_family"
    ab = a[0] <= b[0] and all(x <= y for x, y in zip(a[1], b[1]))
    ba = b[0] <= a[0] and all(y <= x for x, y in zip(a[1], b[1]))
    return "equal" if ab and ba else "left_subset" if ab else "right_subset" if ba else "nonnested"


def _metric_value(metric):
    return inf if metric["kind"] == "infinite" else metric["value"]


def _known(cell):
    return all(cell["metrics"][k]["kind"] != "unknown" for k in OBJECTIVES)


def _vector(cell):
    return (-_metric_value(cell["metrics"]["J1"]),
            _metric_value(cell["metrics"]["J2"]),
            _metric_value(cell["metrics"]["J3"]))


def _verify_order(smaller, larger):
    """Larger feasible trace set cannot improve adversarial worst-case objectives."""
    count = 0
    other = {c["id"]: c for c in larger["cells"]}
    for cell in smaller["cells"]:
        peer = other[cell["id"]]
        if _known(cell) and _known(peer):
            if any(a > b for a, b in zip(_vector(cell), _vector(peer))):
                raise ComputationError("Nested trajectory families violate objective monotonicity")
            count += 1
    return count


def _front(vectors, total):
    return {"status": "no_evaluable_strategies" if not vectors else
            "complete_declared_family" if len(vectors) == total else "conditional_known_subset",
            "strategy_ids": sorted(k for k, v in vectors.items()
                                   if not any(_dominates(w, v) for w in vectors.values()))}


def _aggregate(scenarios, ids):
    stability, envelopes = [], []
    for name in ids:
        cells = [(s["id"], next(c for c in s["cells"] if c["id"] == name)) for s in scenarios]
        known = [(sid, c) for sid, c in cells if _known(c)]
        row = {"id": name, "known_scenario_ids": [sid for sid, _ in known],
               "unknown_scenario_ids": [sid for sid, c in cells if not _known(c)]}
        for key in ("objective", "goal_aware"):
            row[key+"_nondominated_scenario_ids"] = [s["id"] for s in scenarios
                                                     if name in s[key+"_frontier"]["strategy_ids"]]
        stability.append(row)
        # Do not silently omit unknown scenarios from a worst-case envelope.
        if len(known) != len(scenarios):
            continue
        worst = {}
        for k in OBJECTIVES:
            scores = [(sid, _metric_value(c["metrics"][k])) for sid, c in known]
            value = (min if k == "J1" else max)(v for _, v in scores)
            metric = {"kind": "infinite"} if value == inf else {"kind": "exact", "value": value}
            worst[k] = {"metric": metric, "scenario_ids": [sid for sid, v in scores if v == value]}
        goals = {c["goal_shortfall_sats"] for _, c in known}
        if len(goals) != 1:
            raise ComputationError("Terminal goal accounting changed across adversaries")
        envelopes.append({"id": name, "worst": worst, "goal_shortfall_sats": goals.pop()})
    vectors = {r["id"]: (-_metric_value(r["worst"]["J1"]["metric"]),
                         _metric_value(r["worst"]["J2"]["metric"]),
                         _metric_value(r["worst"]["J3"]["metric"])) for r in envelopes}
    goal_vectors = {r["id"]: (*vectors[r["id"]], r["goal_shortfall_sats"]) for r in envelopes}
    return stability, envelopes, _front(vectors, len(ids)), _front(goal_vectors, len(ids))


class MigrationSensitivityEngine:
    """Evaluate the same schedules under two to eight explicitly declared adversaries."""

    def assess(self, study: Input) -> MigrationSensitivityAssessment:
        data = normalize(read_document(study, "migration_sensitivity_study"))
        strategies = unique_rows(data["strategies"], "id")
        scenarios = unique_rows(data["scenarios"], "id")
        if len(strategies) * len(scenarios) > MAX_CELLS:
            raise ResourceLimitError("Sensitivity matrix exceeds 48 strategy/scenario cells")
        first = next(iter(strategies.values()))["specification"]
        graph = Graph.load(first)
        if len(graph.roots) > 8:
            raise ResourceLimitError("Migration assessment supports at most eight initiating roots")
        n = len(first["stages"])
        assumptions = first["assumption_ids"]
        profiles = {name: _trace_profile(row["trajectory"], graph, n, assumptions)
                    for name, row in sorted(scenarios.items())}
        # Conservative aggregate workload bound, including incomplete cases.
        work = 0
        for row in strategies.values():
            model = row["specification"]
            g = Graph.load(model)
            if len(g.roots) > 8:
                raise ResourceLimitError("Migration assessment supports at most eight initiating roots")
            stage_models, _ = _lineage(model, g)
            targets = sum(max(1, len(composite)) + sum(max(1, len(family)) for _, family in live)
                          for _, composite, live in stage_models)
            work += targets * sum(len(p[0]) for p in profiles.values()) * (1 << len(g.roots))
            if work > MAX_MATRIX_CUT_WORK:
                raise ResourceLimitError("Sensitivity matrix exceeds aggregate exact-cut work profile")
        engine = MigrationStrategyEngine()
        outputs = []
        for name, row in sorted(scenarios.items()):
            family = {"schema_version": "1.0.0", "contract": "migration_strategy_family",
                      "strategies": data["strategies"], "terminal_goals": data["terminal_goals"],
                      "trajectory": row["trajectory"]}
            assessed = engine.assess(family).to_dict()
            cells = []
            for strategy in assessed["strategies"]:
                report = strategy["report"]
                result = report["assessment"]["migration"]
                cells.append({"id": strategy["id"], "report_digest": report["report_digest"],
                              "input_digest": report["assessment"]["input_digest"],
                              "metrics": {k: result[k] for k in OBJECTIVES},
                              "pending_sats": strategy["terminal"]["pending_sats"],
                              "goal_shortfall_sats": strategy["terminal"]["declared_goal_shortfall_sats"],
                              "unresolved_sats_by_stage": strategy["terminal"]["unresolved_sats_by_stage"]})
            outputs.append({"id": name, "trajectory": row["trajectory"],
                            "strategy_assessment_digest": assessed["assessment_digest"],
                            "state_count": len(profiles[name][0]), "cells": cells,
                            "unresolved_strategy_ids": assessed["unresolved_strategy_ids"],
                            **{key+"_frontier": {k: assessed[key+"_frontier"][k] for k in ("status", "strategy_ids")}
                               for key in ("objective", "goal_aware")}})
        by_id = {s["id"]: s for s in outputs}
        relations = []
        for a, b in combinations(sorted(profiles), 2):
            relation = _inclusion(profiles[a], profiles[b])
            checked = 0
            if relation in ("left_subset", "equal"):
                checked = _verify_order(by_id[a], by_id[b])
            if relation in ("right_subset", "equal"):
                checked = _verify_order(by_id[b], by_id[a])
            relations.append({"left_id": a, "right_id": b, "trace_relation": relation,
                              "monotonicity_checked_strategy_count": checked})
        ids = sorted(strategies)
        stability, envelopes, objective, goal = _aggregate(outputs, ids)
        result = {"schema_version": "1.0.0", "contract": "migration_sensitivity_assessment",
                  "study_digest": _digest(data), "scenarios": outputs, "trace_relations": relations,
                  "stability": stability, "robust_envelopes": envelopes,
                  "robust_objective_frontier": objective, "robust_goal_aware_frontier": goal,
                  "robust_unresolved_strategy_ids": sorted(set(ids) - {r["id"] for r in envelopes}),
                  "operational_assurance": "not_established",
                  "limitations": ["finite_declared_scenarios_only", "separate_worst_case_objectives",
                                  "envelope_not_jointly_attainable_by_one_trace",
                                  "known_subset_frontiers_conditional", "no_strategy_recommendation",
                                  "assumed_remediation_not_verified", "local_sensitive_report"]}
        result["assessment_digest"] = _digest(result)
        return MigrationSensitivityAssessment._create(result)
