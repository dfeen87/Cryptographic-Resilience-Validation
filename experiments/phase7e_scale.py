"""Fixed resource budgets, independently checkable cuts and finite comparisons."""
from collections import Counter
import gzip
from itertools import combinations, product
import json
from math import prod
from pathlib import Path
import random
import resource
import re
import subprocess
import sys
import time

from experiments.phase7c_structure import cut
from experiments.phase7c_temporal import optimize_trace, optimize_schedule
from experiments.phase7d_reference import trajectory_objectives


def graph(n,family,seed):
    rng=random.Random(seed+n*317+sum(map(ord,family)))
    roots={f"r{i}":("math","infra","auth","impl")[i%4] for i in range(n)}
    names=list(roots)
    k=min(n, 8+n//16)
    comps=[f"c{i}" for i in range(k)]
    paths={}
    edges={}
    for i in range(2+n//128):
        paths[f"path{i}"]=rng.sample(comps,min(k,3+i+n//64))
    deps={}
    for i,c in enumerate(comps):
        if family=="cover_blocks":
            deps[c]=[r for j,r in enumerate(names) if j%k==i]
        elif family=="dense":
            deps[c]=rng.sample(names,max(3,n//7))
        elif family=="clustered":
            pool=[r for j,r in enumerate(names) if j%4==i%4]
            deps[c]=rng.sample(pool,min(4,len(pool)))
        elif family=="hierarchical":
            deps[c]=[names[i%n],names[(i//4+1)%n],names[(i//12+1)%n]]
        elif family=="overlap":
            deps[c]=[names[i%n],names[(i+1)%n],names[(k+i//3)%n]]
        else:
            deps[c]=rng.sample(names,2)
    if family=="cover_blocks":
        paths={"spend":comps[:min(k,5+n//32)],"escape":comps[-min(k,6+n//32):]}
    if family in ("hierarchical","overlap","clustered"):
        maths=[r for r in names if roots[r]=="math"]
        edges={a:[b] for a,b in zip(maths,maths[1:]) if rng.random()<.56}
        if len(maths)>2:
            edges.setdefault(maths[1],[]).append(maths[0])
    return {"roots":roots,"deps":deps,"paths":paths,"edges":edges}


def closure(spec,roots):
    growing=set(roots)
    while True:
        extended=growing|{b for a in growing for b in spec["edges"].get(a,())}
        if extended==growing:
            return growing
        growing=extended


def covered(spec, roots):
    hit=closure(spec,roots)
    return any(all(hit.intersection(spec["deps"][c]) for c in p) for p in spec["paths"].values())


def restricted(spec,failed):
    # Forward-closure enumeration consumes a quotient: remove already hit components
    # and include all roots reachable from each additional initiator.
    removed=closure(spec,failed)
    deps={c:[a for a in spec["roots"] if a not in failed and closure(spec,[a]).intersection(values)]
          for c,values in spec["deps"].items()}
    return {"roots":{a:k for a,k in spec["roots"].items() if a not in failed},"deps":deps,"edges":{},
            "paths":{name:[c for c in path if not removed.intersection(spec["deps"][c])]
                     for name,path in spec["paths"].items()}}


def enumerate_query(spec,failed,cap):
    start=time.perf_counter()
    reduced=restricted(spec,failed)
    build=time.perf_counter()-start
    result=cut(reduced,cap)
    return {**result,"build_s":build,"search_s":result["wall_ms"]/1000}


def smt_query(spec,failed,p):
    build_start=time.perf_counter()
    names=list(spec["roots"])
    available=[r for r in names if r not in failed]
    id_of={r:f"x{i}" for i,r in enumerate(available)}
    predecessors={r:[] for r in names}
    for a,children in spec["edges"].items():
        for b in children:
            predecessors[b].append(a)
    def causes(c):
        reachable=set(spec["deps"][c])
        todo=list(reachable)
        while todo:
            r=todo.pop()
            for a in predecessors[r]:
                if a not in reachable:
                    reachable.add(a)
                    todo.append(a)
        return reachable
    def op(token,parts,identity):
        return f"({token} {' '.join(parts)})" if parts else identity
    comp={}
    for c in spec["deps"]:
        rs=causes(c)
        comp[c]="true" if rs.intersection(failed) else op("or",[id_of[r] for r in available if r in rs],"false")
    targets=[op("and",[comp[c] for c in path],"true") for path in spec["paths"].values()]
    pre=["(set-logic QF_LIA)",f"(set-option :timeout {p['smt_query_ms']})","(set-option :random-seed 0)",
         *[f"(declare-const {x} Bool)" for x in id_of.values()],f"(assert {op('or',targets,'false')})",
         "(define-fun count () Int (+ 0 "+" ".join(f"(ite {x} 1 0)" for x in id_of.values())+"))"]
    build=time.perf_counter()-build_start
    # All remaining roots are an independently checked upper witness if reachable.
    if not covered(spec,available+list(failed)):
        return {"status":"infinite","lo":None,"hi":None,"witness":None,"queries":[],"build_s":build,"search_s":0}
    lo,hi,witness=0,len(available),available
    records=[]
    start=time.perf_counter()
    while lo<hi and len(records)<12 and time.perf_counter()-start<p["solver_process_seconds"]:
        k=(lo+hi)//2
        query=pre+[f"(assert (<= count {k}))","(check-sat)"]
        # Ask for values in the same deterministic query. UNSAT/UNKNOWN also yields
        # a predictable model-unavailable diagnostic, which is kept as provenance.
        query.append("(get-value ("+" ".join(id_of.values())+"))")
        try:
            r=subprocess.run(["z3","-in"],input="\n".join(query)+"\n",text=True,capture_output=True,
                             timeout=p["solver_process_seconds"])
        except subprocess.TimeoutExpired:
            records.append({"bound":k,"outcome":"resource_limit"})
            break
        lines=r.stdout.splitlines()
        errors=[line for line in lines if line.startswith("(error") and "model is not available" not in line]
        state=lines[0] if lines and not r.stderr and not errors else "error"
        records.append({"bound":k,"outcome":state,"stderr":r.stderr,"diagnostics":errors})
        if state=="unsat":
            lo=k+1
        elif state=="sat":
            true_ids=set(re.findall(r"\((x\d+) true\)",r.stdout))
            select=[x for x in available if id_of[x] in true_ids]
            assert lo<=len(select)<=k and covered(spec,list(failed)+select)
            hi,witness=len(select),select
        else:
            break
    status="exact" if lo==hi else "bounded"
    return {"status":status,"lo":lo,"hi":hi,"witness":witness,
            "queries":records,"build_s":build,"search_s":time.perf_counter()-start}


def whole_set(spec, failed):
    """Small-case oracle orders subsets by cardinality and expands whole initiating sets."""
    names=[r for r in spec["roots"] if r not in failed]
    for k in range(len(names)+1):
        found=[sorted(rs) for rs in combinations(names,k) if covered(spec,tuple(failed)+rs)]
        if found:
            return {"status":"exact","lo":k,"hi":k,"witnesses":sorted(found)}
    return {"status":"infinite","lo":None,"hi":None,"witnesses":[]}


def trajectory_input(roots,b,h,seed):
    rng=random.Random(seed*307)
    names=[f"r{i}" for i in range(roots)]
    stages=[]
    for t in range(h):
        size=min(roots,b+1+t%2)
        stages.append({"hours":rng.randrange(1,5),"governance":[rng.sample(names,size)],"assets":[
                        {"id":f"{t}-{i}","sats":rng.randint(1,1000),"cuts":[rng.sample(names,size)]}
                        for i in range(1+t%3)]})
    return names,stages


def trace_score(stages,trace,target):
    floor=None
    hours,value=0,0
    for t,(stage,failure) in enumerate(zip(stages,trace)):
        remain=lambda terms:min(len(set(one)-failure) for one in terms)
        cut=min([remain(stage["governance"])]+[remain(a["cuts"]) for a in stage["assets"]])
        if t and (floor is None or cut<floor):
            floor=cut
        if cut<target:
            hours+=stage["hours"]
        value+=stage["hours"]*sum(a["sats"] for a in stage["assets"] if remain(a["cuts"])<target)
    return floor,hours,value


def temporal(row,p):
    n,b,h,seed=(row[k] for k in ("roots","budget","horizon","seed"))
    roots,stages=trajectory_input(n,b,h,seed)
    states=[frozenset(g) for k in range(b+1) for g in combinations(roots,k)]
    # Operational roots can move. r0 is an irreversible mathematical failure.
    def eligible(t,before,after):
        return (not ("r0" in before and "r0" not in after)) and len(after-before)<=1
    begin=time.perf_counter()
    dp=optimize_trace(stages,states,eligible,2)
    dp_time=time.perf_counter()-begin
    for i,name in enumerate(("J1","J2","J3")):
        witness=[frozenset(s) for s in dp["witnesses"][i]]
        assert all(eligible(t,a,z) for t,(a,z) in enumerate(zip(witness,witness[1:]),1))
        assert trace_score(stages,witness,2)[i]==dp[name]
    start=time.perf_counter()
    best=[None,None,None]
    good=0
    tries=0
    total=len(states)**h
    for trace in product(states,repeat=h):
        if tries>=p["trajectory_cap"]:
            break
        tries+=1
        if any(not eligible(t,a,z) for t,(a,z) in enumerate(zip(trace,trace[1:]),1)):
            continue
        good+=1
        j1,j2,j3=trace_score(stages,trace,2)
        best=[j1 if best[0] is None else min(best[0],j1),j2 if best[1] is None else max(best[1],j2),
              j3 if best[2] is None else max(best[2],j3)]
    maxima=[sum(s["hours"] for s in stages),sum(s["hours"]*sum(a["sats"] for a in s["assets"]) for s in stages)]
    complete=tries==total
    bounds=[[best[0],best[0]],[best[1],best[1]],[best[2],best[2]]] if complete else [[0,best[0]],[best[1],maxima[0]],[best[2],maxima[1]]]
    for v,(lo,hi) in zip([dp["J1"],dp["J2"],dp["J3"]],bounds):
        assert lo<=v<=hi
    return {"stages":stages,"dynamic":dp,"dynamic_s":dp_time,"status":"exact" if complete else "resource_limit",
            "enumeration_bounds":bounds,"candidate_count":tries,"admissible_count":good,"cartesian_count":total,
            "enumeration_s":time.perf_counter()-start}


def migration_vector(assets,plan,h):
    times=[t+a["delay"] if t else h for a,t in zip(assets,plan)]
    outstanding=[a for a,t in zip(assets,times) if t>=h]
    J1,J2,J3=3,0,0
    for compromised in (set(),{"m0"},{"m1"},{"m2"}):
        cuts=[]
        j3=0
        for t in range(h):
            gov=({"m0","m1"} if t==0 else {"m0","m1","m2"})-compromised
            output=[]
            for a,k in zip(assets,times):
                risk=len(set(a["legacy"] if t<k else ("m0","m1","m2"))-compromised)
                output.append(risk)
                if risk<2:j3+=a["sats"]
            cuts.append(min([len(gov)]+output))
        J1=min(J1,min(cuts[1:]))
        J2=max(J2,sum(x<2 for x in cuts))
        J3=max(J3,j3)
    return (sum(a["sats"] for a in outstanding),-J1,J2,J3,max(times) if not outstanding else h,
            sum(a["fee"] for a,t in zip(assets,plan) if t),sum(a["weight"] for a,t in zip(assets,plan) if t))


def migration(row,p):
    rng=random.Random(row["seed"]*617)
    n,h=row["assets"],row["horizon"]
    assets=[{"id":f"u{i}","successor":f"u{i}:next","sats":rng.randint(20,800)*(2 if i==0 else 1),
             "legacy":rng.sample(["m0","m1","m2"],rng.randint(1,2)),
             "eligible":rng.randint(1,2),"delay":rng.randint(1,2),"fee":rng.randint(1,3),"weight":rng.randint(1,3)}
            for i in range(n)]
    capacity=2+row["seed"]%3
    fees=sum(a["fee"] for a in assets)-row["seed"]%2
    begin=time.perf_counter()
    report=optimize_schedule(assets,h,capacity,fees,2,p["migration_cap"])["make_before_break"]
    recursive_s=time.perf_counter()-begin
    begin=time.perf_counter()
    choices=[[0]+list(range(a["eligible"],h-a["delay"])) for a in assets]
    space=prod(map(len,choices))
    plans={}
    examined=0
    for plan in product(*choices):
        if examined>=p["migration_cap"]:break
        examined+=1
        if sum(x["fee"] for x,k in zip(assets,plan) if k)>fees:continue
        if any(sum(x["weight"] for x,k in zip(assets,plan) if k==t)>capacity for t in range(1,h)):continue
        v=migration_vector(assets,plan,h)
        plans.setdefault(v,plan)
    front={v:plan for v,plan in plans.items()
           if not any(z!=v and all(a<=b for a,b in zip(z,v)) for z in plans)}
    primary=report["front"]
    rec_vectors={migration_vector(assets,x["plan"],h) for x in primary}
    from experiments.phase7c_temporal import objective
    assert rec_vectors=={objective(x,h) for x in primary}
    status="exact" if examined==space and report["status"]=="exact" else "incomplete"
    if status=="exact":assert rec_vectors==set(front)
    return {"inventory":assets,"capacity":capacity,"fees":fees,"status":status,"cartesian_count":space,
            "examined":examined,"unique_feasible_vectors":len(plans),"recursive_candidates":report["plans"],
            "recursive_s":recursive_s,"cartesian_s":time.perf_counter()-begin,
            "front":[{"vector":list(k),"plan":list(v)} for k,v in sorted(front.items())],
            "recursive_front":primary}


def worker(task):
    row,p=task["row"],task["protocol"]
    cpu,wall=time.process_time(),time.perf_counter()
    kind=task["kind"]
    if kind=="cut":
        spec,failed=row["graph"],row["failed"]
        method=task["method"]
        result=(enumerate_query(spec,failed,p["cut_candidate_cap"]) if method=="enum"
               else smt_query(spec,failed,p) if method=="smt" else whole_set(spec,failed))
        start=time.perf_counter()
        if result.get("witness") is not None:
            assert covered(spec,failed+result["witness"])
            assert len(set(result["witness"]))==result["hi"] and not set(failed)&set(result["witness"])
        result["verification_s"]=time.perf_counter()-start
    else:
        result=temporal(row,p) if kind=="trajectory" else migration(row,p)
    multiplier=1 if sys.platform=="darwin" else 1024
    return {**result,"worker_cpu_s":time.process_time()-cpu,"worker_wall_s":time.perf_counter()-wall,
            "worker_peak_rss_bytes":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*multiplier,
            "solver_child_peak_rss_bytes":resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*multiplier}


def launch(kind,row,p,method=None):
    start=time.perf_counter()
    try:
        proc=subprocess.run([sys.executable,"-m","experiments.phase7e_scale","--worker"],
                            input=json.dumps({"kind":kind,"row":row,"protocol":p,"method":method}),
                            text=True,capture_output=True,timeout=p["worker_seconds"])
    except subprocess.TimeoutExpired:
        return {"status":"resource_limit","worker_elapsed_s":time.perf_counter()-start}
    if proc.returncode:
        return {"status":"error","diagnostic":proc.stderr.replace(str(Path.cwd())+"/","")}
    return {**json.loads(proc.stdout),"worker_elapsed_s":time.perf_counter()-start}


def run(p,output):
    results={"cuts":[],"trajectories":[],"migration":[]}
    for n,family,seed in product(p["cut_sizes"],p["cut_families"],p["seeds"]):
        spec=graph(n,family,seed)
        for failed in ([],[next(iter(spec["roots"]))]):
            block={"roots":n,"family":family,"seed":seed,"graph":spec,"failed":failed}
            methods=["enum","smt"]+(["whole_set"] if n==16 else [])
            solvers={method:launch("cut",block,p,method) for method in methods}
            valid=[r for r in solvers.values() if "lo" in r and r["lo"] is not None]
            if valid:assert max(r["lo"] for r in valid)<=min(r["hi"] for r in valid)
            if "whole_set" in solvers and "lo" in solvers["whole_set"]:
                ref=solvers["whole_set"]
                for guess in solvers.values():
                    if guess.get("witness") and guess.get("lo")==guess.get("hi"):
                        assert sorted(guess["witness"]) in ref["witnesses"]
                if solvers["enum"].get("count") is not None:
                    assert solvers["enum"]["count"]==len(ref["witnesses"])
            results["cuts"].append({**block,"solvers":solvers})
    for key,kind,regime,fields in (("trajectories","trajectory","trajectory_regimes",("roots","budget","horizon")),
                                    ("migration","migration","migration_regimes",("assets","horizon"))):
        for dims,seed in product(p[regime],p["seeds"]):
            row={**dict(zip(fields,dims)),"seed":seed}
            results[key].append({**row,"result":launch(kind,row,p)})
    output.mkdir(parents=True,exist_ok=True)
    for name,rows in results.items():
        with (output/f"{name}.jsonl.gz").open("wb") as raw,gzip.GzipFile(filename="",fileobj=raw,mtime=0) as f:
            for row in rows:f.write((json.dumps(row,sort_keys=True,allow_nan=False)+"\n").encode())
    print("Scaling complete", {k:len(v) for k,v in results.items()})


if __name__=="__main__":
    if sys.argv[1:]==["--worker"]:
        print(json.dumps(worker(json.load(sys.stdin)),allow_nan=False))
    else:
        import argparse,hashlib
        cli=argparse.ArgumentParser(description=__doc__)
        cli.add_argument("--output-dir",type=Path,required=True)
        args=cli.parse_args()
        frozen=Path("experiments/phase7e_protocol.json").read_bytes()
        assert hashlib.sha256(frozen).hexdigest()=="2363e873aea88ad959bc8344d6feb6c86e489630e566eba0bf016b25f9ab0d63"
        run(json.loads(frozen),args.output_dir)
