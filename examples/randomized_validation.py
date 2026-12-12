"""Registered Phase 8F.2 synthetic matched randomized experiments.

SHA-256 counter generator for stable cross-version fixtures; not a security RNG.
No wallet or network operations. No inference to a real architecture population.
"""
from copy import deepcopy
from hashlib import sha256
import json
from crv import ResilienceEngine, SDK_VERSION
from crv.migration import MigrationReportingEngine

SEEDS=(2026121201,2026121202,2026121203,2026121204,2026121205)
TRIALS=8
PROFILES=(("static-zero","static",0),("static-one","static",1),
          ("persistent-one","persistent",1),("mobile-one","mobile",1))
ASSUMPTION="synthetic-common-outcome"
STRUCT=ResilienceEngine()
MIGRATION=MigrationReportingEngine()


class FixtureRandom:
    def __init__(self,seed):
        self.seed=seed
        self.counter=0

    def below(self,n):
        # Exact uniform rejection from a 64-bit SHA-256 counter word.
        limit=(1<<64)-((1<<64)%n)
        while True:
            word=int.from_bytes(sha256(f"crv-8f2:{self.seed}:{self.counter}".encode("ascii")).digest()[:8],"big")
            self.counter+=1
            if word<limit:
                return word%n


def fixture(seed,trial):
    rng=FixtureRandom(f"{seed}:{trial}")
    n=4+rng.below(5)
    names=[f"r{i}" for i in range(n)]
    shared=names[-1]
    roots=[{"id":r,"stratum":"math" if rng.below(3)==0 else "infra"} for r in names]
    # Reserved root is present but has no baseline component incidence.
    roots[-1]["stratum"]="infra"
    gov=[f"g{i}" for i in range(2+rng.below(3))]
    settle=["s0","s1"]
    components=[]
    for name in gov+settle:
        incident={names[rng.below(n-1)]}
        for root in names[:-1]:
            if rng.below(5)==0:
                incident.add(root)
        components.append({"id":name,"roots":sorted(incident)})
    graph={"roots":roots,"components":components}
    math=[r["id"] for r in roots if r["stratum"]=="math"]
    edges=[]
    for i,a in enumerate(math):
        for b in math[i+1:]:
            if rng.below(4)==0:
                edges.append({"source":a,"target":b,"assumption_id":ASSUMPTION})
    if edges:
        graph["reductions"]=edges
    inv={"schema_version":"1.0.0","contract":"dependency_inventory",
         "scope_id":f"seed-{seed}-trial-{trial}","assumption_ids":[ASSUMPTION],
         "graph":graph,"dependency_coverage":"declared_complete",
         "governance":{"coverage":"declared_complete","paths":[{"id":"govern","targets":[gov]}]},
         "settlement":{"coverage":"declared_complete","paths":[{"id":"settle","targets":[["s0"],["s1"]]}]}}
    shared_inv=deepcopy(inv)
    for c in shared_inv["graph"]["components"]:
        if c["id"] in gov:
            c["roots"].append(shared)
    values=[1+rng.below(1000),1+rng.below(1000)]
    hours=[0,1+rng.below(4),1+rng.below(4),1+rng.below(4)]
    threshold=1+rng.below(3)
    return inv,shared_inv,values,hours,threshold


def schedule(inv,values,hours,threshold,confirmation):
    gov=deepcopy(inv["governance"]["paths"][0]["targets"])
    assets=[]
    for i,value in enumerate(values):
        assets += [
            {"id":f"asset-{i}","value_sats":value,"governance_targets":deepcopy(gov),
             "settlement_targets":[[f"s{i}"]]},
            {"id":f"next-{i}","predecessor_id":f"asset-{i}","value_sats":value,
             "authorized_stage":0,"confirmed_stage":confirmation,"governance_targets":deepcopy(gov),
             "settlement_targets":[["s0","s1"]]}]
    return {"schema_version":"1.0.0","contract":"asset_migration","scope_id":inv["scope_id"],
            "assumption_ids":deepcopy(inv["assumption_ids"]),"graph":deepcopy(inv["graph"]),
            "dependency_coverage":"declared_complete","route_coverage":"declared_complete",
            "asset_coverage":"declared_complete","target_cut":threshold,"assets":assets,
            "stages":[{"dwell_hours":h,"governance_targets":deepcopy(gov),"unresolved_sats":0} for h in hours]}


def trajectory(mode,budget):
    return {"schema_version":"1.0.0","contract":"adversarial_trajectory",
            "mode":mode,"failure_budget":budget,"math_irreversible":True}


