"""Reproduce frozen Phase 18 audit fields without altering archival files."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from itertools import product
import json
import math
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def verify_hashes():
    entries = {}
    for line in (HERE / "SHA256SUMS.txt").read_text().splitlines():
        digest, path = line.split("  ", 1)
        require(path not in entries, "duplicate manifest path")
        file = (ROOT / path).resolve()
        require(file.is_relative_to(HERE) and file.is_file(), "invalid manifest path")
        require(sha256(file.read_bytes()).hexdigest() == digest, f"digest mismatch: {path}")
        entries[path] = digest
    expected = {str(p.relative_to(ROOT)) for p in HERE.rglob("*")
                if p.is_file() and p.name != "SHA256SUMS.txt" and "__pycache__" not in p.parts}
    require(set(entries) == expected, "manifest coverage mismatch")

def mulberry32(seed):
    mask = 0xffffffff
    a = seed & mask
    while True:
        a = (a + 0x6D2B79F5) & mask
        t = ((a ^ (a >> 15)) * (1 | a)) & mask
        t = (((t + (((t ^ (t >> 7)) * (61 | t)) & mask)) & mask) ^ t)
        yield ((t ^ (t >> 14)) & mask) / 4294967296

def recovery(v, row):
    c = row["config"]
    r = mulberry32(c["seed"])
    delays = []
    if v == 2:
        b = c["detectBase"] + c["signBase"] + c["mempoolBase"]
        probs = [c["pCongestion"], c["pPinning"], c["pGatewayDegraded"]]
        extra = [c["congestionSpike"], c["pinningDelay"], c["gatewayDelay"]]
        for _ in range(c["trials"]):
            x = b + next(r) * 10
            for p, d in zip(probs, extra):
                if next(r) < p:
                    x += d
            delays.append(x)
        exact = 0.0
        for bits in product((0, 1), repeat=3):
            mass = math.prod(p if x else 1-p for x,p in zip(bits, probs))
            offset = b + sum(x*d for x,d in zip(bits, extra))
            exact += mass * max(0, min(1, (offset+10-c["deltaCsv"])/10))
        count_key, rate_key = "failures", "failureRate"
    else:
        b = c["detectMean"] + c["signMean"] + c["mempoolMean"]
        L, p, d = c["jitterMax"], c["pinningProb"], c["pinningDelay"]
        for _ in range(c["trials"]):
            jitter = ((next(r)+next(r))/2)*L
            pin = d if next(r)<p else 0
            delays.append(b+jitter+pin)
        def H(z):
            if z <= 0: return 1.0
            if z <= .5: return 1-2*z*z
            if z < 1: return 2*(1-z)**2
            return 0.0
        delta = c["deltaCsv"]
        exact = ((1-p)*H((delta-b)/L)+p*H((delta-b-d)/L)
                 if L else (1-p)*(b>=delta)+p*(b+d>=delta))
        count_key, rate_key = "breaches", "empiricalBreachRate"
    n = c["trials"]
    count = sum(x >= c["deltaCsv"] for x in delays)
    require(row["trials"] == n and row[count_key] == count, "failure count mismatch")
    rate = count/n
    require(abs(rate-row[rate_key]) <= .00000051, "rate mismatch")
    delays.sort()
    for name, q in (("p50",.5),("p95",.95),("p99",.99)):
        require(abs(delays[math.floor(n*q)]-row[name])<=.000500001, name+" mismatch")
    z = 1.95996
    denom = 1+z*z/n
    center = (rate+z*z/(2*n))/denom
    half = z*math.sqrt((rate*(1-rate)+z*z/(4*n))/n)/denom
    for x,y in zip((max(0,center-half),min(1,center+half)),row["wilson95"],strict=True):
        require(abs(x-y)<=.00000051, "Wilson interval mismatch")
    return exact

def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True, timeout=120).stdout

def main():
    verify_hashes()
    total = 0
    for v in (2,3):
        src = HERE / "archive" / f"v{v}"
        name = f"crv_v{v}"
        saved = load(src / f"{name}_audit_results.json")
        with TemporaryDirectory(prefix=f"crv-v{v}-") as tmp:
            out = Path(tmp)
            def stage(filename):
                p = out / filename
                # Replace only the historical fixed output directory in the temporary copy.
                p.write_text((src / filename).read_text(encoding="utf-8").replace("/mnt/data/", out.as_posix()+"/"),encoding="utf-8")
                return str(p)
            harness = stage(f"{name}_audit_harness.js")
            if v == 2:
                fresh = json.loads(run("node", harness))
                topology = json.loads(run("node", stage(f"{name}_topology_harness.js")))
                require(len(topology)==64, "v2 topology coverage")
                require(len({tuple(sorted(t["state"]["directCompromised"])) for t in topology})==64,"duplicate topology")
                verifier = out / f"{name}_bundled_verifier.py"
                verifier_args = []
            else:
                html = str(src / "workbench_v3.html")
                run("node", harness, html)
                fresh = load(out / f"{name}_audit_results.json")
                verifier = out / f"{name}_verifier.py"
                verifier_args = ["--workbench-html",html]
            required = ({"vectors","mutations","mc","checks","rev","advance","badMC","hashes"} if v==2 else
                        {"vectors","mutations","settlement","topology","mc","counterexamples","hashes"})
            require(set(fresh)==required, f"v{v} replay field coverage changed")
            for k in required:
                require(fresh[k]==saved[k], f"v{v} replay mismatch: {k}")
            evidence = out / f"{name}_evidence.json"
            require(verifier.read_bytes()==(src / verifier.name).read_bytes(),"verifier source mismatch")
            run(sys.executable, str(verifier), str(evidence), *verifier_args)
            require(len(fresh["vectors"])==14 and all(x["passed"] for x in fresh["vectors"]),"regression vectors")
            require(sum(bool(x["killed"]) for x in fresh["mutations"])==(6 if v==2 else 7),"mutation witnesses")
            if v==2:
                r = fresh["checks"]["recovery_compromised"]
                require(r["verdicts"]["custody"]=="CONTAINED" and r["verdicts"]["txAccepted"] and all(x["cardinality"]==0 for x in r["minCuts"].values()),"shared recovery counterexample changed")
            else:
                require(len(fresh["settlement"])==6 and sum(x["steps"] for x in fresh["settlement"])==21,"trace coverage")
                require(len(fresh["topology"])==64,"v3 topology coverage")
                r = fresh["counterexamples"]["unboundDestination"]
                require(r["accepted"] and r["invariants"]["allHold"],"destination counterexample changed")
            ideal = saved["exact_continuous_probabilities"] if v==2 else saved["independentChecks"]["idealAnalyticalRates"]
            require(len(fresh["mc"])==len(ideal)==(7 if v==2 else 8),"MC coverage")
            for row, expected in zip(fresh["mc"],ideal,strict=True):
                require(math.isclose(recovery(v,row),expected,abs_tol=1e-12),"analytical probability mismatch")
                total += row["trials"]
        print(f"v{v}.0: frozen replay fields, supplied verifier, recovery counts and summaries reproduced")
    require(total==750000,"trial coverage mismatch")
    print("Phase 18: 750,000 trial evaluations; archived defects reproduced; no production assurance claimed.")

if __name__ == "__main__":
    main()
