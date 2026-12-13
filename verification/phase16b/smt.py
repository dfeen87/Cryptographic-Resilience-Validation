"""Generate and strictly verify the ordered Phase 16B SMT transcript."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

EXPECTED = {
    "startup_66_38_time8": "unsat",
    "startup_66_38_future_bucket_mutation": "sat",
    "price_async_lower": "unsat",
    "price_common_lower": "unsat",
    "price_async_attainment": "unsat",
    "price_common_attainment": "unsat",
    "price_swapped_quantifier": "sat",
}

def disjoin(parts):
    return "(or " + " ".join(parts) + ")"


def conjoin(parts):
    return "(and " + " ".join(parts) + ")"


def smt_script():
    lines = ["(set-logic QF_LIA)", "(set-option :print-success false)"]

    def query(name, terms):
        lines.extend([f"; {name}", "(push 1)"])
        lines.extend(f"(assert {term})" for term in terms)
        lines.extend(["(check-sat)", "(pop 1)"])

    lines.extend(f"(declare-const w{i} Int)" for i in range(6))
    lines.append("(declare-const suffix Int)")
    base = [*(f"(>= w{i} 0)" for i in range(6)),
             "(<= (+ w0 w1 w2) 23)", "(<= (+ w3 w4 w5) 20)",
             "(<= 1 suffix)", "(<= suffix 8)"]
    real = []
    for j in range(1,9):
        available = " ".join(f"w{i}" for i in range(max(0,6-j),6))
        starts = f"(+ 0 {available})"
        real.append(f"(and (= suffix {j}) (>= {starts} (+ 40 suffix)))")
    query("startup_66_38_time8", [*base,disjoin(real)])
    query("startup_66_38_future_bucket_mutation", [*base,
          "(= suffix 3)", "(>= (+ w0 w1 w2 w3 w4 w5) (+ 40 suffix))"])
    lines.append("(declare-const M Int)")
    for t in (1,2):
        for i in range(6):
            lines.append(f"(declare-const a{t}_{i} Bool)")
    domains = ((0,1),(2,),(3,4,5))
    cover = {}
    for t in range(3):
        for banned,group in enumerate(domains):
            for j in range(t+1):
                terms=[]
                for lane in range(6):
                    if lane in group:
                        continue
                    present = "true" if j == 0 else disjoin([f"a{k}_{lane}" for k in range(j,t+1)])
                    terms.append(f"(ite {present} 1 0)")
                cover[t,banned,j]=f"(>= (+ {' '.join(terms)}) {1+t-j+1})"
    async_safe=conjoin([disjoin([cover[t,b,j] for j in range(t+1)])
                         for t in range(3) for b in range(3)])
    common_safe=conjoin([disjoin([conjoin([cover[t,b,j] for b in range(3)]) for j in range(t+1)])
                          for t in range(3)])
    costs=" ".join(f"(ite a{t}_{i} {'1' if i<3 else 'M'} 0)" for t in (1,2) for i in range(6))
    cost=f"(+ {costs})"

    def fixed(lanes):
        return [(f"a{t}_{i}" if t==2 and i in lanes else f"(not a{t}_{i})")
                for t in (1,2) for i in range(6)]

    query("price_async_lower",["(>= M 1)",async_safe,f"(< {cost} 2)"])
    query("price_common_lower",["(>= M 1)",common_safe,f"(< {cost} (+ M 2))"])
    query("price_async_attainment",["(>= M 1)",*fixed({0,1}),
          f"(not (and {async_safe} (= {cost} 2)))"])
    query("price_common_attainment",["(>= M 1)",*fixed({0,2,3}),
          f"(not (and {common_safe} (= {cost} (+ M 2))))"])
    query("price_swapped_quantifier",["(>= M 1)",*fixed({0,1}),async_safe,f"(not {common_safe})"])
    return "\n".join(lines)+"\n"


def check_stream(result, expected):
    if result.returncode != 0 or result.stderr.strip():
        raise ValueError("Z3 failed or emitted diagnostic output")
    actual = result.stdout.splitlines()
    if actual != list(expected.values()):
        raise ValueError(f"unexpected ordered solver transcript {actual!r}")
    return dict(zip(expected,actual))


def run(z3, artifact, out):
    if artifact.read_text() != smt_script():
        raise ValueError("SMT artifact differs from verified generator")
    version=subprocess.run([z3,"--version"],capture_output=True,text=True,check=True)
    if not version.stdout.startswith("Z3 version 4.16.0 ") or version.stderr:
        raise ValueError("expected Z3 4.16.0")
    out.mkdir(parents=True,exist_ok=True)
    receipt=out/"z3_receipt.json"
    receipt.unlink(missing_ok=True)
    result=subprocess.run([z3,"-smt2",str(artifact)],capture_output=True,text=True,timeout=60)
    (out/"z3.stdout.log").write_text(result.stdout)
    (out/"z3.stderr.log").write_text(result.stderr)
    (out/"z3_version.txt").write_text(version.stdout)
    verdicts = check_stream(result,EXPECTED)
    hashed=lambda s:hashlib.sha256(s).hexdigest()
    payload={"verdicts":verdicts,"ordered_checks":list(EXPECTED),
             "command":["z3","-smt2","verification/phase16b/obligations.smt2"],
             "logic":"QF_LIA","source_sha256":hashed(artifact.read_bytes()),
             "stdout_sha256":hashed(result.stdout.encode()),"stderr_sha256":hashed(result.stderr.encode()),
             "exit_code":result.returncode,"version":version.stdout.strip()}
    temp=receipt.with_suffix(".tmp")
    temp.write_text(json.dumps(payload,indent=2,sort_keys=True)+"\n")
    temp.replace(receipt)
    print(f"Checked {len(verdicts)} ordered QF_LIA verdicts")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--z3",default="z3")
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    run(args.z3,Path(__file__).with_name("obligations.smt2"),args.out)
