#!/usr/bin/env python3
"""Mandatory formal-model regression: no silent skip when Z3 is missing."""
import pathlib
import shutil
import subprocess
import unittest

MODEL = pathlib.Path(__file__).resolve().parent / "verification" / "phase7_appendix_cd_prospective_v4.smt2"
EXPECTED = ["unsat", "unsat", "sat", "sat", "unsat", "sat", "sat", "unsat", "unsat", "sat", "sat", "sat"]

PHASE7A_MODEL = MODEL.with_name("phase7a_transition_obligations.smt2")
PHASE7A_EXPECTED = {
    "release-state-safety": "unsat",
    "release-reachable-with-residual-l1-exposure": "sat",
    "release-epoch-mutation": "sat",
    "release-revocation-state-mutation": "sat",
    "wallet-release-cannot-clear-l1": "unsat",
    "commit-matching-durable-acks": "unsat",
    "commit-reachable": "sat",
    "commit-binding-mutation": "sat",
    "restore-monotonic-and-digest": "unsat",
    "restore-forward-reachable": "sat",
    "restore-history-mutation": "sat",
    "bounded-d1-weakest-path": "unsat",
    "bounded-d1-equivalence": "unsat",
    "bounded-d1-nonvacuity": "sat",
    "bounded-d1-omitted-path-mutation": "sat",
    "modeled-restart-preserves-lock": "unsat",
    "restart-durability-mutation": "sat",
}


def run_z3(model):
    z3 = shutil.which("z3")
    if z3 is None:
        raise RuntimeError("Install Z3; formal verification must not be silently skipped")
    proc = subprocess.run([z3, "-smt2", str(model)], capture_output=True, text=True, check=True, timeout=60)
    if proc.stderr.strip():
        raise RuntimeError(proc.stderr)
    return proc.stdout.splitlines()


class TestFormalVerification(unittest.TestCase):
    def test_expected_queries(self):
        self.assertEqual(run_z3(MODEL), EXPECTED)

    def test_phase7a_obligations_and_mutations(self):
        expected = [item for pair in PHASE7A_EXPECTED.items() for item in pair]
        self.assertEqual(run_z3(PHASE7A_MODEL), expected)

if __name__ == "__main__":
    unittest.main()
