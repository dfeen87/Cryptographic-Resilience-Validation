"""Build the consolidated catalogue and audit repository-local evidence."""
from collections import Counter
import argparse
import gzip
from hashlib import sha1
import json
from pathlib import Path
import re
from urllib.parse import unquote

from experiments.phase7e_replay import read, records, sha
from scripts.run_research_checks import historical_path, relocation_map


ROOT=Path(".")
OUT=Path("reports/phase7f")
INDEX=OUT/"artifact_index.json"
PROVENANCE=OUT/"provenance.json"


def write(path,obj):
    path.write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+"\n")


def catalogue():
    pending=[]
    def add(id,description,property,source,locator,interpretation):
        pending.append({"id":id,"description":description,"property_or_assumption":property,
                        "source":source,"locator":locator,"corrected_interpretation":interpretation})
    for r in read(Path("reports/phase7a_counterexamples.json"))["records"]:
        add(r["id"],r["baseline_behavior"],r["manuscript"],"reports/phase7a_counterexamples.json",
            r["id"],r["corrected_outcome"])
    for r in read(Path("reports/phase7b/phase7b_mathematical_counterexamples.json"))["records"]:
        add(r["id"],r["kind"],r["reference"],"reports/phase7b/phase7b_mathematical_counterexamples.json",
            r["id"],r["correction"])
    items=[
       ("STRUCT-SHARED","Shared initiating root reaches distinct controls","Independence of dependency sets",
        "fixtures/original_js_safety.json","D0–D6","Cryptographic detector diversity can share infrastructure or authority."),
       ("STRUCT-D6","Two-root rotation path persists in D6","Composite cut asserted from preferred path",
        "reports/phase7a_experiment.json","modeled_results","Check every declared path for the same protected outcome."),
       ("STRUCT-L1","All 16 exposed single-family classical cells tie after governance hardening","An improved governance cut raises the composite cut",
        "docs/PHASE7C_STATISTICAL_ROBUSTNESS.md","Factorial architecture","The weakest declared Layer-1 path can mask governance. Modeled two-component classical paths can behave differently."),
       ("TEMP-PERSIST","Persistent and rate-limited/verified-remediation families are not nested at budget two","Transferring a worst-case ordering between different feasible sets",
        "docs/PHASE7D_INDUCTIVE_INVARIANTS.md","Adversary inclusion","Persistent can acquire two roots in one event. Rate-limited verified remediation can drop g0. Each has an excluded transition in the other."),
       ("TEMP-100","The historical Phase 7C initializer would clip a generalized valid post-initial floor of 210 at 100","Finite sentinel represents infinity",
        "test_phase7d.py","test_infinity_and_different_optimization_goals","New generalized calculations represent infinity explicitly. Archived Phase 7C computations remain pinned."),
       ("FORMAL-FIRST","The first epoch mutation returned UNSAT because it blocked the first release","Negative control must reach the guarded transition",
        "reports/phase7d/initial_attempt/primary.log","M-epoch","Permit the initial legitimate release before relaxing epoch monotonicity. Preserve both runs."),
       ("MIG-RANK","Batch is worse in all jointly completed pairs yet improves exposure in four overall pairs","One J3 ranking holds across completion denominators",
        "reports/phase7c/summary.json","migration:batch","Report the unconditional and jointly completed comparisons with unresolved value."),
    ]
    for r in items:add(*r)
    explanations={
        "I-history-weak":"The pending nonce is unconstrained by the weaker premise. The strengthening binds it to the durable watermark.",
        "C-wallet-safe-layer1":"The legacy balance is exposed under m0 despite positive governance cut.",
        "C-unknown-dependency":"Budget two, g2 plus disclosed u, completes the target. The closed inventory cannot certify omitted incidence.",
        "C-recovered-exposure":"Wallet release preserves both accumulated exposure and the exposed legacy script.",
        "Q-mobile":"Use a bound on the union across decisions. A per-operation bound permits different corruptions of the overlap.",
        "Q-crash":"Preserve honest non-equivocation locks across restart.",
        "Q-disjoint":"Overlap within each epoch does not establish cross-epoch agreement. Joint old certification or an independently verified handoff is required.",
        "M-omitted-path":"Conditional disjunctive safety requires every relevant execution route.",
        "M-epoch":"Keep credential epoch monotone across legitimate release and reject retired authority.",
        "M-missing-acks":"Require three distinct persisted endorsements before atomic commit.",
        "M-nondurable-ack":"Bind each admitted record to actual durable persistence.",
        "M-checkpoint-fields":"Bind the nonce and every candidate field to the accepted certificate.",
        "M-context":"Bind wallet and epoch before restore.",
        "M-stale-restore":"Install the latest durable tuple within the declared model.",
        "M-authorized-only":"Authorization cannot substitute for durable commit evidence.",
        "M-stale-revocation":"Every applicable verifier must synchronize before release.",
        "M-compromised-recovery":"Recovery authority integrity and resilience floor are separately necessary.",
        "M-duplicated-lineage":"Confirmation atomically replaces the predecessor balance with one successor plus fee.",
        "M-premature-settlement":"Preserve the legacy output through preparation and submission.",
        "M-reset-exposure":"Recovery may change governance without changing historical economic exposure.",
    }
    for r in read(Path("reports/phase7d/counterexample_registry.json")):
        o=r["obligation"]; i=o["id"]
        add(i,f'{o["case"]} under {o["method"]}',o["method"],"reports/phase7d/solver_outcomes.jsonl.gz",
            r["row"],explanations[i])
    for i,r in enumerate(records(Path("reports/phase7c/adverse_registry.jsonl.gz")),1):
        desc="J₂ and J₃ maximizing sets are disjoint" if r["kind"]=="disjoint_optimizers" else "Lower J₃ coincides with greater unresolved value"
        add(f"7C-adverse-{i:03d}",desc,r["kind"],"reports/phase7c/adverse_registry.jsonl.gz",i,
            "Keep objective-specific witnesses." if r["kind"]=="disjoint_optimizers" else "Include completion and unresolved value.")
    for i,r in enumerate(read(Path("reports/phase7e/resource_and_discrepancy_registry.json"))["resource"],1):
        if r["kind"]=="cut":
            status=r["result"]["status"]
            desc=f"{r['size']}-root {r['family']} query: {r['solver']} returned {status}."
        else:
            desc=f"{r['kind']} independent comparator reached a registered resource limit."
        add(f"7E-bound-{i:03d}",desc,"Exactness and search completeness",
            "reports/phase7e/resource_and_discrepancy_registry.json",i,
            "Use the recorded interval or incomplete status. An upper witness does not certify optimum or witness-family completeness.")
    write(OUT/"counterexamples.json",{"classification":"Proposed / Modeled","entries":pending})


