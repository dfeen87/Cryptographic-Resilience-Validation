"""Phase 8F.2 matched ablation invariants and prospective falsification checks."""
from pathlib import Path
from runpy import run_path
import unittest

EX=run_path(str(Path(__file__).resolve().parents[2]/"examples/randomized_validation.py"))


class RandomizedValidationTests(unittest.TestCase):
    def test_fixture_replay_and_matched_graph(self):
        a,b,values,hours,target=EX["fixture"](2026121201,0)
        self.assertEqual((a,b,values,hours,target),EX["fixture"](2026121201,0))
        self.assertEqual(a["graph"]["roots"],b["graph"]["roots"])
        self.assertEqual(a["graph"].get("reductions"),b["graph"].get("reductions"))
        self.assertEqual(a["settlement"],b["settlement"])
        for x,y in zip(a["graph"]["components"],b["graph"]["components"]):
            self.assertEqual(x["id"],y["id"])
            self.assertTrue(set(x["roots"])<=set(y["roots"]))
            if x["id"].startswith("s"):
                self.assertEqual(x,y)

    def test_small_replay_and_accounting(self):
        a=EX["run"](seeds=(2026121201,),trials=2)
        self.assertEqual(a,EX["run"](seeds=(2026121201,),trials=2))
        self.assertEqual(a["assessment_cells"],32)
        self.assertEqual(a["comparison_counts"],{"shared_incidence":16,"earlier_confirmation":16,"nested_adversaries":24})

    def test_strict_and_equal_controls(self):
        self.assertEqual(EX["no_better"]((2,1,10),(1,2,20)),[1,1,1])
        self.assertEqual(EX["no_better"]((1,2,20),(1,2,20)),[0,0,0])

    def test_injected_monotonicity_counterexamples(self):
        for bad in ((3,1,10),(2,0,10),(2,1,9)):
            with self.subTest(bad=bad),self.assertRaises(AssertionError):
                EX["no_better"]((2,1,10),bad)
