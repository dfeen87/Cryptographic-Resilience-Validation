"""Synthetic matched schedule family: objective and terminal-goal trade-offs."""
from copy import deepcopy
from crv.migration_strategies import MigrationStrategyEngine

GOAL = [["rule-a", "rule-b"]]
ALT = [["rule-a", "rule-c"]]

def family():
    initial = [{"id": name, "value_sats": value, "governance_targets": [],
                "settlement_targets": [["rule-a"]]}
               for name, value in (("large", 100), ("small", 10))]
    model = {"schema_version": "1.0.0", "contract": "asset_migration", "scope_id": "synthetic-pareto",
             "assumption_ids": ["declared-incidence", "modeled-confirmation"],
             "dependency_coverage": "declared_complete", "route_coverage": "declared_complete",
             "asset_coverage": "declared_complete", "target_cut": 2,
             "graph": {"roots": [{"id": "root-"+c, "stratum": "math"} for c in "abc"],
                       "components": [{"id": "rule-"+c, "roots": ["root-"+c]} for c in "abc"]},
             "stages": [{"dwell_hours": h, "governance_targets": [], "unresolved_sats": 0}
                        for h in (0,1,2,1)], "assets": initial}
    def strategy(name, times, policy=GOAL):
        m = deepcopy(model)
        for asset, stage in zip(initial, times):
            if stage == "none":
                continue
            nxt = {"id": asset["id"]+"-next", "predecessor_id": asset["id"],
                   "value_sats": asset["value_sats"], "governance_targets": [],
                   "settlement_targets": deepcopy(policy), "authorized_stage": 0}
            if stage is not None:
                nxt["confirmed_stage"] = stage
            m["assets"].append(nxt)
        return {"id": name, "specification": m}
    rows = [strategy("balanced", (2,2)), strategy("large-first", (1,3)),
            strategy("early-alternative", (1,1), ALT), strategy("deferred", (None,None)),
            strategy("no-op", ("none","none"))]
    unknown = strategy("unresolved", (2,2))
    unknown["specification"]["stages"][2]["unresolved_sats"] = 1
    unknown["specification"]["asset_coverage"] = "incomplete"
    rows.append(unknown)
    return {"schema_version": "1.0.0", "contract": "migration_strategy_family",
            "trajectory": {"schema_version": "1.0.0", "contract": "adversarial_trajectory",
                           "mode": "static", "failure_budget": 0, "math_irreversible": True},
            "terminal_goals": [{"initial_asset_id": a["id"], "governance_targets": [],
                                "settlement_targets": deepcopy(GOAL)} for a in initial],
            "strategies": rows}

def run():
    result = MigrationStrategyEngine().assess(family())
    d = result.to_dict()
    rows = {r["id"]:r for r in d["strategies"]}
    def values(name):
        m=rows[name]["report"]["assessment"]["migration"]
        return tuple(m[k]["value"] for k in ("J1","J2","J3"))
    assert values("balanced") == (1,1,110)
    assert values("large-first") == (1,3,30)
    assert values("early-alternative") == (2,0,0)
    assert values("deferred") == values("no-op") == (1,4,440)
    assert d["objective_frontier"]["strategy_ids"] == ["early-alternative"]
    assert d["goal_aware_frontier"]["strategy_ids"] == ["balanced","early-alternative","large-first"]
    assert d["unresolved_strategy_ids"] == ["unresolved"]
    assert rows["no-op"]["terminal"]["pending_sats"] == 0
    assert rows["no-op"]["terminal"]["declared_goal_shortfall_sats"] == 110
    return result

if __name__ == "__main__":
    print(run().to_json())
