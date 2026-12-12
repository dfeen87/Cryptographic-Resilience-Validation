"""Phase 8F.3 independent exhaustive oracle and injected counterexamples."""
from copy import deepcopy
from pathlib import Path
from runpy import run_path
import unittest
from crv.migration import MigrationReportingEngine

EX=run_path(str(Path(__file__).resolve().parents[2]/"examples/reference_validation.py"))
R=run_path(str(Path(__file__).resolve().parents[2]/"examples/randomized_validation.py"))
S=run_path(str(Path(__file__).resolve().parents[2]/"examples/migration_sensitivity.py"))


class ReferenceValidationTests(unittest.TestCase):
    def test_registered_subset_and_metamorphisms(self):
        d=EX["run"](seeds=(R["SEEDS"][0],),trials=1,include_controls=False)
        self.assertEqual(d["randomized_reference_cells"],16)
        self.assertEqual(d["metamorphic_checks"],3)
        self.assertEqual(d["counterexamples"],0)
        self.assertEqual(d,EX["run"](seeds=(R["SEEDS"][0],),trials=1,include_controls=False))

    def test_rotation_reference(self):
        s=S["rotation_study"]()
        model=s["strategies"][0]["specification"]
        expected={"static-one":200,"persistent-one":200,"mobile-one":400,"mobile-frozen":200,
                  "remediated-one":400,"persistent-two":300,"restricted-a":100}
        for scenario in s["scenarios"]:
            with self.subTest(scenario=scenario["id"]):
                r=EX["reference"](model,scenario["trajectory"])
                self.assertEqual(r["objectives"][2],expected[scenario["id"]])

    def test_independent_scenario_frontiers(self):
        self.assertEqual(EX["study_reference"](S["budget_study"]())["cells"],18)
        self.assertEqual(EX["study_reference"](S["rotation_study"]())["cells"],14)

    def test_injected_objective_and_witness_failures(self):
        s=S["rotation_study"]()
        m=s["strategies"][0]["specification"]
        t=S["trajectory"]("static",1)
        report=MigrationReportingEngine().assess(m,t).to_dict()
        bad=deepcopy(report)
        bad["assessment"]["migration"]["J3"]["value"]+=1
        with self.assertRaises(EX["Counterexample"]) as err:
            EX["compare_cell"](m,t,"injected-objective",bad)
        self.assertEqual(err.exception.detail["reason"],"objective_mismatch")
        bad=deepcopy(report)
        bad["assessment"]["migration"]["J3"]["witness"]=[[] for _ in m["stages"]]
        with self.assertRaises(EX["Counterexample"]) as err:
            EX["compare_cell"](m,t,"injected-witness",bad)
        self.assertEqual(err.exception.detail["reason"],"witness_objective_mismatch")

    def test_empty_and_infinite(self):
        m=S["rotation_study"]()["strategies"][0]["specification"]
        self.assertIsNone(EX["compare_cell"](m,S["trajectory"]("static",1,static_failure_sets=[]),"empty")[0])
        m["assets"]=[]
        self.assertEqual(EX["compare_cell"](m,S["trajectory"]("static",0),"infinite")[0],(float("inf"),0,0))
