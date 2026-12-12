"""Registered bounded scaling and consolidation; synthetic models only."""
import argparse
from copy import deepcopy
from hashlib import sha256
from itertools import combinations
import json
from math import comb
from pathlib import Path
import platform
from statistics import median
from time import perf_counter_ns

from crv import ResilienceEngine, ResourceLimitError, SDK_VERSION
from crv.migration import MigrationReportingEngine
from crv.migration_sensitivity import MigrationSensitivityEngine

ENGINE=ResilienceEngine()
MIGRATION=MigrationReportingEngine()
KEYS=("J1","J2","J3")

def graph(n):
    return {"roots":[{"id":f"r{i}","stratum":"infra"} for i in range(n)],
            "components":[{"id":f"c{i}","roots":[f"r{i}"]} for i in range(n)]}

def structure(n):
    return {"schema_version":"1.0.0","contract":"dependency_inventory","scope_id":"scaling",
            "assumption_ids":["synthetic-unit-cost"],"graph":graph(n),"dependency_coverage":"declared_complete",
            "governance":{"coverage":"declared_complete","paths":[{"id":"gov","targets":[[f"c{i}" for i in range(n)]]}]},
            "settlement":{"coverage":"declared_complete","paths":[{"id":"settle","targets":[["c0"]]}]}}

def schedule(n,stages):
    return {"schema_version":"1.0.0","contract":"asset_migration","scope_id":"scaling",
            "assumption_ids":["synthetic-unit-cost"],"graph":graph(n),"dependency_coverage":"declared_complete",
            "route_coverage":"declared_complete","asset_coverage":"declared_complete","target_cut":n,
            "stages":[{"dwell_hours":int(i>0),"governance_targets":[],"unresolved_sats":0} for i in range(stages)],
            "assets":[{"id":"asset","value_sats":100,"governance_targets":[],
                       "settlement_targets":[[f"c{i}" for i in range(n)]]}]}

def trajectory(budget):
    return {"schema_version":"1.0.0","contract":"adversarial_trajectory","mode":"mobile",
            "failure_budget":budget,"math_irreversible":True}

def structure_case(n):
    result=ENGINE.assess_structure(structure(n)).to_dict()["structure"]
    cut=result["governance"]["cut"]
    assert cut["lower"]["value"]<=n<=cut["upper"]["value"]
    assert cut["upper"]["value"]==n and set(cut["witness"])=={f"r{i}" for i in range(n)}
    assert result["settlement"]["cut"]["lower"]["value"]==1
    assert result["composite"]["lower"]["value"]==1
    if n<=8:
        assert cut["kind"]=="exact" and cut["lower"]["value"]==n
    return {"roots":n,"known_exact_cut":n,"reported_kind":cut["kind"],
            "lower":cut["lower"]["value"],"upper":cut["upper"]["value"],"settlement_cut":1,
            "root_subsets":1<<n}

def migration_case(n,stages,budget):
    report=MIGRATION.assess(schedule(n,stages),trajectory(budget)).to_dict()
    m=report["assessment"]["migration"]
    expected=(n-budget,stages-1 if budget else 0,100*(stages-1) if budget else 0)
    assert all(m[k]["kind"]=="exact" for k in KEYS)
    assert tuple(m[k]["value"] for k in KEYS)==expected
    assert all(r["tracked_sats"]==100 and r["pending_sats"]==0 for r in report["timeline"])
    assert len(report["witness_replays"])==3
    states=sum(comb(n,i) for i in range(budget+1))
    assert m["admissible_state_count"]==states
    return {"roots":n,"stages":stages,"budget":budget,"states":states,
            "cartesian_trace_candidates":states**stages,"objectives":list(expected),
            "cut_work_bound":2*stages*states*(1<<n)}

def rejected(fn,phrase):
    try:
        fn()
    except ResourceLimitError as exc:
        assert phrase in str(exc),str(exc)
        return "resource_limit_rejected"
    raise AssertionError("Expected rejection: "+phrase)

def resource_controls():
    root=rejected(lambda:MIGRATION.assess(schedule(9,2),trajectory(0)),"eight initiating roots")
    state=rejected(lambda:MIGRATION.assess(schedule(8,2),trajectory(3)),"64 failure states")
    m=schedule(8,8)
    targets=[]
    for size in (1,2,3):
        targets.extend([list(t) for t in combinations([f"c{i}" for i in range(8)],size)])
    m["assets"]=[{"id":f"asset-{i}","value_sats":1,"governance_targets":[],
                  "settlement_targets":targets[:32]} for i in range(16)]
    work=rejected(lambda:MIGRATION.assess(m,trajectory(2)),"residual-cut workload")
    model=schedule(2,2)
    study={"schema_version":"1.0.0","contract":"migration_sensitivity_study",
           "strategies":[{"id":f"strategy-{i}","specification":deepcopy(model)} for i in range(8)],
           "scenarios":[{"id":f"scenario-{i}","trajectory":trajectory(0)} for i in range(7)],
           "terminal_goals":[{"initial_asset_id":"asset","governance_targets":[],
                              "settlement_targets":[["c0","c1"]]}]}
    matrix=rejected(lambda:MigrationSensitivityEngine().assess(study),"48 strategy/scenario cells")
    return {"migration_roots":root,"trajectory_states":state,"migration_work":work,"sensitivity_cells":matrix}

