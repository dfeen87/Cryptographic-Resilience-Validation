"""Phase 8F.3 independent bounded exhaustive mathematical reference.

Reference code uses only the standard library and raw declared contracts.
Production SDK imports are confined to the comparison harness, not the oracle.
"""
from copy import deepcopy
from functools import lru_cache
from itertools import product
import json
from math import inf
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
KEYS = ("J1","J2","J3")
MAX_TRACE_CANDIDATES = 100_000


class Counterexample(AssertionError):
    def __init__(self, detail):
        self.detail = detail
        super().__init__(json.dumps(detail,sort_keys=True,separators=(",",":")))


def reference(model, trajectory):
    """Enumerate all residual root subsets and all admissible full traces.

    Inputs are valid bounded synthetic contracts; not a general input validator.
    No Graph, lineage, solver, transition, or Pareto helpers from CRV are used.
    """
    graph=model["graph"]
    roots=sorted(r["id"] for r in graph["roots"])
    if not 1<=len(roots)<=8:
        raise ValueError("Reference root limit")
    bit={r:1<<i for i,r in enumerate(roots)}
    full=(1<<len(roots))-1
    def mask(names):
        return sum(bit[r] for r in set(names))
    math_mask=mask(r["id"] for r in graph["roots"] if r["stratum"]=="math")
    deps={c["id"]:mask(c["roots"]) for c in graph["components"]}
    # Independent transitive reduction closure via Warshall reachability.
    reach={r:bit[r] for r in roots}
    for edge in graph.get("reductions",[]):
        reach[edge["source"]]|=bit[edge["target"]]
    for pivot in roots:
        for r in roots:
            if reach[r]&bit[pivot]:
                reach[r]|=reach[pivot]
    footprints=[]
    for subset in range(full+1):
        closed=0
        for r in roots:
            if subset&bit[r]:
                closed|=reach[r]
        footprints.append(frozenset(c for c,incidence in deps.items() if closed&incidence))
    def family(targets):
        return frozenset(frozenset(t) for t in targets)
    @lru_cache(maxsize=None)
    def residual(targets,failed):
        # Enumerate every subset of roots, including roots not allowed to
        # initiate a trajectory: residual cut is a separate additional-root measure.
        return min(((candidate&~failed).bit_count() for candidate in range(full+1)
                    if any(target<=footprints[candidate|failed] for target in targets)),default=inf)
    stages=model["stages"]
    current={a["id"]:a for a in model["assets"] if "predecessor_id" not in a}
    transitions=[a for a in model["assets"] if "predecessor_id" in a]
    ledgers=[]
    stage_data=[]
    for i,stage in enumerate(stages):
        for a in transitions:
            if a.get("confirmed_stage")==i:
                del current[a["predecessor_id"]]
                current[a["id"]]=a
        live=[(a["value_sats"],family(a["governance_targets"]+a["settlement_targets"])) for a in current.values()]
        composite=family(stage["governance_targets"])
        for _,targets in live:
            composite=composite|targets
        stage_data.append((stage["dwell_hours"],composite,live))
        ledgers.append({"tracked_sats":sum(a["value_sats"] for a in current.values()),
                        "pending_sats":sum(a["value_sats"] for a in transitions
                                           if a["authorized_stage"]<=i and a.get("confirmed_stage",len(stages))>i),
                        "confirmed_transition_sats":sum(a["value_sats"] for a in transitions if a.get("confirmed_stage")==i),
                        "unresolved_sats":stage["unresolved_sats"],"live_output_count":len(current)})
    allowed=mask(trajectory.get("allowed_roots",roots))
    if "static_failure_sets" in trajectory:
        states=tuple(mask(s) for s in trajectory["static_failure_sets"])
    else:
        states=tuple(s for s in range(full+1) if not s&~allowed and s.bit_count()<=trajectory["failure_budget"])
    if not states or any(model[k]=="incomplete" for k in ("dependency_coverage","route_coverage","asset_coverage")) or any(s["unresolved_sats"] for s in stages):
        return {"objectives":None,"trace_count":0,"ledger":ledgers,"score":None,"admissible":None}
    if len(states)**len(stages)>MAX_TRACE_CANDIDATES:
        raise ValueError("Reference full-trace candidate limit")
    mode=trajectory["mode"]
    remediation={r["stage"]:mask(r["roots"]) for r in trajectory.get("assumed_remediations",[])}
    def admissible(trace):
        if len(trace)!=len(stages) or any(x not in states for x in trace):
            return False
        if mode=="static":
            return len(set(trace))==1
        for i,(a,b) in enumerate(zip(trace,trace[1:]),1):
            lost=a&~b
            gained=b&~a
            if trajectory["math_irreversible"] and lost&math_mask:
                return False
            if "acquisition_rate" in trajectory and gained.bit_count()>trajectory["acquisition_rate"]:
                return False
            if mode=="persistent" and lost:
                return False
            if mode=="remediated" and lost&~remediation.get(i,0):
                return False
        return True
    threshold=model["target_cut"]
    rewards=[]
    for hours,composite,live in stage_data:
        row={}
        for state in states:
            k=residual(composite,state)
            exposed=sum(v for v,f in live if residual(f,state)<threshold)
            row[state]=(k,hours*int(k<threshold),hours*exposed)
        rewards.append(row)
    def score(trace):
        rows=[r[x] for r,x in zip(rewards,trace)]
        return min(r[0] for r in rows[1:]),sum(r[1] for r in rows),sum(r[2] for r in rows)
    count=0
    optimum=(inf,0,0)
    for trace in product(states,repeat=len(stages)):
        if admissible(trace):
            count+=1
            j=score(trace)
            optimum=(min(optimum[0],j[0]),max(optimum[1],j[1]),max(optimum[2],j[2]))
    def witness_score(trace):
        numeric=tuple(mask(s) for s in trace)
        if not admissible(numeric):
            raise ValueError("Inadmissible reference witness")
        return score(numeric)
    return {"objectives":optimum,"trace_count":count,"ledger":ledgers,"score":witness_score,"admissible":admissible}


