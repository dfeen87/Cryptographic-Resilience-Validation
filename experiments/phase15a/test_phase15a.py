"""Unit tests and adversarial boundary checks for Phase 15A verification suite."""
from fractions import Fraction
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from common import (
    edmonds_matroid_intersection,
    gf_rank,
    is_transversal_independent,
    is_truncated_transversal_independent,
    transversal_rank,
)
from fixtures import EXTRACTED_RAW_RECORDS
from verify_campaigns_a_d import (
    brute_force_d_R,
    prop_a_analytic,
    prop_c_source_fiber_exact,
    theorem_13b_quotient_solver,
    thm1_forward_reference,
    thm1_hall_cost,
    u1a_flag_criterion,
    u1a_forward_fiber_exact,
)
from verify_campaigns_e_h import (
    direct_cyclic_witness_check,
    exact_cond_entropy,
    exact_map_pguess,
    exact_reactive_minimax,
    pareto_arbitrary_one_step,
    reproduce_capped_bfs_ghost_edge_defect,
    theorem_13f_feasible,
    theorem_13g_formula,
    theorem_8_selective_dp,
    thm13i_decoupled_dp,
    thm13i_sync_dp,
    thm13j_brute_force,
    thm13j_reuse_dp,
)
from verify_conjectures import (
    exact_d_step_arbitrary_pareto,
    verify_adversary_forcing_bound,
    verify_d_step_witness_bipartite,
    verify_greedy_dominance_exhaustive,
)