def all_files():
    return [a for a in ROOT.rglob("*") if a.is_file() and
            not any(part in {"__pycache__",".git",".mpl-cache",".venv",".DS_Store"} for part in a.parts)]


def link_audit(files):
    broken=[]
    linked=0
    for p in files:
        if p.suffix!=".md":continue
        for lineno,line in enumerate(p.read_text(encoding="utf-8").splitlines(),1):
            for tar in re.findall(r"\]\(([^)\s]+)\)",line):
                if re.match(r"^[a-z]+:",tar) or tar.startswith("#"):continue
                linked+=1
                destination = (p.parent / unquote(tar.split("#",1)[0])).resolve()
                if not destination.exists() and destination not in {INDEX.resolve(), PROVENANCE.resolve()}:
                    broken.append({"path":str(p),"line":lineno,"target":tar})
    return {"relative_targets_examined":linked,"broken":broken,
            "scope":"Markdown inline destinations, file existence. Anchors and external network availability are excluded."}


def sensitive_audit(files):
    flags=[]
    expressions={
        "private_key_pem":r"-----BEGIN (?:EC |RSA |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----",
        "credential_token_prefix":r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|AKIA[A-Z0-9]{16}|xox[baprs]-[0-9A-Za-z-]{24,}|AIza[0-9A-Za-z_-]{35})\b",
        "personal_filesystem_path":r"(?<![\w])(?:/" r"Users/" r"[^/\s]+/|/home"+r"/(?!agent/)[^/\s]+/|[A-Za-z]:\\\\Users\\\\[^\\\s]+\\\\)",
        "seed_phrase_assignment":r"(?i)\b(?:mnemonic|seed_phrase)\s*=\s*['\"][a-z]+(?: [a-z]+){11,}['\"]",
    }
    for p in files:
        if str(p).startswith("reports/phase7f/") and p.name in ("audit.json","provenance.json","artifact_index.json"):
            continue
        try:
            if p.suffix==".gz":
                with gzip.open(p,"rt",encoding="utf-8") as f:lines=f.readlines()
            else:
                lines=p.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for i,line in enumerate(lines,1):
            for name,expression in expressions.items():
                if re.search(expression,line):
                    flags.append({"kind":name,"file":str(p),"line_or_record":i})
    return {"indicators":flags,"scope":"Targeted patterns in text and compressed JSONL. No matched values recorded."}