def encoded(values):
    return None if values is None else ["infinite" if v==inf else v for v in values]


def actual_metrics(report):
    metrics=report["assessment"]["migration"]
    if any(metrics[k]["kind"]=="unknown" for k in KEYS):
        return None
    return tuple(inf if metrics[k]["kind"]=="infinite" else metrics[k]["value"] for k in KEYS)


def compare_cell(model,t,identity,report=None):
    from crv.migration import MigrationReportingEngine
    expected=reference(model,t)
    if report is None:
        report=MigrationReportingEngine().assess(model,t).to_dict()
    actual=actual_metrics(report)
    detail={"identity":identity,"specification":model,"trajectory":t,
            "reference":encoded(expected["objectives"]),"actual":encoded(actual)}
    if actual!=expected["objectives"]:
        raise Counterexample(dict(detail,reason="objective_mismatch"))
    if [{k:r[k] for k in expected["ledger"][i]} for i,r in enumerate(report["timeline"])]!=expected["ledger"]:
        raise Counterexample(dict(detail,reason="ledger_mismatch"))
    if actual is None:
        if any(report["assessment"]["migration"][k]["kind"]!="unknown" for k in KEYS) or report["witness_replays"]:
            raise Counterexample(dict(detail,reason="unknown_promoted"))
    else:
        for i,k in enumerate(KEYS):
            witness=report["assessment"]["migration"][k]["witness"]
            try:
                attained=expected["score"](witness)[i]
            except ValueError as exc:
                raise Counterexample(dict(detail,reason="invalid_witness",objective=k,witness=witness)) from exc
            if attained!=actual[i]:
                raise Counterexample(dict(detail,reason="witness_objective_mismatch",objective=k,witness=witness))
    return actual,expected["trace_count"]


