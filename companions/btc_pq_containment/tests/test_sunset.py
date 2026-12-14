"""Unit tests for Module 3 (sunset.py): Theorem 8 minimax & Proposition M7 sizing."""
from __future__ import annotations

import unittest

from btc_pq_containment.sunset import (
    certify_m7_below_minimum_infeasible,
    run_sunset_analysis,
    simulate_alert_counting_policies,
    solve_proposition_m7,
    solve_theorem8,
    verify_clean_start_cycle,
    verify_theorem8_belief_dp,
)


class TestTheorem8AndPropM7(unittest.TestCase):
    def test_preprint_table1_values_and_silent_threat_cliff(self) -> None:
        """Reproduce Table 1 (p. 16): k=4, A=6, phi=0 at N=16 and N=100."""
        n16_opts = [solve_theorem8(16, 4, 6, mu, 0).opt for mu in range(4)]
        self.assertEqual(n16_opts, [1, 2, 3, 5])

        n100_opts = [solve_theorem8(100, 4, 6, mu, 0).opt for mu in range(4)]
        self.assertEqual(n100_opts, [1, 2, 3, 33])

        # Verify silent-threat boundary branch explicitly at mu >= k - 1.
        cliff = solve_theorem8(100, 4, 6, 3, 0)
        self.assertEqual(cliff.branch, "SILENT_THREAT_COLLAPSE")
        self.assertEqual(cliff.opt, cliff.c_static)
        # Adding phi=1 in reactive branch raises J by 1 at mu=2: 1 + floor(3/1) = 4.
        self.assertEqual(solve_theorem8(100, 4, 6, 2, 1).opt, 4)

    def test_theorem8_boundary_and_crossover_cases(self) -> None:
        self.assertEqual(solve_theorem8(0, 4, 6, 0, 0).opt, 0)
        self.assertIsNone(solve_theorem8(5, 1, 1, 0, 0).opt)
        self.assertEqual(solve_theorem8(5, 1, 0, 0, 0).opt, 0)
        self.assertEqual(solve_theorem8(20, 4, 3, 0, 0).opt, 0)  # A < k
        self.assertEqual(solve_theorem8(10, 4, 15, 0, 0).opt, 3)  # A >= N -> C_static

        # Crossover: k=4, A=8, mu=1, phi=0 -> r=2, J=1+(8+0-4)//2=3.
        # C_static >= 3 iff N >= (4-1)*3 + 1 = 10; strict savings J < C_static iff N >= 13.
        r_at_9 = solve_theorem8(9, 4, 8, 1, 0)
        r_at_10 = solve_theorem8(10, 4, 8, 1, 0)
        r_at_13 = solve_theorem8(13, 4, 8, 1, 0)
        self.assertEqual((r_at_9.c_static, r_at_9.J, r_at_9.opt), (2, 3, 2))
        self.assertFalse(r_at_9.reactive_strictly_better)
        self.assertEqual((r_at_10.c_static, r_at_10.J, r_at_10.opt), (3, 3, 3))
        self.assertFalse(r_at_10.reactive_strictly_better)
        self.assertEqual((r_at_13.c_static, r_at_13.J, r_at_13.opt), (4, 3, 3))
        self.assertTrue(r_at_13.reactive_strictly_better)

    def test_belief_dp_agrees_with_closed_form(self) -> None:
        """Exhaustive small-horizon causal DP verification against Theorem 8."""
        for N in (2, 4, 6, 8, 9):
            for k in (2, 3, 4):
                for A in (0, k - 1, k, k + 2, N):
                    for mu in range(0, k + 1):
                        for phi in (0, 1):
                            closed = solve_theorem8(N, k, A, mu, phi).opt
                            dp_val = verify_theorem8_belief_dp(N, k, A, mu, phi)
                            self.assertEqual(
                                dp_val,
                                closed,
                                msg=f"Mismatch at N={N}, k={k}, A={A}, mu={mu}, phi={phi}",
                            )

    def test_prior_alert_guard_witness(self) -> None:
        """Section 8 p. 16: k=A=4, mu=1, phi=0, N=5 unguarded overpays (2 > 1)."""
        guard = simulate_alert_counting_policies(N=5, k=4, A=4, mu=1, phi=0)
        self.assertEqual(guard["theorem8_opt"], 1)
        self.assertEqual(guard["guarded_cost"], 1)
        self.assertEqual(guard["unguarded_cost"], 2)
        self.assertTrue(guard["unguarded_overpays"])

    def test_proposition_m7_table_a2_and_exact_minimality(self) -> None:
        """Verify 4d+8 vs 6d+8 formulas, cycle equality, and n-1 infeasibility."""
        expected = {
            1: (12, 3, 14, 4, 2),
            2: (16, 4, 20, 6, 4),
            3: (20, 5, 26, 8, 6),
            4: (24, 6, 32, 10, 8),
        }
        for d, (n_rev, q_rev, n_ov, q_ov, prem) in expected.items():
            res = solve_proposition_m7(d)
            self.assertEqual((res.n_rev, res.q_rev), (n_rev, q_rev))
            self.assertEqual((res.n_ov, res.q_ov), (n_ov, q_ov))
            self.assertEqual(res.overlap_premium_lanes, prem)
            self.assertTrue(res.rev_cycle_verified)
            self.assertTrue(res.ov_cycle_verified)
            self.assertEqual(res.rev_max_service_slack, 0)
            self.assertEqual(res.ov_max_service_slack, 0)

        # Verify Section 7.1 alternative d=1 witnesses also survive:
        # (n=12, q=4, rev batches [4,4,4]) and (n=14, q=5, ov batches [5,5,4]).
        ok_12, _ = verify_clean_start_cycle(12, 4, 1, False, [4, 4, 4])
        ok_14, _ = verify_clean_start_cycle(14, 5, 1, True, [5, 5, 4])
        self.assertTrue(ok_12)
        self.assertTrue(ok_14)

        # Verify exact Proposition M3 infeasibility at n - 1 for d = 1 and d = 2.
        for d in (1, 2):
            cert_rev = certify_m7_below_minimum_infeasible(4 * d + 7, d=d, overlap=False)
            cert_ov = certify_m7_below_minimum_infeasible(6 * d + 7, d=d, overlap=True)
            self.assertTrue(cert_rev["all_thresholds_infeasible"])
            self.assertTrue(cert_ov["all_thresholds_infeasible"])

    def test_full_sunset_module_payload(self) -> None:
        out = run_sunset_analysis()
        for row in out["theorem8"]["belief_dp_verification"]:
            self.assertEqual(row["closed_form_opt"], row["belief_dp_opt"])
        self.assertFalse(out["metadata"]["establishes_deployment_assurance"])


if __name__ == "__main__":
    unittest.main()
