"""Registered sensitivity experiments: budget and trajectory changes."""
from copy import deepcopy
from pathlib import Path
from runpy import run_path
import json
from crv.migration_sensitivity import MigrationSensitivityEngine

ENGINE = MigrationSensitivityEngine()
BASE = run_path(str(Path(__file__).with_name("migration_strategies.py")))

def trajectory(mode, budget, **extra):
    return {"schema_version":"1.0.0", "contract":"adversarial_trajectory",
            "mode":mode, "failure_budget":budget, "math_irreversible":True, **extra}

def study(family, scenarios):
    return {"schema_version":"1.0.0", "contract":"migration_sensitivity_study",
            "strategies":family["strategies"], "terminal_goals":family["terminal_goals"],
            "scenarios":[{"id":name,"trajectory":t} for name,t in scenarios]}

def budget_study():
    return study(BASE["family"](), [(f"budget-{b}",trajectory("static",b)) for b in range(3)])

def rotation_study():
    base = {"schema_version":"1.0.0","contract":"asset_migration","scope_id":"rotation-stress",
            "assumption_ids":["modeled-remediation"],"dependency_coverage":"declared_complete",
            "route_coverage":"declared_complete","asset_coverage":"declared_complete","target_cut":1,
            "graph":{"roots":[{"id":c,"stratum":"infra"} for c in "abc"],
                     "components":[{"id":"rule-"+c,"roots":[c]} for c in "abc"]},
            "stages":[{"dwell_hours":h,"governance_targets":[],"unresolved_sats":0} for h in (0,1,2,1)],
            "assets":[{"id":"initial","value_sats":100,"governance_targets":[],"settlement_targets":[["rule-a"]]}]}
    rotate=deepcopy(base)
    rotate["assets"] += [
        {"id":"middle","value_sats":100,"predecessor_id":"initial","authorized_stage":1,
         "confirmed_stage":2,"governance_targets":[],"settlement_targets":[["rule-b"]]},
        {"id":"terminal","value_sats":100,"predecessor_id":"middle","authorized_stage":2,
         "confirmed_stage":3,"governance_targets":[],"settlement_targets":[["rule-c"]]}]
    family={"strategies":[{"id":"rotate","specification":rotate},{"id":"stay","specification":base}],
            "terminal_goals":[{"initial_asset_id":"initial","governance_targets":[],"settlement_targets":[["rule-c"]]}]}
    rem=[{"stage":i,"roots":list("abc"),"assumption_id":"modeled-remediation"} for i in (2,3)]
    return study(family, [
        ("static-one",trajectory("static",1)),
        ("persistent-one",trajectory("persistent",1)),
        ("mobile-one",trajectory("mobile",1)),
        ("mobile-frozen",trajectory("mobile",1,acquisition_rate=0)),
        ("remediated-one",trajectory("remediated",1,assumed_remediations=rem)),
        ("persistent-two",trajectory("persistent",2)),
        ("restricted-a",trajectory("static",1,allowed_roots=["a"])),
    ])

def run():
    budget=ENGINE.assess(budget_study()).to_dict()
    rotation=ENGINE.assess(rotation_study()).to_dict()
    b={s["id"]:s for s in budget["scenarios"]}
    assert b["budget-0"]["goal_aware_frontier"]["strategy_ids"]==["balanced","early-alternative","large-first"]
    assert b["budget-2"]["goal_aware_frontier"]["strategy_ids"]==["balanced","large-first"]
    assert budget["robust_unresolved_strategy_ids"]==["unresolved"]
    r={s["id"]:s for s in rotation["scenarios"]}
    for name,hours in (("static-one",2),("persistent-one",2),("mobile-one",4),
                       ("mobile-frozen",2),("remediated-one",4),("persistent-two",3),("restricted-a",1)):
        cell=next(c for c in r[name]["cells"] if c["id"]=="rotate")
        assert cell["metrics"]["J2"]["value"]==hours, name
        assert cell["metrics"]["J3"]["value"]==100*hours, name
    assert any(x["trace_relation"]=="nonnested" for x in rotation["trace_relations"])
    assert rotation["robust_goal_aware_frontier"]["strategy_ids"]==["rotate"]
    return {"profile":"phase8e3-registered-synthetic-v1","budget":budget,"rotation":rotation}

if __name__=="__main__":
    print(json.dumps(run(),sort_keys=True,separators=(",",":"),ensure_ascii=True))
