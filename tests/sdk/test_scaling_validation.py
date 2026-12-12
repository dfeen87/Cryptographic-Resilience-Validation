"""Public resource limits, closed-form scaling and deterministic replay."""
from pathlib import Path
from runpy import run_path
import unittest

EX=run_path(str(Path(__file__).resolve().parents[2]/"examples/scaling_validation.py"))

class ScalingValidationTests(unittest.TestCase):
    def test_structural_exact_and_bounded(self):
        for n in (4,8,12,24):
            row=EX["structure_case"](n)
            self.assertLessEqual(row["lower"],n)
            self.assertEqual(row["upper"],n)
            self.assertEqual(row["settlement_cut"],1)

    def test_closed_form_migration(self):
        self.assertEqual(EX["migration_case"](4,4,0)["objectives"],[4,0,0])
        self.assertEqual(EX["migration_case"](8,8,2)["objectives"],[6,7,700])

    def test_actual_resource_limits(self):
        self.assertEqual(set(EX["resource_controls"]().values()),{"resource_limit_rejected"})

    def test_registered_determinism(self):
        a=EX["run"]()
        self.assertEqual(a,EX["run"]())
        self.assertEqual((len(a["structure"]),len(a["migration"])),(6,19))
