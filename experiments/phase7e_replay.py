"""Clean-worktree replay and semantics-aware archive comparison."""
import argparse
from collections import Counter
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import time

ROOT=Path(__file__).resolve().parents[1]
REVISIONS={
    "legacy":"51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc",
    "7a":"5e3689552015e17634c66ffd1bc1f207a5bcab47",
    "7b":"3264a68e2a2c65c103d0051852895b5f4923e280",
    "7c":"4fc20b48d92db3fd9c07175b8476c2be6a437031",
    "7d":"94c78eab6bd2753024fd88c4d6dd7e0aa123a7ab",
    "7d-first":"63468fba38bfd993c6878b62cb5ccd9bc6c558a0",
}
PY=sys.executable


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def records(path):
    with gzip.open(path,"rt",encoding="utf-8") as f:return list(map(json.loads,f))


def normalize(obj,omit):
    if isinstance(obj,dict):
        return {k:normalize(v,omit) for k,v in obj.items() if k not in omit}
    if isinstance(obj,list):return [normalize(x,omit) for x in obj]
    return obj


def almost(x,y):
    if isinstance(x,float) and isinstance(y,(int,float)) or isinstance(y,float) and isinstance(x,(int,float)):
        return math.isclose(x,y,rel_tol=1e-12,abs_tol=1e-9)
    if type(x)!=type(y):return False
    if isinstance(x,dict):return x.keys()==y.keys() and all(almost(x[k],y[k]) for k in x)
    if isinstance(x,list):return len(x)==len(y) and all(almost(a,b) for a,b in zip(x,y))
    return x==y