class Phase15AAdversarialTests(unittest.TestCase):
    def test_truncated_matroid_bm0_and_non_nested_violation(self):
        # B_m = 0 boundary: every singleton is a circuit (<= B_m + 1)
        win = [[0], [0, 1], []]
        caps = [1, 1]
        self.assertTrue(is_truncated_transversal_independent(win, caps, 0, []))
        self.assertFalse(is_truncated_transversal_independent(win, caps, 0, [0]))
        self.assertFalse(is_truncated_transversal_independent(win, caps, 0, [2]))
        # Non-nested cap violation
        I, J = {1}, {0, 2}
        self.assertEqual(len(I), 1)
        self.assertEqual(len(J), 2)
        for e in J - I:
            cand = I | {e}
            self.assertTrue(len(cand & {0, 1}) > 1 or len(cand & {1, 2}) > 1)

    def test_u1a_stored_witnesses_and_ms_example(self):
        for w in EXTRACTED_RAW_RECORDS["campaign_a_records"]["u1a_false_positive_witnesses"]:
            self.assertFalse(u1a_flag_criterion(w["rows"], 2, w["windows"], w["capacities"], w["TB"], w["route_pairs"]))
            self.assertFalse(u1a_forward_fiber_exact(w["rows"], 2, w["windows"], w["capacities"], w["TB"], w["route_pairs"]))
        ms_rows = [[1, 1], [1, 0], [0, 1]]
        ms_win = [[], [0], [1]]
        self.assertFalse(u1a_flag_criterion(ms_rows, 2, ms_win, [1, 1], [], [(0, 0), (1, 1)]))

    def test_thm13b_edmonds_certificate_and_edge_cases(self):
        rows = [[0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0], [0, 0, 1]]
        win = [[], [0], [0], [], [1]]
        for S in ([], [0], [3], [0, 3], [0, 3, 4]):
            d_q, _, lb, ub = theorem_13b_quotient_solver(rows, 7, win, [1, 1], S, verify_minmax_cert=True)
            d_b = brute_force_d_R(rows, 7, win, [1, 1], S)
            self.assertEqual(d_q, d_b)
            self.assertLessEqual(lb, d_q)
            self.assertLessEqual(d_q, ub)

    def test_prop_a_regime4_parity(self):
        # Verify Regime 4 interval existence matches G + 2H + 3P < n even when n+G+P is even vs odd
        for n in range(1, 15):
            for G in range(0, n):
                for H in range(G, n):
                    for P in range(0, 4):
                        res = prop_a_analytic(n, 1, 1, P, G, H, H)
                        self.assertEqual(4 in res, G + 2 * H + 3 * P < n)

    def test_page38_decoupled_q4_vs_q6_typo(self):
        dp = [[1, 1, 100], [10, 10, 10]]
        self.assertIsNone(thm13i_sync_dp(dp, 1, 4, [1] * 5))
        self.assertIsNone(thm13i_decoupled_dp(dp, 4, [1] * 5))
        self.assertEqual(thm13i_sync_dp(dp, 1, 6, [1] * 5), 66)
        self.assertEqual(thm13i_decoupled_dp(dp, 6, [1] * 5), 56)

    def test_thm13j_zero_load_step(self):
        weights = [10, 10, 10, 10]
        loads = [2, 2, 0, 2]
        self.assertEqual(thm13j_reuse_dp(weights, loads, 2, 3), thm13j_brute_force(weights, loads, 2, 3))

    def test_greedy_dominance_and_d2_ablation(self):
        res = verify_greedy_dominance_exhaustive(n=5, cap_k=4)
        self.assertEqual(res["discrepancies"], 0)
        self.assertTrue(res["d2_greedy_failure_verified"])

    def test_reactive_intermediate_horizons(self):
        # Test specifically N = (k-1)J + 1 < kJ
        # k=4, mu=1 => r=2; A=6, phi=0 => J = 1 + (6+0-4)//2 = 2; (k-1)J+1 = 7 < kJ = 8
        self.assertEqual(exact_reactive_minimax(7, 4, 6, 1, 0), 2)
        self.assertTrue(verify_adversary_forcing_bound(7, 4, 6, 1, 0))
        # k=5, mu=2 => r=2; A=7, phi=1 => J = 1 + (7+1-5)//2 = 2; (k-1)J+1 = 9 < 10
        self.assertEqual(exact_reactive_minimax(9, 5, 7, 2, 1), 2)
        self.assertTrue(verify_adversary_forcing_bound(9, 5, 7, 2, 1))

    def test_multistep_d2_witnesses(self):
        self.assertTrue(verify_d_step_witness_bipartite(16, 4, 2, False, 3, [], [8, 0], steps=60))
        self.assertTrue(verify_d_step_witness_bipartite(20, 6, 2, True, 3, [9, 1, 9], [1, 9], steps=60))
        self.assertTrue(verify_d_step_witness_bipartite(20, 5, 3, False, 3, [8, 1, 1], [8, 1, 1], steps=60))
        # Check R < d impossibility for d=2 revoc: n=15, q=3 => R=1 < 2
        self.assertIsNone(exact_d_step_arbitrary_pareto(15, 3, 2, False, 3))
        # Check R < 2d impossibility for d=2 overlap: n=19, q=5 => R=3 < 4
        self.assertIsNone(exact_d_step_arbitrary_pareto(19, 5, 2, True, 3))

    def test_campaign_e_ghost_edge_defect(self):
        d = reproduce_capped_bfs_ghost_edge_defect(29, 18, True, regime=4, max_states=400)
        self.assertTrue(d["truncated"])
        self.assertTrue(d["buggy_reports_feasible"])
        self.assertFalse(d["corrected_reports_feasible"])

    def test_campaign_h_mixture_and_submodularity(self):
        import math
        sub_cex = {v: Fraction(1, 4) for v in ((0, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0))}
        self.assertEqual(exact_map_pguess(sub_cex, [0], []), Fraction(3, 4))
        self.assertEqual(exact_map_pguess(sub_cex, [0, 1], []), Fraction(1, 2))
        self.assertAlmostEqual(exact_cond_entropy(sub_cex, [0], [1]), 0.75 * (math.log2(3) - 2.0 / 3.0), places=9)

    def test_lean4_audit_if_available(self):
        repo_root = HERE.parent.parent
        candidates = [
            repo_root / ".lean-4.19.0" / "lean-4.19.0-darwin_aarch64" / "bin" / "lean",
            repo_root.parent / ".lean-4.19.0" / "lean-4.19.0-darwin_aarch64" / "bin" / "lean",
        ]
        lean_bin = next((str(p) for p in candidates if p.exists()), None) or shutil.which("lean")
        if not lean_bin:
            self.skipTest("lean binary not installed")
        lean_file = repo_root / "verification" / "phase15a" / "QualificationProofs.lean"
        audit_py = repo_root / "verification" / "phase15a" / "audit.py"
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            res = subprocess.run(
                [lean_bin, "-o", str(tmpdir / "QualificationProofs.olean"), str(lean_file)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res.returncode, 0, msg=res.stderr or res.stdout)
            log_file = tmpdir / "lean.log"
            log_file.write_text(res.stdout + res.stderr, encoding="utf-8")
            aud = subprocess.run([sys.executable, "-I", str(audit_py), str(lean_file), str(log_file)],
                                 capture_output=True, text=True, check=False)
            self.assertEqual(aud.returncode, 0, msg=aud.stderr or aud.stdout)
            self.assertIn("PASS: 27 theorems verified", aud.stdout)

    def test_z3_smt_obligations_if_available(self):
        repo_root = HERE.parent.parent
        z3_bin = shutil.which("z3") or ("/opt/homebrew/bin/z3" if Path("/opt/homebrew/bin/z3").exists() else None)
        if not z3_bin:
            self.skipTest("z3 binary not installed")
        smt_file = repo_root / "verification" / "phase15a" / "phase15a_obligations.smt2"
        res = subprocess.run([z3_bin, "-smt2", str(smt_file)], capture_output=True, text=True, check=False)
        self.assertEqual(res.returncode, 0, msg=res.stderr or res.stdout)
        verdicts = [ln.strip() for ln in res.stdout.splitlines() if ln.strip() in ("sat", "unsat")]
        expected = [
            "unsat", "unsat", "sat", "unsat", "unsat",
            "unsat", "unsat", "sat", "unsat", "unsat",
            "unsat", "sat", "unsat",
        ]
        self.assertEqual(verdicts, expected)


if __name__ == "__main__":
    unittest.main()
