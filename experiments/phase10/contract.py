"""Phase 10A version 1. Pin the ledger separately from experimental decisions."""
import csv
from graphlib import TopologicalSorter
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = "cdf6b81e38df2cc4d8bb69e5c73441ccfc36c2c9"
MATH = "CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md"
MANIFEST = "verification/lean/proof_manifest.json"
AXIOMS = "reports/phase9e/verified_axioms.json"
LEDGER = "reports/phase9f/closure_register.json"
PINS = {
    MATH: "bce765f56895bd09919100b4ff9d9399060830dd3d91acc28e9b8a8429fd4da2",
    MANIFEST: "6a9589574ae4671c4c5bcc92e96d4d9420f951cf6573c2351b0be92b8991280f",
    AXIOMS: "ff1bcce55bcc8a240e892aa7bb6cafdf304c27257a1fb9506dc9975f2a22f4d5",
    LEDGER: "5271dda3305991188b997db8fed98dd2c4e625713a4eff7bf6245059ee6df156",
    "verification/lean/CRV.lean": "22273b0aa69f9f99d7d09edcba97b1f08f5fd363e5d9958bf381cc1e32f655c3",
}
# PINS describes the original audited Phase 9 baseline. The integrated
# editorial revision is a separate exact-byte pin, not an alternative hash
# accepted at runtime. See INTEGRATION_RECORD.json for the comparison.
INTEGRATED_MATH_REVISION = "d71b0d7ccf4ff613daac7c050b03fa3199509248"
INTEGRATED_MATH_SHA256 = "71d91f6830100777de4aaf44fc656c02987dd08c3dabcfcb312b576f2e341874"
ACTIVE_PINS = {**PINS, MATH: INTEGRATED_MATH_SHA256}
MATRIX = "951a6580d28147e878dfb42f9fe9bda8d6dedd78368ee954777185b5020998eb"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def verify_pins(root=ROOT):
    for path, expected in ACTIVE_PINS.items():
        check(sha256((root / path).read_bytes()).hexdigest() == expected, path)


def validate(raw):
    verify_pins()
    ledger, manifest, audit = (json.loads((ROOT / p).read_bytes())
                               for p in (LEDGER, MANIFEST, AXIOMS))
    names = set(manifest["declarations"])
    check(len(names) == 25 and names == set(audit["axioms"]), "declarations")
    check(all(set(a) <= set(manifest["allowed_axioms"]) for a in audit["axioms"].values()), "axioms")
    source = (ROOT / MATH).read_text(encoding="utf8")
    ids = set(re.findall(r"^#{3,4} (CRV-(?:DEF|THM|LEM|LAW)-\d{3}) ", source, re.M))
    ids.update(re.findall(r"^\| (H[1-7]) \|", source, re.M))
    written = {x["id"] for x in ledger["proof_obligations"] + ledger["laws"]}
    check(len(ids) == 45 and len(written) == 29 and written <= ids, "inventory")
    rows = list(csv.DictReader(raw.decode().splitlines(), delimiter="|", strict=True))
    check(len(rows) == len(ids) and {r["id"] for r in rows} == ids, "missing or duplicate")
    graph = {}
    for r in rows:
        check(None not in r and all(v and v.strip() for k, v in r.items()
                                    if k != "dependencies"), "missing field")
        check(r["deployment_status"] == "unknown", "no assumed support")
        graph[r["id"]] = r["dependencies"].split()
        check(set(graph[r["id"]]) <= ids, "dangling dependency")
    tuple(TopologicalSorter(graph).static_order())
    check(sha256(raw).hexdigest() == MATRIX, "unregistered matrix change")
    check(all((ROOT / r["reference"]).is_file() for r in rows), "absent reference")
    return rows


if __name__ == "__main__":
    print(BASE, len(validate((HERE / "matrix.psv").read_bytes())), "mapped obligations")
