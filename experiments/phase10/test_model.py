"""Bounded exhaustive checks against independent tables and a closed-form oracle."""
from itertools import product
import unittest

from model import Status, advance, balance, criterion, eligible


class Refinement(unittest.TestCase):
    def test_lattice(self):
        for vector in product(Status, repeat=5):
            inputs = dict(zip("MEPIO", vector))
            expected = min(vector, key=[Status.NO, Status.GAP, Status.OUT, Status.YES].index)
            self.assertIs(criterion(inputs), expected)
            for name, weaker in product(inputs, (Status.GAP, Status.OUT, Status.NO)):
                replaced = {**inputs, name: weaker}
                expected = min(replaced.values(), key=[Status.NO, Status.GAP, Status.OUT, Status.YES].index)
                self.assertIs(criterion(replaced), expected)
        for malformed in ({}, dict.fromkeys("MEPIO", True), dict.fromkeys("MEPIOX", Status.YES),
                          dict.fromkeys("MEPIO", []), {**dict.fromkeys("MEPIO", Status.NO), "M": "bad"}):
            self.assertIs(criterion(malformed), Status.GAP)

    def test_predicates(self):
        fields = "authentic identity consistent fresh complete budget witness boundary".split()
        for mask in range(256):
            facts = {k: bool(mask & (1 << i)) for i, k in enumerate(fields)}
            self.assertEqual(eligible(**facts), mask == 255)
            for k in fields:
                self.assertFalse(eligible(**{**facts, k: None}))

    def test_transition_relation(self):
        relation = {(0, "authorize", 1): 1, (1, "confirm", 2): 2}
        accepted = 0
        for stage, event, serial, amount, expected, ok in product(
                range(3), ("authorize", "confirm", "rollback"), range(4),
                range(3), range(3), (False, True)):
            want = relation.get((stage, event, serial)) if amount == expected and ok else None
            try:
                got = advance(stage, event, serial, amount, expected, ok)
            except ValueError:
                got = None
            self.assertEqual(got, want)
            if got is not None:
                accepted += 1
                old, pending, new = balance(got, amount)
                self.assertEqual(old + new, expected)
                self.assertEqual(pending, expected if event == "authorize" else 0)
        self.assertEqual(accepted, 6)
        for bad in (-1, True, 1.0):
            with self.assertRaises(ValueError):
                advance(0, "authorize", 1, bad, 1, True)

    def test_or_boundary(self):
        # Two distinct governance requirements and a direct settlement path.
        def minimum(predicate):
            return min(a + b + s for a, b, s in product((0, 1), repeat=3)
                       if predicate(a and b, s))
        self.assertEqual(minimum(lambda g, s: g or s),
                         min(minimum(lambda g, s: g), minimum(lambda g, s: s)))
        self.assertEqual(minimum(lambda g, s: g and s), 3)

    def test_witness_refinement(self):
        from copy import deepcopy
        from runpy import run_path
        from crv import ResilienceEngine
        from contract import ROOT
        from oracle import replay
        fixture = run_path(str(ROOT / "examples/value_time.py"))
        for sats, h, tau, shared, budget in product((0, 2), (0, 1), (1, 2), (False, True), (0, 1)):
            m = deepcopy(fixture["MODEL"])
            for a in m["assets"]:
                a["value_sats"] = sats
            if shared:
                m["assets"][1]["settlement_targets"] = [["rule-a"]]
            m["stages"][1]["dwell_hours"] = h
            m["target_cut"] = tau
            t = dict(fixture["TRAJECTORY"], failure_budget=budget)
            data = ResilienceEngine().assess_migration(m, t).to_dict()["migration"]
            args = dict(sats=sats, dwell=(0, h, 1), threshold=tau, shared=shared, budget=budget)
            replay(data, **args)
            for bad in ({"value": -1}, {"witness": [[], ["root-a"], []]}, {"kind": "unknown"}):
                with self.assertRaises(ValueError):
                    replay(dict(data, J1={**data["J1"], **bad}), **args)
        for invalid in (dict(budget=2), dict(dwell=(0, 1)), dict(threshold=True)):
            with self.assertRaises(ValueError):
                replay(data, **{**args, **invalid})

    def test_assessment_imports(self):
        import ast
        from contract import HERE, ROOT
        for path in [*list((ROOT / "src/crv").rglob("*.py")),
                     *(HERE / name for name in ("contract.py", "model.py", "evidence.py", "oracle.py"))]:
            for item in ast.walk(ast.parse(path.read_bytes())):
                modules = ([x.name for x in item.names] if isinstance(item, ast.Import)
                           else [item.module or ""] if isinstance(item, ast.ImportFrom) else [])
                for module in modules:
                    self.assertFalse(set(module.split(".")) & {"regtest", "operations", "experiments"})
