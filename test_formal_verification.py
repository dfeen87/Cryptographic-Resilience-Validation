#!/usr/bin/env python3
"""Mandatory formal-model regression: no silent skip when Z3 is missing."""
import pathlib
import shutil
import subprocess
import unittest

MODEL = pathlib.Path(__file__).resolve().parent / "verification" / "phase7_appendix_cd_prospective_v4.smt2"
EXPECTED = ["unsat", "unsat", "sat", "sat", "unsat", "sat", "sat", "unsat", "unsat", "sat", "sat", "sat"]

class TestFormalVerification(unittest.TestCase):
    def test_expected_queries(self):
        z3 = shutil.which("z3")
        self.assertIsNotNone(z3, "Install Z3; formal verification must not be silently skipped")
        proc = subprocess.run([z3, "-smt2", str(MODEL)], capture_output=True, text=True, check=True, timeout=60)
        self.assertEqual(proc.stderr.strip(), "")
        self.assertEqual(proc.stdout.split(), EXPECTED)

if __name__ == "__main__":
    unittest.main()