def renamed(model,t):
    """Bijective renaming of all root/component IDs; reorder set-like fields."""
    m=deepcopy(model)
    u=deepcopy(t)
    roots={r["id"]:"ren-"+r["id"] for r in m["graph"]["roots"]}
    comps={c["id"]:"ren-"+c["id"] for c in m["graph"]["components"]}
    for r in m["graph"]["roots"]:
        r["id"]=roots[r["id"]]
    for c in m["graph"]["components"]:
        c["id"]=comps[c["id"]]
        c["roots"]=[roots[r] for r in reversed(c["roots"])]
    for e in m["graph"].get("reductions",[]):
        e["source"],e["target"]=roots[e["source"]],roots[e["target"]]
    for row in m["stages"]+m["assets"]:
        for key in ("governance_targets","settlement_targets"):
            if key in row:
                row[key]=[[comps[c] for c in reversed(target)] for target in reversed(row[key])]
    for key in ("roots","components","reductions"):
        if key in m["graph"]:
            m["graph"][key].reverse()
    m["assets"].reverse()
    if "allowed_roots" in u:
        u["allowed_roots"]=[roots[r] for r in u["allowed_roots"]]
    if "static_failure_sets" in u:
        u["static_failure_sets"]=[[roots[r] for r in s] for s in u["static_failure_sets"]]
    for row in u.get("assumed_remediations",[]):
        row["roots"]=[roots[r] for r in row["roots"]]
    return m,u


def metamorphic(model,t,original,identity):
    variants=[]
    m=deepcopy(model)
    for a in m["assets"]:
        a["value_sats"]*=2
    variants.append(("value-times-two",m,t,(original[0],original[1],original[2]*2)))
    m=deepcopy(model)
    for stage in m["stages"]:
        stage["dwell_hours"]*=3
    variants.append(("clock-times-three",m,t,(original[0],original[1]*3,original[2]*3)))
    m,u=renamed(model,t)
    variants.append(("bijective-renaming",m,u,original))
    for name,m,u,expected in variants:
        actual,_=compare_cell(m,u,identity+"/"+name)
        if actual!=expected:
            raise Counterexample({"identity":identity+"/"+name,"specification":m,"trajectory":u,
                                  "reason":"metamorphic_relation","expected":encoded(expected),"actual":encoded(actual)})
    return len(variants)


def frontier(vectors):
    # Independent coordinatewise comparison, no production frontier helper.
    names=[]
    for name,v in vectors.items():
        dominated=False
        for other,w in vectors.items():
            if other!=name and all(w[i]<=v[i] for i in range(len(v))) and w!=v:
                dominated=True
                break
        if not dominated:
            names.append(name)
    return sorted(names)


def study_reference(study):
    from crv.migration_sensitivity import MigrationSensitivityEngine
    result=MigrationSensitivityEngine().assess(study).to_dict()
    models={r["id"]:r["specification"] for r in study["strategies"]}
    known={name:[] for name in models}
    goals={}
    cells=trace_count=0
    for scenario in result["scenarios"]:
        vectors={}
        for cell in scenario["cells"]:
            name=cell["id"]
            expected=reference(models[name],scenario["trajectory"])
            metrics=cell["metrics"]
            actual=None if any(metrics[k]["kind"]=="unknown" for k in KEYS) else tuple(
                inf if metrics[k]["kind"]=="infinite" else metrics[k]["value"] for k in KEYS)
            if actual!=expected["objectives"]:
                raise Counterexample({"reason":"sensitivity_reference_mismatch","scenario":scenario["id"],
                                      "strategy":name,"specification":models[name],"trajectory":scenario["trajectory"],
                                      "expected":encoded(expected["objectives"]),"actual":encoded(actual)})
            cells+=1
            trace_count+=expected["trace_count"]
            if actual is not None:
                v=(-actual[0],actual[1],actual[2])
                vectors[name]=v
                known[name].append(v)
            # Reconstruct terminal goals independently from modeled confirmation events.
            m=models[name]
            initial={a["id"]:a for a in m["assets"] if "predecessor_id" not in a}
            live=dict(initial)
            for i in range(1,len(m["stages"])):
                for a in m["assets"]:
                    if a.get("confirmed_stage")==i:
                        origin=next(k for k,v in live.items() if v["id"]==a["predecessor_id"])
                        live[origin]=a
            def targets(a,k):
                return frozenset(frozenset(t) for t in a[k])
            shortfall=sum(initial[g["initial_asset_id"]]["value_sats"] for g in study["terminal_goals"]
                          if any(targets(live[g["initial_asset_id"]],k)!=targets(g,k)
                                 for k in ("governance_targets","settlement_targets")))
            if shortfall!=cell["goal_shortfall_sats"]:
                raise Counterexample({"reason":"terminal_goal_mismatch","study":study,"strategy":name})
            goals[name]=shortfall
        for field,vec in (("objective_frontier",vectors),
                          ("goal_aware_frontier",{n:(*v,goals[n]) for n,v in vectors.items()})):
            if frontier(vec)!=scenario[field]["strategy_ids"]:
                raise Counterexample({"reason":"scenario_frontier_mismatch","study":study,"scenario":scenario["id"],"field":field})
    robust={n:tuple(max(v[i] for v in rows) for i in range(3)) for n,rows in known.items()
            if len(rows)==len(study["scenarios"])}
    for field,vec in (("robust_objective_frontier",robust),
                      ("robust_goal_aware_frontier",{n:(*v,goals[n]) for n,v in robust.items()})):
        if frontier(vec)!=result[field]["strategy_ids"]:
            raise Counterexample({"reason":"robust_frontier_mismatch","study":study,"field":field})
    return {"cells":cells,"admissible_traces":trace_count,"scenario_frontiers":2*len(study["scenarios"]),"robust_frontiers":2}


