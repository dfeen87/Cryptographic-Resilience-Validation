"""Fail closed unless each registered Lean declaration has approved axiom output."""
import hashlib
import json
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parent
manifest = json.loads((root / "proof_manifest.json").read_text(encoding="utf-8"))
source = root / "CRV.lean"
source_text = source.read_text(encoding="utf-8")
expected = set(manifest["declarations"])
declared = {"CRV." + name for name in re.findall(r"^theorem (\w+)", source_text, re.M)}
printed = set(re.findall(r"^#print axioms (\S+)", source_text, re.M))
if not expected or len(expected) != len(manifest["declarations"]) or expected != declared or expected != printed:
    raise SystemExit("Proof registration does not cover every theorem and axiom command")
if re.search(r"\b(sorry|admit|sorryAx|axiom|unsafe|native_decide|run_tac)\b", source_text.replace("#print axioms", "")):
    raise SystemExit("Forbidden proof escape token in source")
log = Path(sys.argv[1]).read_text(encoding="utf-8")
results = {}
pattern = r"^'([^']+)' (does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])\s*$"
for name, _, axioms in re.findall(pattern, log, re.M):
    if name in results:
        raise SystemExit(f"Duplicate axiom report: {name}")
    values = sorted(a.strip() for a in axioms.split(",") if a.strip())
    if set(values) - set(manifest["allowed_axioms"]):
        raise SystemExit(f"Unapproved axioms for {name}: {values}")
    results[name] = values
if set(results) != expected:
    raise SystemExit(f"Axiom audit incomplete: missing={sorted(expected-set(results))}, extra={sorted(set(results)-expected)}")
print(json.dumps({"status":"kernel_checked_registered_declarations",
                  "toolchain":manifest["toolchain"],
                  "source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
                  "declaration_count":len(results),"axioms":results,
                  "scope":"selected mathematical statements, not Python refinement"},
                 sort_keys=True,separators=(",",":")))
