"""Unit tests for Module 2 (rollback.py): Theorem 4 and SHRINCS rollback vs stateless."""
from __future__ import annotations

from fractions import Fraction
import unittest

from btc_pq_containment.rollback import (
    SHRINCS_STATELESS_FALLBACK_BYTES,
    evaluate_shrincs_rollback_vs_stateless,
    shrincs_stateful_tx_bytes,
    solve_theorem4,
)


class TestTheorem4Rollback(unittest.TestCase):
    def test_preprint_section5_diagnostic_example(self) -> None:
        """Exact Section 5 p. 7 check: q=3, g(1)=1, d=2, w=(1,4,1,9) -> OPT=5 (not 2)."""
        res = solve_theorem4(q=3, g_b=1, d=2, weights=(1, 4, 1, 9))
        self.assertEqual(res.r, 1)
        self.assertEqual(res.h, 2)
        self.assertEqual(res.optimal_exposure, Fraction(5))
        self.assertEqual(res.naive_all_positions_sum, Fraction(2))
        self.assertEqual(res.attaining_schedule, (0, 0, 0, 1))
        self.assertEqual(res.simulated_exposure, Fraction(5))
        self.assertFalse(res.hard_containment_feasible)

    def test_boundary_cases_r_zero_and_n_le_dr(self) -> None:
        # r = 0 exposes every position
        res_r0 = solve_theorem4(q=2, g_b=1, d=3, weights=(5, 7, 11))
        self.assertEqual(res_r0.r, 0)
        self.assertEqual(res_r0.h, 3)
        self.assertEqual(res_r0.optimal_exposure, Fraction(23))
        self.assertFalse(res_r0.hard_containment_feasible)

        # N <= r: single version suffices, zero exposure
        res_small = solve_theorem4(q=5, g_b=1, d=1, weights=(10, 20, 30))
        self.assertEqual(res_small.r, 3)
        self.assertEqual(res_small.h, 0)
        self.assertEqual(res_small.optimal_exposure, Fraction(0))
        self.assertTrue(res_small.hard_containment_feasible)

        # N == d * r: exact capacity across d versions, zero exposure
        res_exact = solve_theorem4(q=3, g_b=0, d=3, weights=(1, 2, 3, 4, 5, 6))
        self.assertEqual(res_exact.r, 2)
        self.assertEqual(res_exact.h, 0)
        self.assertEqual(res_exact.optimal_exposure, Fraction(0))
        self.assertEqual(res_exact.simulated_exposed_count, 0)

    def test_shrincs_rollback_vs_stateless(self) -> None:
        out = evaluate_shrincs_rollback_vs_stateless()
        sf = out["shrincs_stateful_rollback"]
        sl = out["shrincs_stateless_fallback"]

        # N=8, d=4, r=1 -> h=4; suffix weights[1:] = (10, 0.5, 12, 4, 1, 15, 3)
        # 4 smallest in suffix: 0.5 + 1 + 3 + 4 = 8.5 BTC (naive all-positions: 0.5+1+2.5+3 = 7.0)
        self.assertEqual(sf["h"], 4)
        self.assertEqual(sf["optimal_exposure"]["decimal"], "8.5")
        self.assertEqual(sf["naive_all_positions_sum"]["decimal"], "7")

        # Stateless fallback achieves h = 0 and 0 BTC version-reuse exposure.
        self.assertEqual(sl["h"], 0)
        self.assertEqual(sl["optimal_exposure"]["decimal"], "0")
        expected_sf_bytes = sum(shrincs_stateful_tx_bytes(i) for i in range(8))
        self.assertEqual(expected_sf_bytes, 4384)
        self.assertEqual(sf["stateful_total_witness_bytes"], expected_sf_bytes)
        self.assertEqual(sl["stateless_total_witness_bytes"], 8 * SHRINCS_STATELESS_FALLBACK_BYTES)
        self.assertEqual(sl["byte_overhead_ratio"]["decimal"], "10.5420")
        self.assertIn("external non-rewinding", sl["table2_reverse_watermark_requirement"])
        self.assertFalse(out["metadata"]["establishes_quantum_resistance"])


if __name__ == "__main__":
    unittest.main()
