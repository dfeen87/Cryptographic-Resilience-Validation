#!/usr/bin/env python3
"""Independent axiom and source audit for Phase 15B Lean 4.19.0 formal proofs."""
from __future__ import annotations

import pathlib
import re
import sys

ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
BANNED_RE = re.compile(r"\b(sorry|admit|sorryAx|axiom|unsafe|native_decide|run_tac)\b")
THEOREM_RE = re.compile(r"^theorem\s+([A-Za-z0-9_']+)", re.MULTILINE)
PRINT_RE = re.compile(r"^#print axioms Phase15B\.([A-Za-z0-9_']+)", re.MULTILINE)
OUTPUT_NONE_RE = re.compile(r"^'Phase15B\.([A-Za-z0-9_']+)' does not depend on any axioms\s*$")
OUTPUT_SOME_RE = re.compile(r"^'Phase15B\.([A-Za-z0-9_']+)' depends on axioms: \[(.*)\]\s*$")


def audit(lean_path: pathlib.Path, lean_log_path: pathlib.Path) -> int:
    source = lean_path.read_text(encoding="utf-8")
    banned = BANNED_RE.findall(source)
    if banned:
        print(f"FAIL: banned token(s) found in {lean_path}: {sorted(set(banned))}", file=sys.stderr)
        return 1

    theorems = THEOREM_RE.findall(source)
    prints = PRINT_RE.findall(source)
    if len(theorems) != len(set(theorems)):
        print("FAIL: duplicate theorem names found", file=sys.stderr)
        return 1
    if theorems != prints:
        missing = sorted(set(theorems) - set(prints))
        extra = sorted(set(prints) - set(theorems))
        print(
            f"FAIL: #print axioms mismatch (missing={missing}, extra={extra}, order_match={theorems == prints})",
            file=sys.stderr,
        )
        return 1

    log_lines = lean_log_path.read_text(encoding="utf-8").splitlines()
    seen_axioms: dict[str, set[str]] = {}
    for line in log_lines:
        m_none = OUTPUT_NONE_RE.match(line)
        if m_none:
            seen_axioms[m_none.group(1)] = set()
            continue
        m_some = OUTPUT_SOME_RE.match(line)
        if m_some:
            raw = m_some.group(2).strip()
            ax = {tok.strip() for tok in raw.split(",") if tok.strip()}
            seen_axioms[m_some.group(1)] = ax

    missing_out = [t for t in theorems if t not in seen_axioms]
    if missing_out:
        print(f"FAIL: compiler output missing axiom report for: {missing_out}", file=sys.stderr)
        return 1

    for t in theorems:
        bad = seen_axioms[t] - ALLOWED_AXIOMS
        if bad:
            print(f"FAIL: theorem Phase15B.{t} uses non-standard axioms: {sorted(bad)}", file=sys.stderr)
            return 1

    print(
        f"PASS: {len(theorems)} theorems verified in {lean_path.name}; 0 banned tokens; axioms subset of {sorted(ALLOWED_AXIOMS)}"
    )
    return 0


def main() -> int:
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <Phase15BProofs.lean> <lean_output.txt>", file=sys.stderr)
        return 2
    return audit(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))


if __name__ == "__main__":
    raise SystemExit(main())