def values(report):
    m=report["assessment"]["migration"]
    assert all(m[k]["kind"]=="exact" for k in ("J1","J2","J3"))
    return tuple(m[k]["value"] for k in ("J1","J2","J3"))


def no_better(better,worse):
    """Worse adversarial objectives cannot have higher J1 or lower J2/J3."""
    if not (worse[0]<=better[0] and worse[1]>=better[1] and worse[2]>=better[2]):
        raise AssertionError(f"Monotonicity counterexample: {better!r} -> {worse!r}")
    return [int(a!=b) for a,b in zip(better,worse)]


def cut(inv,boundary):
    return STRUCT.assess_structure(inv).to_dict()["structure"][boundary]["cut"]["lower"]["value"]


def run_trial(seed,trial):
    inv,ablated,sats,hours,threshold=fixture(seed,trial)
    # The only architectural intervention is the extra incidence on all governance components.
    gov=[cut(x,"governance") for x in (inv,ablated)]
    settlement=[cut(x,"settlement") for x in (inv,ablated)]
    assert gov[1]==1 and gov[1]<=gov[0] and settlement[0]==settlement[1]
    table={}
    changes={"shared_incidence":[0,0,0],"earlier_confirmation":[0,0,0],"nested_adversaries":[0,0,0]}
    comparisons={k:0 for k in changes}
    def check(key,better,worse):
        diffs=no_better(better,worse)
        changes[key]=[a+b for a,b in zip(changes[key],diffs)]
        comparisons[key]+=1
    for label,mode,budget in PROFILES:
        t=trajectory(mode,budget)
        for architecture,graph in (("base",inv),("shared",ablated)):
            for timing,when in (("early",1),("late",3)):
                report=MIGRATION.assess(schedule(graph,sats,hours,threshold,when),t).to_dict()
                assert all(r["tracked_sats"]==sum(sats) for r in report["timeline"])
                assert sum(r["confirmed_transition_sats"] for r in report["timeline"])==sum(sats)
                assert report["timeline"][-1]["pending_sats"]==0
                assert report["timeline"][1]["pending_sats"]==(0 if timing=="early" else sum(sats))
                assert len(report["witness_replays"])==3
                table[(architecture,timing,label)]=values(report)
        for timing in ("early","late"):
            check("shared_incidence",table["base",timing,label],table["shared",timing,label])
        for architecture in ("base","shared"):
            check("earlier_confirmation",table[architecture,"early",label],table[architecture,"late",label])
    for architecture in ("base","shared"):
        for timing in ("early","late"):
            # Same graph and schedule, nested trace sets under irreversible math.
            for left,right in zip(PROFILES,PROFILES[1:]):
                check("nested_adversaries",table[architecture,timing,left[0]],table[architecture,timing,right[0]])
    return {"seed":seed,"trial":trial,"root_count":len(inv["graph"]["roots"]),
            "governance_cut":gov,"settlement_cut":settlement,"value_sats":sum(sats),
            "dwell_hours":hours,"target_cut":threshold,"comparisons":comparisons,
            "strict_coordinate_changes":changes,
            "cells":[{"architecture":a,"confirmation":t,"profile":p,"objectives":list(v)}
                     for (a,t,p),v in sorted(table.items())]}


def run(seeds=SEEDS,trials=TRIALS):
    rows=[]
    for seed in seeds:
        for i in range(trials):
            try:
                rows.append(run_trial(seed,i))
            except Exception as exc:
                raise RuntimeError(f"Registered trial failed: seed={seed}, trial={i}") from exc
    keys=("shared_incidence","earlier_confirmation","nested_adversaries")
    result={"profile":"phase8f2-registered-synthetic-v1","sdk_version":SDK_VERSION,
            "seeds":list(seeds),"trials_per_seed":trials,"base_architectures":len(rows),
            "assessment_cells":sum(len(r["cells"]) for r in rows),
            "comparison_counts":{k:sum(r["comparisons"][k] for r in rows) for k in keys},
            "strict_coordinate_changes":{k:[sum(r["strict_coordinate_changes"][k][i] for r in rows)
                                            for i in range(3)] for k in keys},
            "strict_governance_cut_decreases":sum(r["governance_cut"][0]>r["governance_cut"][1] for r in rows),
            "rows":rows,"limitations":["synthetic_generator_population_only","paired_not_independent_cells",
                                        "conditional_declared_models","no_operational_assurance",
                                        "no_independent_global_optimality_proof"]}
    return result


if __name__=="__main__":
    print(json.dumps(run(),sort_keys=True,separators=(",",":"),ensure_ascii=True))