def tasks():
    for n in (4,8,12,16,20,24):
        yield f"structure-{n}",structure_case,(n,)
    for n in (2,4,8):
        for stages in (2,4,8):
            for budget in (0,1):
                yield f"migration-{n}-{stages}-{budget}",migration_case,(n,stages,budget)
    yield "migration-8-8-2",migration_case,(8,8,2)

def run():
    rows={"structure":[],"migration":[]}
    for name,fn,args in tasks():
        rows["structure" if name.startswith("structure") else "migration"].append(fn(*args))
    return {"profile":"phase8f4-bounded-scaling-v1","sdk_version":SDK_VERSION,**rows,
            "resource_controls":resource_controls(),
            "limitations":["closed_form_synthetic_controls","bounded_not_universal_scaling",
                           "cartesian_count_not_enumerated_by_optimizer","no_operational_assurance"]}

def timings(distribution):
    rows=[]
    for name,fn,args in tasks():
        fn(*args)
        elapsed=[]
        for _ in range(3):
            start=perf_counter_ns()
            fn(*args)
            elapsed.append(perf_counter_ns()-start)
        rows.append({"case":name,"samples_ns":elapsed,"median_ns":median(elapsed)})
    return {"profile":"phase8f4-observational-timing-v1","distribution":distribution,
            "python":platform.python_version(),"platform":platform.platform(),
            "machine":platform.machine(),"rows":rows,
            "limitations":["shared_ci_runner","wall_clock_includes_validation_and_receipts",
                           "not_deterministic","not_a_performance_guarantee"]}

def consolidate(directory):
    reports={}
    hashes={}
    for key,name in (("integrated","crv-phase8f1-integrated.json"),
                     ("randomized","crv-phase8f2-randomized.json"),
                     ("reference","crv-phase8f3-reference.json"),
                     ("scaling","crv-phase8f4-scaling.json")):
        raw=(Path(directory)/name).read_bytes()
        hashes[key]=sha256(raw).hexdigest()
        reports[key]=json.loads(raw)
    a,b,c,s=(reports[k] for k in ("integrated","randomized","reference","scaling"))
    assert a["profile"]=="phase8f1-integrated-cross-layer-v1"
    assert b["profile"]=="phase8f2-registered-synthetic-v1"
    assert c["profile"]=="phase8f3-independent-reference-v1"
    assert s["profile"]=="phase8f4-bounded-scaling-v1"
    assert all(x["sdk_version"]==SDK_VERSION for x in reports.values())
    assert b["seeds"]==c["seeds"] and b["trials_per_seed"]==c["trials_per_seed"]==8
    assert len(a["architectures"])==8 and len(a["evidence_controls"])==5
    assert all(a["wallet_projection"]["rejected_controls"].values())
    assert (a["comparisons"]["matched_cells"],a["comparisons"]["matched_pairwise_comparisons"],
            a["comparisons"]["unknown_pairs"])==(18,45,15)
    assert b["base_architectures"]==40 and b["assessment_cells"]==640
    assert b["comparison_counts"]=={"shared_incidence":320,"earlier_confirmation":320,"nested_adversaries":480}
    assert c["randomized_reference_cells"]==640 and c["metamorphic_checks"]==120 and c["counterexamples"]==0
    assert sum(x["cells"] for x in c["studies"])==32
    assert sum(x["scenario_frontiers"]+x["robust_frontiers"] for x in c["studies"])==24
    assert len(c["edge_controls"])==9
    assert len(b["rows"])==len(c["rows"])==40
    assert [(r["seed"],r["trial"]) for r in b["rows"]]==[(r["seed"],r["trial"]) for r in c["rows"]]
    assert len(s["structure"])==6 and len(s["migration"])==19 and len(s["resource_controls"])==4
    return {"profile":"phase8f-integrated-qualification-v1","sdk_version":SDK_VERSION,
            "report_file_sha256":hashes,
            "integrated":{"architectures":8,"evidence_controls":5,"cross_contract_rejections":4,
                          "matched_cells":18,"matched_pairs":45,"unknown_pairs":15},
            "randomized":{"base_architectures":40,"assessment_cells":640,"paired_vectors":1120,
                          "coordinate_checks":3360,"strict_coordinate_changes":b["strict_coordinate_changes"],
                          "strict_governance_cut_decreases":b["strict_governance_cut_decreases"]},
            "reference":{"randomized_cells":640,"randomized_admissible_traces":c["randomized_admissible_traces"],
                         "metamorphic_checks":120,"sensitivity_cells":32,"frontiers":24,"edge_controls":9,
                         "detected_mismatches":0},
            "scaling":{"structural_cases":6,"migration_cases":19,"resource_controls":4,
                       "structural_intervals":s["structure"]},
            "limitations":["same_registered_populations_not_independent_samples",
                           "conditional_mathematical_models","no_external_replication","no_operational_assurance"]}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument("--timing",choices=("wheel","sdist"))
    group.add_argument("--consolidate",type=Path)
    args=parser.parse_args()
    result=timings(args.timing) if args.timing else consolidate(args.consolidate) if args.consolidate else run()
    print(json.dumps(result,sort_keys=True,separators=(",",":"),ensure_ascii=True))
