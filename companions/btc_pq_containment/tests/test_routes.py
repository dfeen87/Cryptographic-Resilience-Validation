"""Unit tests for Module 1 (routes.py): Bitcoin PQ proposals and Type 1/2 counterexample."""
from __future__ import annotations

from fractions import Fraction
import unittest

from btc_pq_containment.core import evaluate_exposure, rho
from btc_pq_containment.routes import (
    COHORT_EXPOSED_KEY,
    COHORT_HASH_HIDDEN,
    build_type1_overlay_counterexample_worlds,
    run_routes_analysis,
)


class TestBitcoinRoutes(unittest.TestCase):
    def setUp(self) -> None:
        self.res = run_routes_analysis(budget=0)
        self.by_id = {s["scenario_id"]: s for s in self.res["scenarios"]}

    def test_cohort_weights_sum_to_unity(self) -> None:
        self.assertEqual(COHORT_EXPOSED_KEY, Fraction(34, 100))
        self.assertEqual(COHORT_HASH_HIDDEN, Fraction(66, 100))
        self.assertEqual(COHORT_EXPOSED_KEY + COHORT_HASH_HIDDEN, Fraction(1, 1))

    def test_legacy_and_hash_hidden_routes(self) -> None:
        exp = self.by_id["legacy_exposed_key"]
        self.assertEqual(exp["rho_target"], 0)
        self.assertFalse(exp["exposure"]["contained"])
        self.assertEqual(exp["exposure"]["max_exposure"]["decimal"], "0.34")

        hh_rest = self.by_id["hash_hidden_at_rest"]
        self.assertEqual(hh_rest["rho_target"], 1)
        self.assertTrue(hh_rest["exposure"]["contained"])
        self.assertEqual(hh_rest["exposure"]["max_exposure"]["decimal"], "0")

        hh_mem = self.by_id["hash_hidden_mempool"]
        self.assertEqual(hh_mem["rho_target"], 0)
        self.assertFalse(hh_mem["exposure"]["contained"])
        self.assertEqual(hh_mem["exposure"]["max_exposure"]["decimal"], "0.66")

    def test_p2mr_disjunctive_and_conjunctive_shrincs(self) -> None:
        p2mr_rest = self.by_id["p2mr_alone_at_rest"]
        self.assertEqual(p2mr_rest["rho_target"], 1)
        self.assertTrue(p2mr_rest["exposure"]["contained"])

        p2mr_mem = self.by_id["p2mr_alone_mempool"]
        self.assertEqual(p2mr_mem["rho_target"], 0)
        self.assertFalse(p2mr_mem["exposure"]["contained"])

        disj = self.by_id["disjunctive_secp256k1_or_shrincs"]
        self.assertEqual(disj["rho_target"], 0)
        self.assertFalse(disj["exposure"]["contained"])
        self.assertEqual(disj["exposure"]["max_exposure"]["percent"], "100%")

        conj = self.by_id["conjunctive_secp256k1_and_shrincs"]
        self.assertEqual(conj["rho_target"], 1)
        self.assertTrue(conj["exposure"]["contained"])
        self.assertEqual(conj["exposure"]["max_exposure"]["decimal"], "0")
        # Both at-rest and mempool worlds must remain contained!
        self.assertTrue(all(w["contained_in_world"] for w in conj["exposure"]["per_world"]))

    def test_bip361_phase_a_vs_phase_b(self) -> None:
        pa = self.by_id["bip361_phase_a"]
        self.assertEqual(pa["rho_target"], 0)
        self.assertFalse(pa["exposure"]["contained"])
        self.assertEqual(pa["exposure"]["max_exposure"]["decimal"], "0.34")

        pb = self.by_id["bip361_phase_b"]
        self.assertEqual(pb["rho_target"], 1)
        self.assertTrue(pb["exposure"]["contained"])
        self.assertEqual(pb["exposure"]["max_exposure"]["decimal"], "0")

    def test_type1_3of5_overlay_counterexample(self) -> None:
        w_overlay, w_settlement = build_type1_overlay_counterexample_worlds()
        self.assertEqual(rho((w_overlay,), ("vault_spend",)).cost, 3)
        for b in (0, 1, 2):
            self.assertTrue(evaluate_exposure((w_overlay,), budget=b).contained)
        self.assertFalse(evaluate_exposure((w_overlay,), budget=3).contained)

        # Adding Type 2 classical settlement path collapses containment even at b=0.
        self.assertEqual(rho((w_settlement,), ("vault_spend",)).cost, 0)
        e0_settle = evaluate_exposure((w_settlement,), budget=0)
        self.assertFalse(e0_settle.contained)
        self.assertEqual(e0_settle.max_exposure, Fraction(1))

    def test_conservation_and_tags(self) -> None:
        self.assertTrue(self.res["conservation_checks"]["baseline_at_rest"]["conserved"])
        self.assertTrue(self.res["conservation_checks"]["phase_a_migration"]["conserved"])
        self.assertFalse(self.res["metadata"]["establishes_probability"])
        self.assertFalse(self.res["metadata"]["establishes_deployment_assurance"])


if __name__ == "__main__":
    unittest.main()
