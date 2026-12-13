"""Generate reproducible Phase 16B result ledgers from the successor sources."""
import argparse
from collections import Counter
from dataclasses import asdict
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path
import subprocess
import sys

import information as info
import maintenance as m
import maintenance_reference as ref
import provenance
import quorums_and_transfer as qt
import reactive as game
import renewal as ren

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
R4 = [
    (1, False, 30, 18, (), (6,)), (1, True, 32, 19, (), (8,)),
    (2, False, 48, 28, (9,7,8,6), (7,5)), (2, True, 52, 31, (10,7,9,6), (8,5)),
    (3, False, 67, 39, (11,6,6,9,6,5), (8,5,4)),
    (3, True, 72, 43, (12,6,6,10,6,5), (9,5,4)),
]


def require(predicate, name):
    if not predicate:
        raise RuntimeError(f"failed comparison: {name}")


def write(path, value, *, pretty=False):
    text = json.dumps(value, sort_keys=True, indent=2 if pretty else None,
                      separators=None if pretty else (",", ":")) + "\n"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def centered_certificate(model, period):
    result=m.centered_period(period)
    P,L,u=result["period"],result["total"],result["boundary"]
    start=lambda t: period[t % P]
    for j in range(1,model.d+model.R+1):
        before=sum(start(t) for t in range(u-j,u))
        after=sum(start(t) for t in range(u,u+j))
        require(P*before<=L*j<=P*after,"centered telescoping")
    l=next((i for i in range(1,model.R+1) if P*(model.n-model.S)<=(L-P)*i
            and model.d*L+P*i<=P*model.S),None)
    require(l is not None and L>P,"centered integer witness")
    bound=model.R if model.overlap else model.d+model.R
    require(model.n*P<=L*bound and model.d*model.n<=(model.d+l)*(model.S-l),
            "centered safety and quadratic bounds")
    result["integer_witness"]=l
    x=Fraction(model.n*P,L)-model.d
    require(x>0 and model.S>=x+Fraction(model.d*model.n,1)/(model.d+x)
            and x+(model.d if model.overlap else 0)<=model.R,"centered x bound")
    result["x"]=str(x)
    return result


