"""Audit the printed dependencies separately from the historical Lean register."""
from pathlib import Path
import re
import sys

expected = set("deficitCover universalCut knownRoute publicUpdate quorumWindow visitBalance "
               "reuseFloor finiteReuse suffixBarrier elapsed projectionBound".split())
source = Path(__file__).with_name("Containment.lean").read_text()
for pattern in (r"^theorem (\w+)", r"^#print axioms (\w+)"):
    names = re.findall(pattern, source, re.M)
    if set(names) != expected or len(names) != len(expected):
        raise SystemExit("source and register disagree")
if re.search(r"\b(sorry|admit|sorryAx|axiom|unsafe|native_decide|run_tac)\b", source):
    raise SystemExit("unexpected proof escape")
report = Path(sys.argv[1]).read_text()
matches = re.findall(
    r"'QuantumContainment\.(\w+)' (?:does not depend on any axioms|depends on axioms:\s*\[([^\]]*)\])",
    report)
if len(matches) != len(expected) or {name for name, _ in matches} != expected:
    raise SystemExit("incomplete or duplicate Phase 11 axiom report")
for name, body in matches:
    deps = {x.strip() for x in body.split(",") if x.strip()}
    if deps - {"propext", "Classical.choice", "Quot.sound"}:
        raise SystemExit(f"{name}: unexpected axioms {deps}")
print("Checked dependencies of", len(matches), "Phase 11 declarations.")
