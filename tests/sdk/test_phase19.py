"""Unit tests for Phase 19 Track A stdlib Appendix A checks and replay."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[2]
PHASE19_DIR = ROOT / "experiments" / "phase19"


class Phase19TrackATests(unittest.TestCase):
    def test_appendix_checks_deterministic_and_byte_exact(self) -> None:
        script = PHASE19_DIR / "phase19_appendix_checks.py"
        expected_path = PHASE19_DIR / "phase19_appendix_evidence.json"
        expected_bytes = expected_path.read_bytes()

        with TemporaryDirectory(prefix="crv-test-p19-") as tmp:
            out1 = Path(tmp) / "a.json"
            out2 = Path(tmp) / "b.json"
            subprocess.run(
                [sys.executable, "-I", str(script), "--out", str(out1)],
                check=True,
                capture_output=True,
                text=True,
                timeout=60,
            )
            subprocess.run(
                [sys.executable, "-I", str(script), "--out", str(out2)],
                check=True,
                capture_output=True,
                text=True,
                timeout=60,
            )
            b1 = out1.read_bytes()
            b2 = out2.read_bytes()
            self.assertEqual(b1, b2)
            self.assertEqual(sha256(b1).hexdigest(), sha256(expected_bytes).hexdigest())

    def test_appendix_evidence_table19_counts(self) -> None:
        data = json.loads((PHASE19_DIR / "phase19_appendix_evidence.json").read_text(encoding="utf-8"))
        checks = data["checks"]
        c1 = checks["1_unit_deadline_profiles_exhaustive"]
        self.assertEqual(c1["total_profiles"], 81)
        self.assertEqual(c1["three_way_agreements"], 81)
        self.assertEqual(c1["feasible"], 27)
        self.assertEqual(c1["infeasible"], 54)

        self.assertEqual(checks["2_weighted_interval_cuts_theorem_a9"]["instances"], 500)
        self.assertEqual(checks["2_weighted_interval_cuts_theorem_a9"]["mismatches"], 0)
        self.assertEqual(checks["3_unit_release_windows"]["instances"], 500)
        self.assertEqual(checks["3_unit_release_windows"]["three_way_mismatches"], 0)

        c4 = checks["4_weight_slack_sufficiency_theorem_a10"]
        self.assertEqual(c4["candidates"], 500)
        self.assertEqual(c4["premise_satisfying_clipped"], 164)
        self.assertEqual(c4["premise_satisfying_unclipped"], 137)
        self.assertEqual(c4["edf_asc_violations"], 0)
        self.assertEqual(c4["edf_desc_violations"], 0)

        c5 = checks["5_indivisibility_edf_and_empty_window"]
        self.assertTrue(c5["CE1_integrality_gap"]["divisible_feasible"])
        self.assertFalse(c5["CE1_integrality_gap"]["indivisible_feasible"])
        self.assertEqual(c5["CE1_integrality_gap"]["indivisible_max_claims"], 2)
        self.assertEqual(c5["CE2_simultaneous_edf_failure"]["edf_asc_completed"], 5)
        self.assertEqual(c5["CE2_simultaneous_edf_failure"]["edf_desc_completed"], 5)
        self.assertEqual(
            c5["CE2_simultaneous_edf_failure"]["exhaustive_feasible_schedules"],
            [[3, 1, 2, 1, 2, 2], [3, 2, 2, 1, 1, 2]],
        )
        self.assertTrue(c5["empty_effective_window"]["rejected_as_infeasible"])

        c6 = checks["6_exact_rational_witnesses"]
        self.assertEqual(c6["theorem_a5_counterexamples"]["case1_uniform_pair"]["C_val_wc"], "1/2")
        self.assertEqual(c6["theorem_a5_counterexamples"]["case2_gateway_flaw"]["C_val_wc"], "3/10")
        self.assertEqual(c6["theorem_a7_triangle_overlap"]["tau_star"], "3/2")
        self.assertEqual(c6["theorem_a7_triangle_overlap"]["nu_star"], "3/2")
        self.assertEqual(c6["theorem_a7_triangle_overlap"]["deterministic_max"], "0")
        self.assertEqual(c6["prop_a8_partial_distinguishability"]["TV_bound"], "7/10")
        self.assertEqual(c6["prop_a8_partial_distinguishability"]["exact_minimax"], "2/3")
        self.assertFalse(c6["prop_a11_static_vs_scenario_wise"]["coordinatewise_min_feasible"])
        self.assertEqual(c6["section_a10_exact_rationals"]["shared_root_cvar"]["value"], "3/10")
        self.assertEqual(c6["section_a10_exact_rationals"]["triangular_jitter_mixture"]["value"], "53/450")

    def test_replay_script_runs_cleanly_from_root(self) -> None:
        res = subprocess.run(
            [sys.executable, "-I", str(PHASE19_DIR / "replay.py")],
            cwd=str(ROOT),
            check=True,
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertIn("Track A (stdlib): Table 19 checks reproduced byte-exact", res.stdout)


if __name__ == "__main__":
    unittest.main()