class Replay:
    def __init__(self,out,worktrees):
        self.out=out
        self.worktrees=worktrees
        self.commands=[]
        self.comparisons=[]

    def check(self,label,accept,classification,**details):
        self.comparisons.append({"check":label,"classification":classification if accept else "unexplained_discrepancy",**details})

    def execute(self,label,cwd,argv,expected=0,timeout=420):
        start=time.perf_counter()
        env={k:v for k,v in os.environ.items() if k in ("PATH","TMPDIR","SYSTEMROOT","WINDIR")}
        env.update(PYTHONNOUSERSITE="1",PYTHONDONTWRITEBYTECODE="1",PYTHONHASHSEED="0",LC_ALL="C",LANG="C")
        proc=subprocess.run(argv,cwd=cwd,env=env,text=True,capture_output=True,timeout=timeout)
        sanitized=lambda s:s.replace(str(self.out),"<replay>").replace(str(self.worktrees),"<sources>").replace(sys.executable,"python")
        self.commands.append({"label":label,"argv":[sanitized(a) for a in argv],"status":proc.returncode,
                              "expected":expected,"wall_s":time.perf_counter()-start,
                              "stdout":sanitized(proc.stdout),"stderr":sanitized(proc.stderr)})
        if proc.returncode!=expected:
            raise RuntimeError(f"Unexpected exit at {label}; see replay log")
        return proc.stdout

    def a(self):
        cwd=self.worktrees/"7a"
        path=self.out/"phase7a.json"
        self.execute("Phase 7A independent controls and known-defective legacy",cwd,
                     [PY,"scripts/phase7a_report.py","--baseline",str(self.worktrees/"legacy"),"--output",str(path)])
        old,new=read(ROOT/"reports/phase7a_experiment.json"),read(path)
        keys=("historic_js","independent_references","modeled_results","z3_v4","z3_phase7a","sha256")
        self.check("Phase 7A corrected evidence",all(old["phase7a"][k]==new["phase7a"][k] for k in keys),
                   "semantically_identical",keys=list(keys))
        keys=("engine_summary","legacy_counterexamples","pinned_commit","sha256","z3_v4")
        self.check("Pre-7A baseline and defects",all(old["baseline"][k]==new["baseline"][k] for k in keys),
                   "semantically_identical",keys=list(keys))

    def b(self):
        cwd=self.worktrees/"7b"
        out=self.out/"phase7b"
        old=ROOT/"reports/phase7b"
        self.execute("Phase 7B primary",cwd,[PY,"-m","experiments.phase7b_run","--output-dir",str(out),
                     "--implementation-commit",read(old/"phase7b_run.json")["implementation_commit"]],
                     timeout=420)
        exp=json.loads(self.execute("Phase 7B exploratory",cwd,[PY,"-m","experiments.phase7b_exploratory"]))
        self.check("7B exploratory constructed case",exp==read(old/"phase7b_exploratory.json"),"semantically_identical")
        for kind in ("architecture","plane_contrasts","trajectories","migration"):
            name=f"phase7b_{kind}.jsonl.gz"
            self.check("7B "+kind,records(old/name)==records(out/name),
                       "byte_identical" if sha(old/name)==sha(out/name) else "semantically_identical")
        first,second=[records(p/"phase7b_hypergraphs.jsonl.gz") for p in (old,out)]
        from experiments.phase7e_scale import covered
        # The historical graph uses lists of targets per path. Check the newest witness
        # against the complete mathematical closure of its raw graph and radius.
        comparable=True
        differences=[]
        for x,y in zip(first,second,strict=True):
            comparable &= {k:v for k,v in x.items() if k!="queries"}=={k:v for k,v in y.items() if k!="queries"}
            for radius,a in x["queries"].items():
                b=y["queries"][radius]
                if a["status"]!=b["status"] or a["upper"]!=b["upper"] or a["lower"]!=b["lower"]:
                    differences.append({"size":x["size"],"family":x["family"],"seed":x["seed"],"radius":radius,
                                         "historical":[a["status"],a["lower"],a["upper"]],
                                         "replay":[b["status"],b["lower"],b["upper"]]})
                if a["upper"] is not None and b["upper"] is not None:
                    comparable &= max(a["lower"],b["lower"])<=min(a["upper"],b["upper"])
                if a["status"]=="infinite" or b["status"]=="infinite":
                    comparable &= a["status"]==b["status"]
                for result in (a,b):
                    witness=result["witness"]
                    if witness is None:continue
                    original=x["graph"]
                    scope=set(result["uncertainty_components"])
                    spec={"roots":original["roots"],"edges":original["edges"],
                          "paths":{f"{p}:{i}":target for p,targets in original["paths"].items() for i,target in enumerate(targets)},
                          "deps":{c:rs+(["unknown"] if c in scope else []) for c,rs in original["deps"].items()}}
                    comparable &= len(set(witness))==result["upper"] and set(witness)<=(set(spec["roots"])|({"unknown"} if scope else set()))
                    comparable &= covered(spec,witness)
        self.check("7B 600 graph/radius queries",comparable,
                   "solver_bounded_and_witness_variation" if differences else "valid_witness_variation",
                   bounds_differences=differences,rows=len(first))
        for key in ("migration_summary","trajectory_summary","historical_and_reconstructed","H01_H06"):
            self.check(f"7B {key}",almost(read(old/"phase7b_run.json")[key],read(out/"phase7b_run.json")[key]),
                       "numerically_equivalent")

    def c(self):
        cwd=self.worktrees/"7c"
        out=self.out/"phase7c";old=ROOT/"reports/phase7c"
        m=read(old/"manifest.json")
        self.execute("Phase 7C primary",cwd,[PY,"-m","experiments.phase7c_run","--output-dir",str(out),
                     "--protocol-commit",m["protocol_commit"],"--implementation-commit",m["implementation_commit"]])
        for key in m["datasets"]:
            name=key+".jsonl.gz"
            same=sha(old/name)==sha(out/name)
            self.check("7C "+key,same or normalize(records(old/name),{"wall_ms"})==normalize(records(out/name),{"wall_ms"}),
                       "byte_identical" if same else "semantically_identical_excluding_timing")
        self.check("7C paired statistics",almost(read(old/"summary.json"),read(out/"summary.json")),"numerically_equivalent")

    def d(self,first=False):
        key="7d-first" if first else "7d"
        cwd=self.worktrees/key
        out=self.out/key
        old=ROOT/"reports/phase7d"/("initial_attempt" if first else ".")
        hist=read(old/"manifest.json")
        self.execute("Phase 7D initial failed mutation" if first else "Phase 7D corrected obligations",cwd,
                     [PY,"-m","experiments.phase7d_verify","--output-dir",str(out),
                     "--spec-commit",hist["spec_commit"],"--implementation-commit",hist["implementation_commit"]],int(first))
        a,b=[records(q/"solver_outcomes.jsonl.gz") for q in (old,out)]
        omit={"primary","replay"}
        wallet=all(normalize(x,omit)==normalize(y,omit) for x,y in zip(a,b,strict=True))
        self.check("7D first" if first else "7D corrected",wallet,"same_queries_and_statuses_allowing_alternative_models",
                   counts=dict(Counter(row["status"] for row in b)),
                   unexpected=[x["obligation"]["id"] for x in b if x["status"]!=x["obligation"]["expected"]])

    def archive(self):
        cwd=self.worktrees/"7d"
        output=self.out/"archived_gemini_control.json"
        self.execute("Original supplied simulator exploration",cwd,[PY,"archive/gemini/appendix_cd_resilience_sim.py",
                     "--json-out",str(output)])
        self.execute("Original supplied larger engine",cwd,[PY,"archive/gemini/appendix_bcd_validation_engine.py",
                     "--seed","20261211","--summary-only"])
        self.execute("Original supplied SMT v3",cwd,["z3","-smt2","archive/gemini/phase7_appendix_cd_prospective_v3.smt2"])
        # The supplied text/HTML does not define a versioned historic invocation for all outputs.
        self.comparisons.append({"check":"original supplied simulator and JS fixtures",
                                 "classification":"executed_supplied_simulator_historical_parity_unavailable",
                                 "detail":"Original generated-report parameter and environment receipt is incomplete. JS fixture checker is a separate replay.",
                                 "output_sha256":sha(output)})

    def save(self):
        (self.out/"comparison.json").write_text(json.dumps(self.comparisons,indent=2,sort_keys=True)+"\n")
        (self.out/"commands.json").write_text(json.dumps(self.commands,indent=2,sort_keys=True)+"\n")


