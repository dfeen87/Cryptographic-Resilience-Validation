"""Reproduce confirmatory data and the predeclared exploratory limit replay."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import time

from experiments.phase7c_structure import structure,architecture
from experiments.phase7c_temporal import trajectory,migration,objective,dominates
from experiments.phase7c_stats import aggregate

CONFIG=Path("experiments/phase7c_protocol.json")
FROZEN_SHA256="28b63a987e7a62f343855e60f15ba85932f548e8b56f6224e852054bba6a7b82"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(output, name, rows):
    dest=output/f"{name}.jsonl.gz"
    with dest.open("wb") as raw,gzip.GzipFile(filename="",fileobj=raw,mtime=0,mode="wb") as f:
        for row in rows:
            f.write((json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode())
    return {"sha256":digest(dest),"rows":len(rows)}


def verify(output):
    manifest=json.loads((output/"manifest.json").read_text())
    for file,h in manifest["source_sha256"].items():
        if digest(Path(file))!=h:
            raise ValueError(file)
    for name,item in manifest["datasets"].items():
        file=output/f"{name}.jsonl.gz"
        with gzip.open(file,"rt") as f:
            if sum(isinstance(json.loads(line),dict) for line in f)!=item["rows"] or digest(file)!=item["sha256"]:
                raise ValueError(file)
    if digest(output/"summary.json")!=manifest["summary_sha256"]:
        raise ValueError("summary.json")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output-dir",required=True,type=Path)
    ap.add_argument("--verify",action="store_true")
    ap.add_argument("--protocol-commit")
    ap.add_argument("--implementation-commit")
    args=ap.parse_args()
    output=args.output_dir
    if args.verify:
        verify(output)
        print("Verified Phase 7C dataset and source hashes")
        return
    if not args.protocol_commit or not args.implementation_commit:
        ap.error("Use the frozen protocol and implementation revision IDs")
    if digest(CONFIG)!=FROZEN_SHA256:
        raise ValueError("Protocol differs from the registered version")
    p=json.loads(CONFIG.read_text())
    seeds=[p["seed_start"]+p["seed_stride"]*i for i in range(p["clusters"])]
    prior=json.loads(Path("experiments/phase7b_protocol.json").read_text())
    assert not set(seeds)&set(prior["seeds"])
    output.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    s=[row for seed in seeds for row in structure(seed,p)]
    replay=[{"seed":r["seed"],"family":r["family"],"cases":r.pop("replay")} for r in s]
    print("Structural inputs:",len(s),flush=True)
    a=[architecture(seed,p) for seed in seeds]
    print("Architecture cells:",sum(len(r["cells"]) for r in a),flush=True)
    t=[trajectory(seed,p["resilience_target"]) for seed in seeds]
    for row in t:
        for model,r in row["results"].items():
            if model!="restricted":
                assert r["J1"]==row["results"]["static"]["J1"]
    m=[migration(seed,p) for seed in seeds]
    for row in m:
        for case in row["rows"].values():
            for arm in case["online"].values():
                arm["dominated_by_offline"] = any(dominates(objective(r,row["horizon"]),objective(arm,row["horizon"]))
                                                 for r in case["offline"]["front"])
    print("Trajectory schedules and migration pairs:",len(t),2*len(m),flush=True)
    registry=[]
    for row in s:
        for name,case in row["cases"].items():
            if case["lo"]!=case["hi"]:
                registry.append({"kind":"bounded_cut","seed":row["seed"],"family":row["family"],"case":name,"cut":case})
    for row in t:
        for name,r in row["results"].items():
            if not r["optimizer_overlap"]:
                registry.append({"kind":"disjoint_optimizers","seed":row["seed"],"model":name,"result":r})
    for row in m:
        for direction,case in row["rows"].items():
            base=case["online"]["largest"]
            for name,r in case["online"].items():
                if r["J3"]<base["J3"] and r["remaining_sats"]>base["remaining_sats"]:
                    registry.append({"kind":"exposure_completion_tradeoff","seed":row["seed"],"order":direction,
                                     "strategy":name,"strategy_result":r,"largest":base})
    pairs={name:dump(output,name,d) for name,d in
           (("structural",s),("architectures",a),("trajectories",t),("migration",m),
            ("exploratory_limits",replay),("adverse_registry",registry))}
    summary=aggregate(s,a,t,m,p)
    summary["solver_status"]=dict(Counter(c["status"] for row in s for c in row["cases"].values()))
    summary["replay_status"]=dict(Counter(c["status"] for row in replay for c in row["cases"].values()))
    summary["H01_H06"]={f"H0{i}":"NOT ESTABLISHED" for i in range(1,7)}
    (output/"summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")
    sources=[CONFIG,Path("docs/PHASE7C_CONFIRMATORY_PROTOCOL.md"),Path("test_phase7c.py"),
             *sorted(Path("experiments").glob("phase7c*.py"))]
    manifest={"classification":p["classification"],"protocol_commit":args.protocol_commit,
              "implementation_commit":args.implementation_commit,"seeds":seeds,"datasets":pairs,
              "summary_sha256":digest(output/"summary.json"),"source_sha256":{str(f):digest(f) for f in sources},
              "runtime_seconds":round(time.perf_counter()-start,3),
              "environment":{"python":sys.version,"platform":platform.platform(),
                             "z3":subprocess.check_output(["z3","--version"],text=True).strip(),
                             "node":subprocess.check_output(["node","--version"],text=True).strip()}}
    (output/"manifest.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    verify(output)
    print("Verified", {k:v["rows"] for k,v in pairs.items()})


if __name__=="__main__":
    main()