def maintenance_cases(out):
    exception = m.Model(66,38,3,4,False)
    empty = m.solve(exception, max_steps=10, keep_layers=True)
    require(empty["status"] == "proved_empty_layer" and len(empty["layer_sizes"]) == 10,"66/38 depth nine")
    layers = empty.pop("layers")

    def compact(s):
        return (sorted(Counter(s.online).items(), reverse=True), s.slots)
    write(out/"EMPTY_LAYER_66_38.json", [[compact(s) for s in layer] for layer in layers])

    minima, all_rows = [], []
    specs = [(m.Model(n,q,d,4,overlap), pre, per) for d,overlap,n,q,pre,per in R4]
    for d, ov in product(range(1,6),(False,True)):
        n,q = ((6*d+8,2*d+2) if ov else (4*d+8,d+2))
        specs.append((m.Model(n,q,d,3,ov),(),(n//2,)+(0,)*(d-1)))
    for model, prefix, period in specs:
        R,S = model.R,model.S
        key = f"r{model.regime}_d{model.d}_{'overlap' if model.overlap else 'revocation'}"
        cycle = ref.certify_cycle(model,prefix,period)
        coverage = ref.circular_coverage(model,prefix,period) if model.regime == 4 and model.d > 1 else None
        # Cross-check distributed Regime 3 overlap separately from alternating halves.
        if model.regime == 3 and model.overlap:
            ref.certify_cycle(model,(),(2*model.d+5,)+(1,)*(model.d-1))
        reason_ids = {}
        smaller = []
        for n in range(1,model.n):
            for q in range(1,n+1):
                pair = m.Model(n,q,model.d,model.regime,model.overlap)
                reason = m.exclusion(pair)
                if reason is not None:
                    status = "theorem_exclusion"
                elif pair == exception:
                    status,reason = empty["status"],"independently checked negative layers"
                else:
                    status,reason = "unknown","missing proof"
                reason_ids.setdefault((status,reason),len(reason_ids))
                smaller.append([n,q,reason_ids[status,reason]])
        require(all(status != "unknown" for status,_ in reason_ids),f"{key} all lower pairs")
        all_rows.append({"case":key,"rows":smaller,"legend":[list(k) for k in reason_ids],
                         "attaining_threshold":model.q,"threshold_uniqueness_claimed":False})
        compact_cycle = {k:v for k,v in cycle.items() if k not in {"steps","initial_lanes"}}
        # The detailed labeled replay, including selected IDs and rank edges, is
        # retained for the new 72-lane construction. Other witnesses replay by widths.
        if (model.n,model.q,model.d)==(72,43,3):
            write(out/"WITNESS_72_43.json", cycle)
        minima.append({"case":key, "parameters":asdict(model),"R":R,"S":S,
                       "lower_pairs":len(smaller),"start_type":"clean","lower_bound":
                       m.radical_lower(model.d,model.overlap) if model.regime==4 else model.n,
                       "prefix":prefix,"period":period,"coverage":coverage,"closure":compact_cycle,
                       "verified_steps":len(cycle["steps"]),"centered":centered_certificate(model,period)})
    write(out/"MINIMUM_EXCLUSIONS.json",all_rows)
    check_small, pruning, graph_states, graph_edges = 0,0,0,0
    for n,d,ov in product(range(1,6),range(1,4),(False,True)):
        for q in range(1,n+1):
            model = m.Model(n,q,d,3,ov,0,0)
            words = {(): m.clean(model)}
            oracle = ref.feasible_words(model,3)
            for level in range(1,4):
                words = {(*prefix,w): nxt for prefix,s in words.items() for w,nxt in m.transitions(model,s)}
                require(set(words) == oracle[level],f"labeled words {model} depth {level}")
                check_small += 1
            a = m.solve(model,prune=False,use_bounds=False)
            b = m.solve(model,prune=True,use_bounds=False)
            graph=ref.labeled_graph(model)
            expected="certified_infinite" if graph["survives"] else "proved_empty_layer"
            require(a["status"] == b["status"] == expected,f"labeled graph and pruning {model}")
            graph_states+=graph["states"]
            graph_edges+=graph["edges"]
            pruning += 1
    warm_model = m.Model(30,5,2,3,False,9,1)
    prior = tuple(ref.Lane(start+2 if start < -1 else -4, 1 if start == -1 else None)
                  for start in range(-5,0) for _ in range(6))
    warm = ref.certify_cycle(warm_model,(),(6,),warm=prior)
    warm_clean = m.solve(warm_model,use_bounds=False,max_steps=5)
    require(warm_clean["status"]=="proved_empty_layer" and len(warm_clean["layer_sizes"])==5,"X06 clean")
    greedy = m.Model(16,4,2,3,False)
    after = dict(m.transitions(greedy,m.clean(greedy),(9,)))[9]
    require(not list(m.transitions(greedy,after)),"X03 starved maximal width")
    require(m.integer_bound(8,2,3,6) and 2*8>(2+3)*(6-3), "X05 endpoint ruled out")
    ghost_case = m.Model(29,18,1,4,True)
    ghost = subprocess.run([sys.executable,"-c",
        "import json; from verify_campaigns_e_h import reproduce_capped_bfs_ghost_edge_defect as r;"
        "print(json.dumps(r(29,18,True,regime=4,max_states=400)))"],
        cwd=ROOT/"experiments/phase15a",capture_output=True,text=True,check=True)
    historical = json.loads(ghost.stdout)
    limits = [m.solve(greedy,max_steps=0),m.solve(greedy,max_frontier=0)]
    require(all(l["status"]=="unknown" for l in limits),"truncation is unknown")
    ghost_fixed = m.solve(ghost_case,max_steps=80,use_bounds=False)
    require(ghost_fixed["status"]=="proved_empty_layer","ghost fixed")
    big=[]
    for d in (10,1000,10**12):
        for ov in (False,True):
            n=(6 if ov else 4)*d+8
            q=(2 if ov else 1)*d+2
            model=m.Model(n,q,d,3,ov)
            require(m.integer_bound(n,d,model.R,model.S),"large integer bound")
            require(m.exclusion(m.Model(n-1,q,d,3,ov)) is not None,"large lower exclusion")
            big.append({"d":d,"n":n,"q":q,"R":model.R,"S":model.S,"overlap":ov})
    return {"minima":minima,"66_38":empty,"labeled_word_comparisons":check_small,
            "large_exact_substitutions":big,"independent_graph_states":graph_states,"independent_graph_edges":graph_edges,
            "pruned_unpruned_cases":pruning,"prewarmed_30":warm,"same_pair_clean":warm_clean,
            "ghost_control":{"historical_reconstruction":historical,"successor":ghost_fixed},
            "limits":limits}


def game_cases():
    counts, controls = 0, []
    long = []
    for N,k in product(range(1,8),range(2,6)):
        for A,mu,phi in product({0,k-1,k,N}, {0,k-2,k-1}, (0,1,5)):
            g = game.Game(N,k,A,mu,phi)
            pi = game.optimal_policy(g)
            independent, upper = game.belief_value(g),game.policy_tree_value(g,pi)
            kind, witness = game.forcing_play(g,pi)
            observed = tuple(row["signal"] for row in witness)
            tally = game.reversed_count(pi,tuple(reversed(observed)))
            require(independent==upper==tally==g.value and kind=="costly"
                    and len(witness)==N and not any(row["breach"] for row in witness),
                    f"reactive exact {g}")
            counts += 1
    for mu in range(4):
        g=game.Game(100,4,6,mu,0)
        kind,w=game.forcing_play(g,game.optimal_policy(g))
        require(kind=="costly" and w[-1]["resets"]==g.value,"100-decision game")
        long.append({"parameters":asdict(g),"value":g.value,"trace":w})
    g=game.Game(7,4,5,1,1)
    events=list(zip(map(int,"011111"),map(int,"111110")))
    bad=game.trace(g,game.reactive(g,ignore_phi=True),events)
    good=game.trace(g,game.reactive(g),events)
    require(bad[-1]["breach"] and not any(row["breach"] for row in good),"X08")
    controls.append({"id":"X08","bad":bad,"corrected":good})
    g=game.Game(5,2,2,0,0)
    bad_kind,bad=game.forcing_play(g,lambda _:False)
    require(bad_kind=="breach" and bad[-1]["breach"],"unsafe policy breach")
    controls.append({"id":"never_reset_mutant","trace":bad})
    return {"cases":counts,"long":long,"controls":controls}


def renewal_cases(out):
    graphs = [
        (4,((0,1),(1,2),(2,3),(3,0)),2),
        (4,tuple(combinations(range(4),2)),2),
        (5,((0,1),(1,2),(2,3),(3,4),(4,0)),2),
        (5,((0,1),(1,2),(2,3),(3,4),(4,0)),3),
        (6,((0,1),(0,2),(1,3),(2,4),(3,5),(4,5)),3),
        (5,((0,1),),2),
    ]
    graph_results=[]
    for m_,edges,b in graphs:
        for ordering in dict.fromkeys((edges,edges[::-1])):
            model,plan=ren.graph_schedule(m_,ordering,b)
            result=ren.check_plan(model,plan)
            expected=[(len(plan)-1,B) for B in model.compromised if all(
                not set(edge)<=set(B) for edge in edges)]
            require(result["violations"]==expected,"independent-set reduction")
            for row in result["witness_matrix"]:
                t,B=row["t"],row["B"]
                if t == len(plan)-1:
                    predicted=(model.q,*(model.q-1+len(set(e)-set(B)) for e in ordering))
                    require(row["cutoffs"]==predicted,"terminal cutoff identity")
                else:
                    require(row["cutoffs"][0]<=model.q-2,"prefix cutoff identity")
            graph_results.append({"vertices":m_,"edge_order":ordering,"b":b,"threshold":model.q,
                                  "plan":plan,"verdict":result})
    write(out/"GRAPH_CUTOFFS.json", graph_results)
    comparisons=0
    for n,p,b,c0,c1 in product((2,3),(0,1,10**18,10**18+1),(0,1,2),(0,1),(0,1)):
        model=ren.Explicit(tuple((p+i,1) for i in range(n)),(c0,c1),min(b,n-1),2*n)
        result, _ = ren.exact_plans(model)
        actual=ren.equal_two(model)
        a=actual["cost"] if actual else None
        r=result["cost"] if result else None
        require(a==r,"explicit equal-domain cap vs direct")
        if actual:
            require(ren.check_plan(model,((),actual["lanes"]))["async"],"attaining cap selection")
        require(ren.zero_two(model)["safe"]==(r==0),"explicit free-action DP")
        comparisons+=1
    for price in (10**18-1,10**18,10**18+1):
        model=ren.Explicit(((price,),(price,),(price,)),(1,1),1,3)
        require(ren.equal_two(model)["cost"]==3*price,"X10 sentinel")
    compact=[]
    for scale, base in product((1,10**42),((1,2,3,4),(2,2,3,5))):
        values=tuple(v*scale for v in base)
        model=ren.compact_partition(values)
        record=ren.zero_two(model)
        if len(compact)<2:
            expanded=ren.Explicit(tuple(tuple(p for count,p in g for _ in range(count))
                                        for g in model.runs),model.loads,model.b,model.q)
            require(ren.zero_two(expanded)["safe"]==record["safe"],"compact expanded control")
        compact.append({"values":values,"sizes":model.sizes,"record":record})
    price=[]
    for cheap,M in [(1,1),(1,2),(1,10),(1,10**4),(0,10),(3,30)]:
        model=ren.Explicit(((cheap,cheap),(cheap,),(M,M,M)),(1,1,1),1,6)
        a,s=ren.exact_plans(model)
        require((a["cost"],s["cost"])==(2*cheap,M+2*cheap),"positive-price separation")
        price.append({"cheap":cheap,"M":M,"async":a,"sync":s,
                      "ratio":str(Fraction(s["cost"],a["cost"])) if a["cost"] else None,
                      "zero_denominator":not a["cost"]})
    ds=((1,1,100),(10,10,10))
    a,s=ren.exact_plans(ren.Explicit(ds,(1,)*5,1,6))
    require((a["cost"],s["cost"])==(56,66),"two-domain case")
    require(ren.exact_plans(ren.Explicit(ds,(1,)*5,1,4))==(None,None),"q4 negative")
    reuse=ren.reuse((2,2,2,0),(1,1,1,1),2,3)
    require(reuse["cost"]==1 and ren.reuse((2,2,2),(1,1,0),2,3)["cost"]==0,"T13j weights")
    return {"graph_verdicts":len(graph_results),"equal_caps":comparisons,"compact":compact,
            "price":price,"two_domain":{"async":a,"common":s},"reuse":reuse}


def other_cases(snapshot):
    linear=[]
    for p,attempts in product((2,3,5),(0,1,5)):
        linear.append(info.linear_case(((1,0),(1,0),(0,1),(0,0)),p,2,((0,),(1,),(),()),
                                       (0,2),attempts=attempts))
    linear.append(info.linear_case(((1,),(0,)),2,1,((),()),(),public=((1,),),attempts=1))
    u1a=[]
    for entry in snapshot["u1a"]:
        rows=entry["rows"]
        result=info.timed_certainty(rows,2,len(rows[0]),entry["windows"],
                [(t,(i,)) for i,t in entry["route_pairs"]],
                [rows[i] for i in entry["TB"]],entry["capacities"])
        require((result is not None)==entry["true_multi_deadline_feasible"],"U1a archived witness")
        u1a.append({"id":entry["idx"],"assignment":result})
    witness=snapshot["partial_match"]
    windows=snapshot["window_sidecar"]["windows"]
    partial = [str(info.feedback_game(witness["worlds"],witness["weights"],windows,[witness["route"]],
                                     witness["K"],mode=mode,interleave=interleave))
               for mode,interleave in (("partial_mask",True),("partial_mask",False),("binary",True))]
    require(partial==["1","4/5","3/5"],"X13 archived feedback probabilities")
    triples=list(product((0,1),repeat=3))
    mix={(0,x):Fraction(1,16)+(Fraction(1,4) if len(set(x))==1 else 0) for x in triples}
    shannon=[info.shannon_case(dist,[(0,1)]*3,1) for dist in (
        mix,{(0,(0,0,0)):Fraction(1)},{(0,x):Fraction(1,8) for x in triples},
        {(x[0],x):Fraction(1,8) for x in triples},
    )]
    sites={
        "four_site":qt.site_fixture((4,1,1,1),2,"represented"),
        "four_site_mobile":qt.site_fixture((4,1,1,1),2,"represented",1),
        "six_site_loose":qt.site_fixture((100,1,1,1,1,1),4,"represented"),
        "six_site_complete":qt.site_fixture((100,1,1,1,1,1),4,"complete"),
        "six_site_representative":qt.site_fixture((100,1,1,1,1,1),4,"representative"),
    }
    require(sites["four_site"]["safety_failure"] is None
            and sites["four_site_mobile"]["safety_failure"] is not None
            and sites["six_site_loose"]["intersection_failure"] is not None
            and sites["six_site_complete"]["intersection_failure"] is None,"lane-level quorum controls")
    windows={"x":(0,), "y":(0,)}
    suppliers={"x":{"A"},"y":{"B"}}
    routes=[qt.route_certificate(windows,suppliers,(1,),req) for req in
            ((("x",0),),(("y",0),),(("x",0),("y",0)))]
    require([len(r["witness"]["additional_roots"]) for r in routes]==[0,0,1],"X16 joint costs")
    return {"information":{"prime_field":linear,"timed_U1a":u1a,"partial_feedback":partial,
                           "shannon_and_map":shannon},
            "quorums":sites,"transfer":{"routes":routes,
                "noninjective":qt.check_root_map(("a","b"),("x","extra"),(("a","b"),),(("x",),),{"a":"x","b":"x"},("extra",)),
                "uncovered":qt.check_root_map(("a","b"),("x","extra"),(("a","b"),),(("extra",),),{"a":"x","b":"x"},("extra",)),
                "empty":qt.assured([],2),
                "aligned_paths":qt.history_map({"L":((0,3,1,(("x",5),)),(1,1,2,(("x",5),)))},
                  {"L2":((0,2,1,(("x",5),)),(1,1,2,(("x",5),)))},{"L":"L2"},2),
                "branch":qt.branch_stock({"A":(10,5)},[(("A",),{"B":(6,3),"C":(3,2)},(1,0))]),
                "zero_dwell":qt.assured([[(1,0,[("x",5)]),(2,3,[("x",5)])]],2)}}


def main(out, historical_dir=None):
    out.mkdir(parents=True,exist_ok=True)
    snapshot=json.loads((HERE/"HISTORICAL_EXTRACT.json").read_text())
    if historical_dir is not None:
        require(provenance.extract(historical_dir)==snapshot,"documentary digest and field replay")
    historical=provenance.reconcile(snapshot,historical_dir)
    print("Running maintenance traces, analytic exclusions and labeled word comparisons",flush=True)
    maintenance=maintenance_cases(out)
    print("Running bounded-detector belief games and full-length trace replay",flush=True)
    reactive=game_cases()
    print("Running explicit and compact renewal, price and schedule checks",flush=True)
    renewal=renewal_cases(out)
    print("Running finite-field, feedback, Shannon, quorum and transfer checks",flush=True)
    other=other_cases(snapshot)
    # A successful ledger is emitted only after every named comparison succeeds.
    detected = {row["id"]:row for row in reactive["controls"]}
    write(out/"COUNTEREXAMPLES.json",[
        {"id":"X01","online_ages":[2,1],"oldest_next":[[2],[3]],"youngest_next":[[3],[2]],"test":"test_selection_and_cap"},
        {"id":"X02","rank":m.rank((2,2)),"misclipped_rank":m.rank((1,1)),"test":"test_selection_and_cap"},
        {"id":"X03","parameters":[16,4,2],"failing_width":9,"working_word":[8,0]},
        {"id":"X04","costly":[5,4,4],"cheaper":[4,4,4],"test":"test_greedy_cost"},
        {"id":"X05","parameters":[8,2,3,6],"integer_witness":2},
        {"id":"X06","clean_depth":4,"warm_record":"RESULTS.json maintenance.prewarmed_30"},
        {"id":"X07","parameters":{"A":0,"phi":0},"test":"test_unreachable_history"},
        detected["X08"],
        {"id":"X09","result":"RESULTS.json renewal.price","zero_denominator":True},
        {"id":"X10","exact_cost":3*10**18},
        {"id":"X11","test":"test_deadline_and_caps"},
        {"id":"X12","test":"test_deadline_and_caps"},
        {"id":"X13","probabilities":other["information"]["partial_feedback"]},
        {"id":"X14","test":"test_map_entropy"},
        {"id":"X15","witness":other["quorums"]["six_site_loose"]["intersection_failure"]},
        {"id":"X16","individual_and_joint_costs":[0,0,1]},
        {"id":"X17","qualification":"deductive model boundary","reference":"Phase 16A IV.1"},
        {"id":"X18","loads":[2,2,2],"version_capacity":3,"record":"RESULTS.json renewal.reuse"},
    ],pretty=True)
    write(out/"RESULTS.json",{"baseline_commit":provenance.PARENT,"maintenance":maintenance,
          "reactive":reactive,"renewal":renewal,"historical":historical,**other})
    print("Completed all enabled successor comparisons",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--historical-dir",type=Path)
    args=parser.parse_args()
    main(args.out,args.historical_dir)