def worktree_snapshots(dest):
    dest.mkdir()
    for name,rev in REVISIONS.items():
        observed=subprocess.check_output(["git","rev-parse",rev+"^{commit}"],cwd=ROOT,text=True).strip()
        if rev!=observed:raise ValueError(name)
        result=subprocess.check_output(["git","archive",rev],cwd=ROOT)
        d=dest/name;d.mkdir()
        with tarfile.open(fileobj=io.BytesIO(result)) as f:f.extractall(d,filter="data")
    return dest


def integrity(out=None):
    if (ROOT / "tests/layout.json").is_file() and (ROOT / "tests/test_phase7c.py").is_file():
        command = [PY, str(ROOT / "scripts/run_research_checks.py"), "integrity"]
        if out is not None:
            command.extend(["--output-dir", str(out.resolve())])
        subprocess.run(command, cwd=ROOT, check=True)
        return
    for module,path in (("phase7b_run","phase7b"),("phase7c_run","phase7c"),("phase7d_verify","phase7d")):
        subprocess.run([PY,"-m","experiments."+module,"--verify","--output-dir","reports/"+path],cwd=ROOT,check=True)
    if out:
        for name,digest in read(out/"provenance.json")["artifacts"].items():
            if sha(out/name)!=digest:raise ValueError(name)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("replay","formal","integrity","quick"))
    p.add_argument("--output-dir",type=Path)
    p.add_argument("--worktrees",type=Path,help="Previously source-verified snapshots")
    args=p.parse_args()
    if args.mode=="quick":
        if (ROOT / "tests/layout.json").is_file() and (ROOT / "tests/test_phase7c.py").is_file():
            subprocess.run([PY, str(ROOT / "scripts/run_research_checks.py"), "quick"], cwd=ROOT, check=True)
            return
        subprocess.run([PY,"-m","unittest","-q"],cwd=ROOT,check=True)
        subprocess.run(["node","scripts/check_original_js_fixtures.cjs"],cwd=ROOT,check=True)
        return
    if args.mode=="integrity":
        integrity(args.output_dir)
        return
    if not args.output_dir:p.error("output-dir is required")
    out=args.output_dir.resolve();out.mkdir(parents=True,exist_ok=True)
    w=args.worktrees.resolve() if args.worktrees else worktree_snapshots(out/"sources")
    runner=Replay(out,w)
    try:
        if args.mode=="replay":
            runner.execute("Full baseline regression",w/"7d",[PY,"-m","unittest","-q"])
            runner.execute("Historical JS fixtures",w/"7d",["node","scripts/check_original_js_fixtures.cjs"])
            runner.a();runner.b();runner.c();runner.archive()
        runner.d();runner.d(first=True)
    finally:
        runner.save()
    if any(x["classification"]=="unexplained_discrepancy" for x in runner.comparisons):
        raise ValueError("Unexplained replay discrepancy; see comparison.json")
    print("Replay complete",len(runner.comparisons),"comparisons")


if __name__=="__main__":
    main()