def run(seeds=None,trials=None,include_controls=True):
    from crv import SDK_VERSION
    R=run_path(str(HERE/"randomized_validation.py"))
    S=run_path(str(HERE/"migration_sensitivity.py"))
    seeds=R["SEEDS"] if seeds is None else seeds
    trials=R["TRIALS"] if trials is None else trials
    rows=[]
    for seed in seeds:
        for i in range(trials):
            inv,shared,sats,hours,threshold=R["fixture"](seed,i)
            count=trace_count=transforms=0
            for arch,graph in (("base",inv),("shared",shared)):
                for timing,when in (("early",1),("late",3)):
                    m=R["schedule"](graph,sats,hours,threshold,when)
                    for profile,mode,budget in R["PROFILES"]:
                        t=R["trajectory"](mode,budget)
                        identity=f"{seed}/{i}/{arch}/{timing}/{profile}"
                        actual,n=compare_cell(m,t,identity)
                        trace_count+=n
                        count+=1
                        if (arch,timing,profile)==("base","early","mobile-one"):
                            transforms+=metamorphic(m,t,actual,identity)
            rows.append({"seed":seed,"trial":i,"reference_cells":count,"admissible_traces":trace_count,
                         "metamorphic_checks":transforms})
    studies=[]
    edges=[]
    if include_controls:
        for name,study in (("budget",S["budget_study"]()),("rotation",S["rotation_study"]())):
            studies.append({"id":name,**study_reference(study)})
        study=S["rotation_study"]()
        model=study["strategies"][0]["specification"]
        for scenario in study["scenarios"]:
            actual,n=compare_cell(model,scenario["trajectory"],"control/"+scenario["id"])
            edges.append({"id":scenario["id"],"objectives":encoded(actual),"admissible_traces":n})
        t=S["trajectory"]("static",1,static_failure_sets=[])
        actual,n=compare_cell(model,t,"control/empty")
        edges.append({"id":"empty","objectives":encoded(actual),"admissible_traces":n})
        m=deepcopy(model)
        m["assets"]=[]
        actual,n=compare_cell(m,S["trajectory"]("static",0),"control/infinite")
        edges.append({"id":"infinite","objectives":encoded(actual),"admissible_traces":n})
    return {"profile":"phase8f3-independent-reference-v1","sdk_version":SDK_VERSION,
            "seeds":list(seeds),"trials_per_seed":trials,"randomized_reference_cells":sum(r["reference_cells"] for r in rows),
            "randomized_admissible_traces":sum(r["admissible_traces"] for r in rows),
            "metamorphic_checks":sum(r["metamorphic_checks"] for r in rows),
            "rows":rows,"studies":studies,"edge_controls":edges,"counterexamples":0,
            "limitations":["bounded_valid_synthetic_models","shared_declared_mathematical_semantics",
                           "independent_implementation_not_external_replication","no_operational_assurance"]}


if __name__=="__main__":
    try:
        print(json.dumps(run(),sort_keys=True,separators=(",",":"),ensure_ascii=True))
    except Counterexample as exc:
        raw=json.dumps(exc.detail,sort_keys=True,indent=2)+"\n"
        Path("crv-phase8f3-counterexample.json").write_text(raw,encoding="utf-8")
        print(raw,file=sys.stderr)
        raise
