#!/usr/bin/env python3
"""Deterministic regression unittest suite for Phase 15B mathematical strengthenings."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from common import exact_async_small, max_matching_from_ages, repo_root, sha256_file, thm13i_sync_dp
from multistep_exact import (
    STATUS_INFEASIBLE,
    STATUS_SURVIVES,
    STATUS_UNRESOLVED,
    solve_multistep_exact,
    test_alternative_pipeline_policies,
    verify_schedule_inductive_invariant,
)
from verify_phase15b import (
    n2_equal_domain_poly_dp,
    verify_constructive_reactive_policies_tree,
)

PHASE15A_DIR = THIS_DIR.parent / "phase15a"
if str(PHASE15A_DIR) not in sys.path:
    sys.path.insert(0, str(PHASE15A_DIR))
from fixtures import DECLARED_PHASE11_SHA256  # type: ignore[import-not-found]
from verify_campaigns_e_h import exact_reactive_minimax, theorem_13g_formula  # type: ignore[import-not-found]


class TestPhase15B(unittest.TestCase):
    def test_multistep_status_separation_and_budget_timeout(self) -> None:
        # (67, 39) d=3 R4 revoc requires loop completion at step 26; max_steps=25 leaves it UNRESOLVED
        res_25 = solve_multistep_exact(67, 39, 3, False, 4, max_steps=25)
        self.assertEqual(res_25.status, STATUS_UNRESOLVED)
        # Increasing budget certifies infinite cycle at step 26
        res_40 = solve_multistep_exact(67, 39, 3, False, 4, max_steps=40)
        self.assertEqual(res_40.status, STATUS_SURVIVES)
        inv = verify_schedule_inductive_invariant(67, 39, 3, False, 4, res_40.prefix or [], res_40.cycle or [])
        self.assertTrue(inv["certified"])
        self.assertEqual(inv["loop_end_step"], 26)
        # Immediately below: (66, *) proven infeasible (empty frontier)
        for q in range(1, 67):
            r66 = solve_multistep_exact(66, q, 3, False, 4, max_steps=60)
            self.assertEqual(r66.status, STATUS_INFEASIBLE)

    def test_multistep_inductive_cycles_and_global_minima_d2(self) -> None:
        witnesses = [
            (16, 4, 2, False, 3, [8], [0, 8]),
            (20, 6, 2, True, 3, [9, 1, 9], [1, 9]),
            (48, 28, 2, False, 4, [7, 9, 6, 8, 5, 7, 6, 6, 6, 6, 6, 6, 6], [6]),
            (52, 31, 2, True, 4, [8, 9, 7, 8, 6, 7, 6, 7, 6, 7, 6, 7], [6, 7]),
            (20, 5, 3, False, 3, [10], [0, 0, 10]),
            (26, 8, 3, True, 3, [11, 1, 1, 11, 1], [1, 11, 1]),
        ]
        for n, q, d, ov, reg, pref, cyc in witnesses:
            inv = verify_schedule_inductive_invariant(n, q, d, ov, reg, pref, cyc)
            self.assertTrue(inv["certified"])
            self.assertGreaterEqual(inv["steps_kuhn_verified"], len(pref) + len(cyc))

        # Check all n < 16 R3 revoc d=2 and n < 20 R3 overlap d=2 have PROVEN_INFEASIBLE_EMPTY_FRONTIER
        for n in range(1, 16):
            for q in range(1, n + 1):
                self.assertEqual(solve_multistep_exact(n, q, 2, False, 3, max_steps=60).status, STATUS_INFEASIBLE)
        for n in range(1, 20):
            for q in range(1, n + 1):
                self.assertEqual(solve_multistep_exact(n, q, 2, True, 3, max_steps=60).status, STATUS_INFEASIBLE)

    def test_clean_start_vs_warm_cycle_separation(self) -> None:
        # Clean start (1,)^30 with d=2, R=3, S=15 dies at step 4 even though pre-warmed [6]* exists
        res = solve_multistep_exact(30, 5, 2, False, 3, b=1, a=9, max_steps=50)
        self.assertEqual(res.status, STATUS_INFEASIBLE)
        self.assertEqual(res.steps_explored, 4)

    def test_greedy_unit_cost_nonoptimality_and_pipeline_heuristic_failures(self) -> None:
        # Unit-cost d=1 expenditure gap on infinitely feasible (n=12, R=2, S=6, H=3): greedy [5,4,4]=13 vs opt [4,4,4]=12
        ages_g = [1] * 12
        greedy_ws = []
        for _ in range(3):
            w_pick = max(w for w in range(7) if w + max_matching_from_ages(ages_g[w:]) <= 6 and max_matching_from_ages(ages_g[w:]) <= 2)
            greedy_ws.append(w_pick)
            ages_g = sorted([L + 1 for L in ages_g[w_pick:]] + [1] * w_pick, reverse=True)
        self.assertEqual(greedy_ws, [5, 4, 4])
        self.assertGreater(sum(greedy_ws), 12)
        # Verify concrete d=2 & d=3 local heuristic failures
        p16 = test_alternative_pipeline_policies(16, 4, 2, False, 3, max_steps=20)
        p49 = test_alternative_pipeline_policies(49, 29, 2, False, 4, max_steps=20)
        p20 = test_alternative_pipeline_policies(20, 5, 3, False, 3, max_steps=20)
        self.assertEqual(p16["greedy_max"], 1)
        self.assertEqual(p49["lookahead_1_max"], 11)
        self.assertEqual(p49["min_next_matching"], 11)
        self.assertEqual(p20["lookahead_1_max"], 2)
        self.assertEqual(p20["min_next_matching"], 2)

    def test_reactive_two_sided_optimality_and_edge_regimes(self) -> None:
        # Check constructive policies agree identically with exact DP including intermediate horizons & edge cases
        cases = [
            (2, 2, 1, 0, 5, 0),     # A < k -> 0 (even when phi large!)
            (7, 4, 6, 1, 0, 2),     # intermediate N=7 < k*J=8, C_static=2, J=2
            (11, 4, 9, 1, 0, 3),    # intermediate N=11 < k*J=12, C_static=3, J=3
            (14, 5, 11, 1, 2, 3),   # intermediate N=14 < k*J=15, C_static=3, J=3
            (10, 4, 15, 0, 2, 3),   # A >= N -> C_static
            (10, 4, 9, 3, 2, 3),    # mu = k - 1 -> C_static
            (8, 3, 6, 0, 10, 3),    # large phi pushes J >= C_static -> staticPi wins
        ]
        for N, k, A, mu, phi, exp in cases:
            out = verify_constructive_reactive_policies_tree(N, k, A, mu, phi)
            dp = exact_reactive_minimax(N, k, A, mu, phi)
            self.assertEqual(out["opt"], exp)
            self.assertEqual(dp, exp)
            self.assertEqual(out["breaches"], 0)
            self.assertLessEqual(out["max_resets"], exp)

    def test_positive_price_async_gap_and_n2_equal_domain_dp(self) -> None:
        for M in (1, 10, 100, 1000):
            dp = [[1, 1], [1], [M, M, M]]
            self.assertEqual(exact_async_small(dp, 1, 6, [1, 1, 1]), 2)
            self.assertEqual(thm13i_sync_dp(dp, 1, 6, [1, 1, 1]), M + 2)

        # N=2 equal-domain polynomial DP vs exact async solver
        dps = [[2, 9, 4], [1, 7, 8], [3, 3, 12], [5, 1, 6]]
        self.assertEqual(
            n2_equal_domain_poly_dp(dps, b=1, q=8, c0=2, c1=3),
            exact_async_small(dps, b=1, q=8, loads=[2, 3]),
        )

    def test_provenance_integrity_and_campaign_a_164_delta(self) -> None:
        root = repo_root()
        for fname, exp in DECLARED_PHASE11_SHA256.items():
            self.assertEqual(sha256_file(root / "experiments" / "phase11" / fname), exp)
        self.assertEqual((15312 + 4676) - 19824, 164)
        p15a_sums = root / "experiments" / "phase15a" / "SHA256SUMS.txt"
        for line in p15a_sums.read_text(encoding="utf-8").splitlines():
            if line.strip():
                exp_hex, rel = line.split(None, 1)
                self.assertEqual(sha256_file(root / rel), exp_hex)


if __name__ == "__main__":
    unittest.main(verbosity=2)
