"""Properties and targeted controls for Phase 7B independent models."""
import itertools
import json
import math
import random
import subprocess
import unittest
from pathlib import Path

import appendix_bcd_validation_engine as engine
from experiments.phase7b_cuts import family, oracle, outcome, smt_cut, worst_case
from experiments.phase7b_structural import architecture, generate_graph
from experiments.phase7b_temporal import (dominates, heuristic, inventory, objective_vector, optimize_schedules,
                                           schedule_record, subsets, trajectory_case)

ROOT = Path(__file__).parent
PARAMS = json.loads((ROOT / "experiments/phase7b_protocol.json").read_text())

EXPECTED_Z3 = {
    "zero-dwell-tight-without-all-stage-exposure": "sat",
    "positive-dwell-forced-gap": "unsat",
    "persistence-mutation-reaches-upper-bound": "sat",
    "numerical-ceiling-alone-allows-rollback": "sat",
    "commit-binding-blocks-uncommitted-rollback": "unsat",
    "settlement-preserves-legacy-before-confirmation": "unsat",
    "authorization-switch-mutation": "sat",
    "settlement-reachable": "sat",
}


def formal_checks():
    output = subprocess.run(["z3", "-smt2", str(ROOT / "verification/phase7b_mathematical_controls.smt2")],
                            text=True, capture_output=True, check=True, timeout=30)
    if output.stderr:
        raise RuntimeError(output.stderr)
    lines = output.stdout.splitlines()
    if lines != [s for entry in EXPECTED_Z3.items() for s in entry]:
        raise AssertionError(lines)
    return dict(zip(lines[::2], lines[1::2]))


class TestMathematics(unittest.TestCase):
    def test_smt_mathematical_controls(self):
        self.assertEqual(formal_checks(), EXPECTED_Z3)

    def test_three_independent_cut_formulations(self):
        for seed, kind in itertools.product(range(6), ("sparse", "clustered", "adversarial")):
            spec, _ = generate_graph(8, kind, seed)
            # Direct powerset truth-table evaluation for every initiating set.
            safe = [(f, outcome(spec, f)) for f in subsets(sorted(spec["roots"]), len(spec["roots"]))]
            accepted = [roots for roots, result in safe if result]
            k = min(map(len, accepted), default=math.inf)
            witnesses = sorted(sorted(roots) for roots in accepted if len(roots) == k)
            raw = engine.HypergraphSpec("small independent fixture", spec["roots"],
                                       {c: frozenset(r) for c, r in spec["deps"].items()},
                                       tuple(map(frozenset, family(spec))),
                                       {a: frozenset(b) for a, b in spec["edges"].items()})
            prod = engine.solve_min_cut_verified(raw)
            self.assertEqual(oracle(spec), (prod.kappa, list(map(list, prod.witnesses))))
            self.assertEqual(oracle(spec), (None if math.isinf(k) else k, witnesses))
            self.assertEqual(smt_cut(spec, 1500, 5)["upper"], prod.kappa)

    def test_empty_zero_and_typed_terms(self):
        spec, _ = generate_graph(8, "dense", -19)
        empty = {**spec, "paths": {}}
        unconditional = {**spec, "paths": {"p": [[]]}}
        self.assertEqual(oracle(empty), (None, []))
        self.assertEqual(smt_cut(empty, 1500, 5)["status"], "infinite")
        self.assertEqual(oracle(unconditional), (0, [[]]))
        self.assertEqual(smt_cut(unconditional, 1500, 5)["upper"], 0)
        self.assertIsNone(worst_case(None, 0))
        # Existing off-stratum failure reduces the additional typed cut.
        typed = {"roots": {"a": "math", "b": "infra"}, "deps": {"x": ["a"], "y": ["b"]},
                 "paths": {"p": [["x", "y"]]}, "edges": {}}
        self.assertEqual(oracle(typed, allowed=["a"]), (None, []))
        self.assertEqual(oracle(typed, failed=["b"], allowed=["a"]), (1, [["a"]]))

    def test_new_path_can_make_hardening_worse(self):
        roots = {"a": "infra", "b": "auth", "c": "math"}
        base = {"roots": roots, "deps": {r: [r] for r in roots},
                "paths": {"spend": [["a", "b"]]}, "edges": {}}
        changed = {**base, "paths": {"spend": [["a", "b", "c"]], "exception": [["b"]]}}
        self.assertEqual(oracle(base), (2, [["a", "b"]]))
        self.assertEqual(oracle(changed), (1, [["b"]]))

    def test_generalized_threshold_and_partial_overlap(self):
        for mask in (0, 11, 31):
            spec, _ = architecture(mask, "three_family_hypothetical")
            baseline, _ = oracle(spec)
            for f in subsets(sorted(spec["roots"]), 1):
                conditional, _ = oracle(spec, failed=f)
                self.assertGreaterEqual(conditional, max(0, baseline - len(f)))
        spec, _ = architecture(31, "three_family_hypothetical", injection="host_partial")
        self.assertEqual(oracle(spec)[0], 2)


class TestTemporal(unittest.TestCase):
    def test_constant_trace_floor_and_inclusion(self):
        for seed in range(12):
            results = trajectory_case(seed, PARAMS["trajectory"])["results"]
            for name in ("unrestricted_mobile", "persistent", "remediated", "rate_limited", "math_irreversible", "mixed"):
                self.assertEqual(results[name]["J1"], results["static_full"]["J1"])
            for small, big in (("static_restricted", "static_full"), ("static_full", "persistent"),
                               ("persistent", "rate_limited"), ("rate_limited", "remediated"),
                               ("remediated", "math_irreversible"), ("math_irreversible", "unrestricted_mobile")):
                for metric in ("J2", "J3"):
                    self.assertLessEqual(results[small][metric], results[big][metric])

    def test_settlement_and_exact_front(self):
        p = PARAMS["migration"]
        assets = inventory(-27, PARAMS)
        for policy in p["governance"]:
            plan = heuristic(assets, "largest_first", 2, p["fee_budget"], p["horizon"])
            row = schedule_record(assets, plan, policy, p["threshold"], p["budget"], p["horizon"], True)
            for stage in row["stages"]:
                self.assertEqual(sum(a["sats"] for a in stage["outputs"]), sum(a["sats"] for a in assets))
                for asset in assets:
                    confirm = row["confirmation"][asset["id"]]
                    expected = asset["id"] if confirm is None or stage["stage"] < confirm else asset["successor"]
                    self.assertIn(expected, {a["id"] for a in stage["outputs"]})
            result = optimize_schedules(assets, policy, 2, p)
            self.assertEqual(result["status"], "optimal")
            vectors = [objective_vector(r, p["horizon"]) for r in result["pareto"]]
            self.assertFalse(any(dominates(a, b) for a, b in itertools.permutations(vectors, 2)))
            opt = objective_vector(result["optimum"], p["horizon"])
            self.assertFalse(any(dominates(v, opt) for v in vectors))
        early = optimize_schedules(assets, p["governance"][0], 2, {**p, "max_exact_assignments": 1})
        self.assertEqual(early["status"], "resource_limit")
        self.assertIsNone(early["optimum"])
