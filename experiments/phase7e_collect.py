"""Summarize Phase 7E outcomes and inventory project-local provenance."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
import platform
import shutil
from statistics import median
import subprocess
import sys

from experiments.phase7e_replay import read, records, sha


def write(path,data):
    path.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output",type=Path)
    ap.add_argument("--protocol-commit",required=True)
    ap.add_argument("--implementation-commit",required=True)
    args=ap.parse_args()
    output=args.output
    rows=records(output/"cuts.jsonl.gz")
    summaries=defaultdict(list)
    adverse=[]
    sessions=Counter()
    for row in rows:
        for name,r in row["solvers"].items():
            summaries[row["roots"],name].append(r)
            if r["status"]!="exact" or (r.get("lo")!=r.get("hi")):
                adverse.append({"kind":"cut","size":row["roots"],"seed":row["seed"],"family":row["family"],
                                "failures":row["failed"],"solver":name,"result":r})
        usable=[x for x in row["solvers"].values() if x.get("lo") is not None]
        if not usable:
            sessions["unavailable"]+=1
        else:
            lo,hi=max(s["lo"] for s in usable),min(s["hi"] for s in usable)
            if lo>hi:raise ValueError("Contradictory bounds")
            sessions["exact" if lo==hi else "bounded"]+=1
    table=[]
    for (n,method),cases in sorted(summaries.items()):
        times=[1000*x["worker_wall_s"] for x in cases if "worker_wall_s" in x]
        counts=Counter(x["status"] for x in cases)
        table.append({"roots":n,"method":method,"n":len(cases),
                      "cut_exact":sum(x.get("lo")==x.get("hi") and x.get("lo") is not None for x in cases),
                      "status":dict(counts),"median_wall_ms":median(times) if times else None,
                      "max_wall_ms":max(times,default=None),
                      "peak_worker_rss_bytes":max((x.get("worker_peak_rss_bytes",0) for x in cases),default=0),
                      "peak_solver_child_rss_bytes":max((x.get("solver_child_peak_rss_bytes",0) for x in cases),default=0)})
    temporal={}
    for source in ("trajectories","migration"):
        observed=records(output/f"{source}.jsonl.gz")
        temporal[source]=dict(Counter(r["result"]["status"] for r in observed))
        for r in observed:
            if r["result"]["status"]!="exact":
                adverse.append({"kind":source,**r})
    replay=read(output/"replay_comparison.json")
    output_summary={"cut_table":table,"cut_merged_certificates":dict(sessions),"temporal_status":temporal,
                    "replay_classifications":dict(Counter(r["classification"] for r in replay))}
    write(output/"summary.json",output_summary)
    write(output/"resource_and_discrepancy_registry.json",{"resource":adverse,"replay":replay})
    local=[p for p in Path(".").rglob("*") if p.is_file() and not any(part.startswith(".") for part in p.parts)
           and "__pycache__" not in p.parts and not str(p).startswith("reports/")]
    local.extend(p for p in Path(".github").rglob("*.yml") if p.is_file())
    paths={str(p):sha(p) for p in sorted(local)}
    env={"platform":platform.platform(),"python":sys.version,"rng":"Python random.Random (MT19937)",
         "seeds":read(Path("experiments/phase7e_protocol.json"))["seeds"]}
    for tool in ("python","node","z3"):
        binary=Path(sys.executable if tool=="python" else shutil.which(tool))
        env[tool+"_executable_sha256"]=sha(binary)
        env[tool+"_version"]=subprocess.check_output([str(binary),"--version"],text=True).strip()
    write(output/"provenance.json",{"classification":"Proposed / Modeled","protocol_commit":args.protocol_commit,
          "implementation_commit":args.implementation_commit,"source_sha256":paths,
          "environment":env,"artifacts":{str(p.relative_to(output)):sha(p) for p in sorted(output.rglob("*"))
                                         if p.is_file() and p.name!="provenance.json"}})


if __name__=="__main__":
    main()
