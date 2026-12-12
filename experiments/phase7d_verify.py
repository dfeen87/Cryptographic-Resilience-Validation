"""Archive every Phase 7D.1 proof, bounded trace, and negative control."""
import argparse
from dataclasses import asdict
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import time

from experiments import phase7d_model as model
from experiments import phase7d_reference as reference

REGISTRY=Path("verification/phase7d_obligations.json")
FROZEN={
    str(REGISTRY):"ef764a3c7d833471774401e35892e1460580ee3bc90301a7ad4bc7c63dd9d764",
    "docs/PHASE7D_FORMAL_SPECIFICATION.md":"95025bc1870309e6520f0c2416e5f784a239a8c2ce0531ba3d6a1ec81a9f6ff0",
    "docs/PHASE7D_VERIFICATION_PROTOCOL.md":"d395d3d5b4551944c07174fada4fd66cc3181aeecc6c0c301d11d87907a6a43e",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def solver(script,timeout):
    start=time.perf_counter()
    try:
        proc=subprocess.run(["z3","-in"],input=script,text=True,capture_output=True,timeout=timeout)
        return {"exit":proc.returncode,"stdout":proc.stdout,"stderr":proc.stderr,
                "wall_seconds":round(time.perf_counter()-start,6)}
    except subprocess.TimeoutExpired as error:
        def decoded(output):
            return output.decode(errors="replace") if isinstance(output,bytes) else (output or "")
        return {"exit":None,"stdout":decoded(error.stdout),"stderr":decoded(error.stderr),
                "wall_seconds":round(time.perf_counter()-start,6)}


def setup(registry):
    return ["(set-logic QF_LIA)","(set-option :random-seed 0)",
            f"(set-option :timeout {registry['timeout_ms']})","(set-option :produce-models true)"]


def check_formula(o,reg):
    is_quorum=o["method"]=="quorum_finite"
    decl,clauses=model.quorum_query(o["case"]) if is_quorum else model.wallet_query(o,reg)
    header="\n".join(setup(reg)+decl+[f"(assert {c})" for c in clauses])+"\n(check-sat)\n"
    primary=solver(header,reg["process_timeout_seconds"])
    statuses={"sat","unsat","unknown"}
    status=next((line.strip() for line in primary["stdout"].splitlines() if line.strip() in statuses),"error")
    if primary["exit"] is None:
        status="resource_limit"
    elif primary["exit"] or "(error" in primary["stdout"]:
        status="error"
    details={"status":status,"primary":primary,"script":header}
    if status in statuses:
        suffix="(get-info :all-statistics)\n"
        if status=="sat":
            suffix="(get-model)\n"+suffix
        elif status=="unknown":
            suffix="(get-info :reason-unknown)\n"+suffix
        details["replay_script"]=header+suffix
        details["replay"]=solver(header+suffix,reg["process_timeout_seconds"])
    return details


def finite_projection(reg):
    edges=reference.enumerate_reference()
    s,z,u=model.symbols(0),model.symbols(1),model.inputs(0)
    stages={name:i for i,name in enumerate(reference.STAGES)}
    def match(item,vals):
        return model.AND(model.eq(vals["P"],stages[item.stage]),model.eq(vals["L"],item.predecessor),
                         model.eq(vals["S"],item.successor),model.eq(vals["B"],item.fees))
    edge_clauses=[model.AND(match(a,s),model.event(u,event),match(b,z)) for a,event,b in edges]
    # Hold the authorized environment existential over non-settlement fields.
    allow=model.OR(*(model.event(u,name) for name in reference.NAMES))
    prefix=setup(reg)+model.declarations(2,1)+[f"(assert {c})" for c in
            (model.invariant(s,1),model.admissibility(s,z,u,"persistent",1),model.transition(s,z,u),allow)]
    reject=["(push 1)",f"(assert {model.NOT(model.OR(*edge_clauses))})","(check-sat)","(pop 1)"]
    include=[line for c in edge_clauses for line in ("(push 1)",f"(assert {c})","(check-sat)","(pop 1)")]
    script="\n".join(prefix+reject+include)+"\n"
    result=solver(script,reg["process_timeout_seconds"])
    expected=["unsat"]+["sat"]*len(edges)
    status="pass" if result["exit"]==0 and result["stdout"].split()==expected else "unexpected"
    replay={}
    for name,events in {"duplicate":["policy","txprepare","submit","confirm"],
                        "premature":["policy","txprepare","submit"]}.items():
        trace=reference.replay_lineage(events,name)
        replay[name]=[asdict(s) for s in trace]
        assert trace[-1].successor>0
        assert trace[-1].predecessor>0 if name=="duplicate" else trace[-1].stage=="pending"
    return {"status":status,"states":len({a for a,_,_ in edges}),"edge_count":len(edges),
            "edges":[[asdict(a),tag,asdict(z)] for a,tag,z in edges],"mutation_replay":replay,
            "script":script,"primary":result}


def finite_checks(case,reg):
    if case=="projection":
        return finite_projection(reg)
    if case=="horizon":
        values=[]
        for horizon in range(1,5):
            for confirm in range(horizon+2):
                outcome=reference.horizon_report(confirm,horizon,100)
                assert outcome["satoshi_time"]==100*min(confirm,horizon)
                assert (outcome["post_event_unresolved"]!=outcome["pre_event_unresolved"])==(confirm==horizon)
                values.append({"horizon":horizon,"confirm":confirm,**outcome})
        return {"status":"pass","cases":values}
    traces=[[(0,0,0),(200,2,0),(None,1,0)],[(1,1,2),(None,3,7)],[]]
    results=[reference.trajectory_objectives(trace,1) for trace in traces]
    assert results==[(200,0,0),(None,0,23),(None,0,0)]
    separated=reference.optimize_objectives([[(0,3,0)],[(0,1,100)]],1)
    assert separated=={"J1":None,"J2":3,"J3":100}
    return {"status":"pass","traces":traces,"outcomes":results,"independent_maxima":separated}


def verifiable_hashes(paths):
    return {str(p):digest(p) for p in sorted(set(Path(p) for p in paths))}


def verify(output):
    m=json.loads((output/"manifest.json").read_text())
    for files in ("source_sha256","artifact_sha256"):
        for name,h in m[files].items():
            path=Path(name) if files=="source_sha256" else output/name
            if digest(path)!=h:
                raise ValueError(f"Hash mismatch: {path}")
    with gzip.open(output/"solver_outcomes.jsonl.gz","rt") as f:
        rows=[json.loads(line) for line in f]
    registry=json.loads(REGISTRY.read_text())["obligations"]
    if [r["obligation"]["id"] for r in rows]!=[r["id"] for r in registry]:
        raise ValueError("Executed obligation inventory differs from registry")
    if any(r["status"]!=r["obligation"]["expected"] for r in rows):
        raise ValueError("Verification gate has unexpected outcomes; inspect the preserved report")
    print("Verified",len(rows),"registered outcomes and all archived hashes")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output-dir",required=True,type=Path)
    ap.add_argument("--verify",action="store_true")
    ap.add_argument("--spec-commit")
    ap.add_argument("--implementation-commit")
    args=ap.parse_args()
    if args.verify:
        verify(args.output_dir)
        return
    if not args.spec_commit or not args.implementation_commit:
        ap.error("Provide frozen revision identities")
    if verifiable_hashes(FROZEN)!=FROZEN:
        raise ValueError("Frozen specification or registry bytes changed")
    reg=json.loads(REGISTRY.read_text())
    out=args.output_dir
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    start=time.perf_counter()
    for obligation in reg["obligations"]:
        d=finite_checks(obligation["case"],reg) if obligation["method"]=="finite_exhaustive" else check_formula(obligation,reg)
        rows.append({"obligation":obligation,**d})
        print(obligation["id"],d["status"],"expected",obligation["expected"],flush=True)
    compressed=out/"solver_outcomes.jsonl.gz"
    with compressed.open("wb") as raw,gzip.GzipFile(filename="",fileobj=raw,mtime=0,mode="wb") as f:
        for row in rows:
            f.write((json.dumps(row,separators=(",",":"),allow_nan=False,sort_keys=True)+"\n").encode())
    adverse=[{"obligation":r["obligation"],"status":r["status"],"row":i}
             for i,r in enumerate(rows,1) if r["obligation"]["method"] in
             ("counterexample","mutation","unstrengthened_induction_attempt") or
             (r["status"]=="sat" and r["obligation"]["id"] in ("Q-mobile","Q-crash","Q-disjoint"))]
    (out/"counterexample_registry.json").write_text(json.dumps(adverse,indent=2)+"\n")
    named={r["obligation"]["id"]:r for r in rows}
    for name,id in (("wallet_induction_v1.smt2","I-mixed"),("quorum_mobile_v1.smt2","Q-mobile")):
        (out/name).write_text(named[id].get("replay_script",named[id]["script"]))
    sources=[*FROZEN,*Path("experiments").glob("phase7d*.py"),Path("test_phase7d.py"),
             *Path("verification").glob("phase7*.smt2"),
             Path("reports/phase7b/phase7b_run.json"),Path("reports/phase7c/manifest.json")]
    files=("solver_outcomes.jsonl.gz","counterexample_registry.json","wallet_induction_v1.smt2","quorum_mobile_v1.smt2")
    manifest={"classification":"Proposed / Modeled","version":reg["version"],
              "spec_commit":args.spec_commit,"implementation_commit":args.implementation_commit,
              "elapsed_seconds":round(time.perf_counter()-start,4),
              "source_sha256":verifiable_hashes(sources),
              "artifact_sha256":{name:digest(out/name) for name in files},
              "environment":{"platform":platform.platform(),"python":sys.version,"python_sha256":digest(Path(sys.executable)),
                             "z3":subprocess.check_output(["z3","--version"],text=True).strip(),
                             "z3_sha256":digest(Path(shutil.which("z3")))}}
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    verify(out)


if __name__=="__main__":
    main()
