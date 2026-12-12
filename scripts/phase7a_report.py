#!/usr/bin/env python3
"""Run the Phase 7A suite and archive concise, machine-checkable results."""
import argparse
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import appendix_bcd_validation_engine as engine
from test_formal_verification import MODEL, PHASE7A_MODEL, run_z3
from test_phase7a_audit import (check_all_small_cuts, check_completions_and_paths,
                                check_quorum_intersections, check_random_migrations,
                                engine_value, reference_cut, truth_table)

SEED = 20261211
BASELINE = "51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc"


def execute(path, *argv):
    proc = subprocess.run(argv, cwd=path, capture_output=True, text=True, check=True, timeout=120)
    prefix = str(path.resolve()) + "/"
    return {"stdout": proc.stdout.replace(prefix, "").strip(),
            "stderr": proc.stderr.replace(prefix, "").strip()}


def hashes(root, files):
    return {path: hashlib.sha256((root / path).read_bytes()).hexdigest() for path in files}


def summarize_modeled(report):
    comparisons = report["solver_cross_validation"]
    return {
        "dual_solver_comparisons": comparisons["total_queries_cross_checked"],
        "dual_solver_agreements": comparisons["exact_agreements"],
        "reconstructed_D0_D7_cuts": {name: row["kappa_total"]
                                     for name, row in report["ablation_and_sensitivity"]["baseline_D0_D7"].items()},
        "D7_envelopes": {
            name: {
                "verdict": data["D7"]["envelope_verdict"],
                "predicates": data["D7"]["predicates"],
                "uncertainty_lower": data["D7"]["uncertainty_detail"]["kappa_under_lower"],
                "C10a_under_budget": data["D7"]["uncertainty_detail"]["eq_C10a_holds_for_all_budgeted_failures"],
            }
            for name, data in report["eq_D12_acceptance_envelope"].items()
        },
        "null_hypotheses": report["null_hypotheses_H01_H06"],
    }


def baseline_report(baseline):
    if (baseline / ".git").exists():
        head = execute(baseline, "git", "rev-parse", "HEAD")["stdout"]
        if head != BASELINE:
            raise ValueError(f"Expected pinned baseline {BASELINE}, found {head}")
    report = execute(baseline, sys.executable, "appendix_bcd_validation_engine.py", "--seed", str(SEED), "--summary-only")
    formal = "verification/phase7_appendix_cd_prospective_v4.smt2"
    return {
        "pinned_commit": BASELINE,
        "sha256": hashes(baseline, ("appendix_bcd_validation_engine.py", "test_appendix_bcd_validation.py",
                                   "test_formal_verification.py", formal, ".github/workflows/validation.yml",
                                   "scripts/check_original_js_fixtures.cjs", "fixtures/original_js_safety.json")),
        "fixture_run": execute(baseline, "node", "scripts/check_original_js_fixtures.cjs"),
        "test_run": execute(baseline, sys.executable, "-m", "unittest", "-v",
                            "test_appendix_bcd_validation", "test_formal_verification"),
        "z3_v4": execute(baseline, "z3", "-smt2", formal)["stdout"].splitlines(),
        "engine_summary": json.loads(report["stdout"]),
        "legacy_counterexamples": json.loads(execute(
            ROOT, sys.executable, "scripts/phase7a_legacy_repro.py", str(baseline),
        )["stdout"]),
    }


def check_seeded_cut_inputs(comparisons):
    count = 0
    for row in comparisons["raw_queries"]:
        spec = row["spec"]
        roots = spec["root_strata"]
        deps = {c: frozenset(rs) for c, rs in spec["component_deps"].items()}
        targets = tuple(map(frozenset, spec["targets"]))
        reductions = {r: frozenset(rs) for r, rs in spec["reductions"].items()}
        f = frozenset(row["F"])
        permitted = None if row["allowed_roots"] is None else frozenset(row["allowed_roots"])
        allowed = frozenset(roots) if permitted is None else permitted
        expected = reference_cut(truth_table(roots, deps, targets, reductions), f, allowed)
        actual = engine.solve_min_cut_verified(engine.HypergraphSpec(spec["name"], roots, deps, targets, reductions),
                                               f, permitted)
        if expected != (engine_value(actual), actual.witnesses):
            raise AssertionError((row, expected, actual))
        count += 1
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, help="Optional unmodified pinned checkout or verified source snapshot")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    modeled = engine.run_full_validation_suite(SEED)
    files = ("appendix_bcd_validation_engine.py", "test_appendix_bcd_validation.py", "test_phase7a_audit.py",
             "test_formal_verification.py", "scripts/phase7a_report.py", "scripts/phase7a_legacy_repro.py",
             "fixtures/original_js_safety.json", str(MODEL.relative_to(ROOT)), str(PHASE7A_MODEL.relative_to(ROOT)),
             ".github/workflows/validation.yml")
    run = execute(ROOT, sys.executable, "-m", "unittest", "-v")
    phase7a_outcomes = run_z3(PHASE7A_MODEL)
    result = {
        "classification": "Proposed / Modeled",
        "environment": {"python": sys.version, "node": execute(ROOT, "node", "-v")["stdout"],
                        "z3": execute(ROOT, "z3", "--version")["stdout"], "platform": platform.platform()},
        "seeds": {"historical_cross_solver": SEED, "phase7a_random_controls": 20261212},
        "baseline": None if args.baseline is None else baseline_report(args.baseline.resolve()),
        "phase7a": {
            "sha256": hashes(ROOT, files),
            "test_run": run,
            "historic_js": execute(ROOT, "node", "scripts/check_original_js_fixtures.cjs"),
            "z3_v4": run_z3(MODEL),
            "z3_phase7a": dict(zip(phase7a_outcomes[::2], phase7a_outcomes[1::2])),
            "modeled_results": summarize_modeled(modeled),
            "independent_references": {
                **check_all_small_cuts(), **check_completions_and_paths(),
                **check_quorum_intersections(), **check_random_migrations(),
                "seeded_cut_queries": check_seeded_cut_inputs(modeled["solver_cross_validation"]),
            },
        },
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