def inventory():
    files=sorted(all_files())
    prior=read(Path("reports/phase7e/baseline_blobs.json"))
    verified=0; deviations=[]
    for name,expected in prior["files"].items():
        path=historical_path(name)
        if not path.exists():
            deviations.append({"path":name,"type":"missing"})
            continue
        content=path.read_bytes()
        blob=sha1(f"blob {len(content)}\0".encode()+content).hexdigest()
        if blob==expected:verified+=1
        else:deviations.append({"path":name,"type":"changed"})
    audit={"links":link_audit(files),"sensitive":sensitive_audit(files),"baseline_unmodified_blobs":verified,
           "baseline_differences":deviations,"ignored_generated_paths":["__pycache__",".mpl-cache",".git",".venv",".DS_Store"],
           "license_sha256":sha(Path("LICENSE")),"citation":"README metadata preserved. Foundational DOI identifies the manuscript."}
    write(OUT/"audit.json",audit)
    excluded={"artifact_index.json","provenance.json"}
    files=sorted(p for p in all_files() if not (p.parent==OUT and p.name in excluded))
    write(OUT/"artifact_index.json",{"files":[{"path":str(p),"bytes":p.stat().st_size,"sha256":sha(p)}
                   for p in files],"index_scope":"All delivered files except this index and its enclosing provenance manifest."})
    write(OUT/"provenance.json",{"classification":"Proposed / Modeled",
                                "phase7e_gate":"dcb0ee42d6072a47a23bb1b34d2683dbc716b863",
                                "baseline":prior["commit"],"baseline_source_receipt":"reports/phase7e/baseline_blobs.json",
                                "environment_and_historical_receipt":"reports/phase7e/provenance.json",
                                "index":"reports/phase7f/artifact_index.json",
                                "index_sha256":sha(OUT/"artifact_index.json"),
                                "files":len(files)})
    print("Index files",len(files),"baseline matches",verified,"links",audit["links"],"indicators",Counter(x["kind"] for x in audit["sensitive"]["indicators"]))


def verify():
    relocation_map()
    manifest=read(PROVENANCE)
    index=Path(manifest["index"])
    if sha(index)!=manifest["index_sha256"]:
        raise ValueError(index)
    paths = read(index)["files"]
    if manifest["files"] != len(paths) or len({e["path"] for e in paths}) != len(paths):
        raise ValueError("Inconsistent artifact count")
    for e in paths:
        path = Path(e["path"])
        if path.stat().st_size != e["bytes"] or sha(path)!=e["sha256"]:
            raise ValueError(path)
    cases = read(OUT/"counterexamples.json")["entries"]
    case_ids = {case["id"] for case in cases}
    if len(case_ids) != len(cases):
        raise ValueError("Duplicate counterexample identity")
    for case in cases:
        if not historical_path(case["source"]).is_file():
            raise ValueError(case["source"])
    evidence = read(OUT/"evidence_registry.json")["entries"]
    if len({entry["id"] for entry in evidence}) != len(evidence):
        raise ValueError("Duplicate evidence identity")
    for entry in evidence:
        if set(entry["counterexamples"]) - case_ids or not all(historical_path(p).exists() for p in entry["evidence"]):
            raise ValueError(entry["id"])
    for entry in read(OUT/"figure_sources.json"):
        if not all(Path(p).is_file() for p in [entry["figure"], *entry["datasets"]]):
            raise ValueError(entry["topic"])
    audit = read(OUT/"audit.json")
    if audit["links"]["broken"] or audit["sensitive"]["indicators"]:
        raise ValueError("Review consolidated audit before accepting this inventory")
    print("Verified consolidated index",manifest["files"],"evidence entries",len(evidence),"catalogue entries",len(cases))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("catalogue","inventory","verify"))
    args=p.parse_args()
    {"catalogue":catalogue,"inventory":inventory,"verify":verify}[args.mode]()
