#!/usr/bin/env python3
"""
Automated Regression and Adversarial Validation Suite for Version 5 Appendices B, C, and D.
Runnable via:
    python3 -m unittest -v test_appendix_bcd_validation.py
    pytest -v test_appendix_bcd_validation.py
"""

from __future__ import annotations

import json
import pathlib
import tempfile
import unittest

import appendix_bcd_validation_engine as eng


class TestCorrection1And11ProvenanceAndAblation(unittest.TestCase):
    def setUp(self) -> None:
        self.topos = eng.build_historical_d0_d6_and_d7()
        self.alts = eng.build_leave_one_plane_out_and_alternatives()

    def test_historical_d6_preserves_policy_rotation_bottleneck_kappa2(self) -> None:
        res_d6 = eng.evaluate_architecture_cuts(self.topos["D6"])
        self.assertEqual(res_d6["provenance"], "historical_js_fixture_preserving_rotation_bottleneck")
        self.assertEqual(res_d6["per_path"]["rotate"]["kappa"], 2)
        self.assertEqual(res_d6["per_path"]["spend"]["kappa"], 3)
        self.assertEqual(res_d6["per_path"]["L1"]["kappa"], 3)
        # Theorem D.1(i): weakest path determines total cut
        self.assertEqual(res_d6["kappa_total"], 2)

    def test_revised_d7_achieves_kappa3_on_all_paths(self) -> None:
        res_d7 = eng.evaluate_architecture_cuts(self.topos["D7"])
        self.assertEqual(res_d7["provenance"], "revised_python_topology_kappa3")
        for p in eng.AUTH_PATHS:
            self.assertEqual(res_d7["per_path"][p]["kappa"], 3, f"Path {p} should have kappa=3 in D7")
        self.assertEqual(res_d7["kappa_total"], 3)
        # Residual cut under any single root failure must remain >= 2 (Theorem D.1(ii))
        for r in self.topos["D7"].root_strata:
            cond = eng.evaluate_architecture_cuts(self.topos["D7"], frozenset({r}))
            self.assertGreaterEqual(cond["kappa_total"], 2, f"Residual cut dropped <2 for F={{{r}}}")

    def test_table_D1_weak_recovery_collapses_total_cut_to_1(self) -> None:
        res = eng.evaluate_architecture_cuts(self.alts["ALT_TableD1_WeakRecovery"])
        self.assertEqual(res["per_path"]["spend"]["kappa"], 4)
        self.assertEqual(res["per_path"]["recover"]["kappa"], 1)
        self.assertEqual(res["kappa_total"], 1)

    def test_leave_one_plane_out_and_common_mode_collapse(self) -> None:
        self.assertEqual(eng.evaluate_architecture_cuts(self.alts["D7_minus_P1"])["kappa_total"], 1)
        self.assertEqual(eng.evaluate_architecture_cuts(self.alts["D7_minus_P2"])["availability_cuts"]["remediation_P_rem"]["kappa_L"], 1)
        self.assertEqual(eng.evaluate_architecture_cuts(self.alts["D7_minus_P3"])["kappa_total"], 1)
        self.assertEqual(eng.evaluate_architecture_cuts(self.alts["D7_minus_P4"])["kappa_total"], 1)
        self.assertEqual(eng.evaluate_architecture_cuts(self.alts["D7_minus_P5"])["kappa_total"], 1)
        self.assertEqual(eng.evaluate_architecture_cuts(self.alts["D7_minus_L1_StageIII"])["kappa_total"], 1)

        # Single common-mode injection collapses D7 from 3 -> 1
        d7_iam = eng.inject_common_mode_roots(
            self.topos["D7"], [("d_cloud_IAM", "infra", ["rep1", "rep2", "rep3", "rep4"])], "iam"
        )
        self.assertEqual(eng.evaluate_architecture_cuts(d7_iam)["kappa_total"], 1)


class TestCorrection3IndependentSolversAndMalformedInputs(unittest.TestCase):
    def test_randomized_50_hypergraphs_dual_solver_exact_agreement(self) -> None:
        xval = eng.run_randomized_solver_cross_validation(num_trials=50, seed=20261211)
        self.assertEqual(xval["discrepancies"], [])
        self.assertEqual(xval["exact_agreements"], xval["total_queries_cross_checked"])

    def test_proposition_B2_non_submodular_and_non_supermodular_counterexamples(self) -> None:
        # (a) K_S = {{a,b,c}, {a,d}} -> supermodularity fails (resilience cliff)
        sp_a = eng.HypergraphSpec(
            "PropB2a",
            {"a": "infra", "b": "infra", "c": "infra", "d": "infra"},
            {"ca": frozenset({"a"}), "cb": frozenset({"b"}), "cc": frozenset({"c"}), "cd": frozenset({"d"})},
            (frozenset({"ca", "cb", "cc"}), frozenset({"ca", "cd"})),
        )
        k_empty = eng.solve_min_cut_verified(sp_a).kappa
        k_b = eng.solve_min_cut_verified(sp_a, frozenset({"b"})).kappa
        k_c = eng.solve_min_cut_verified(sp_a, frozenset({"c"})).kappa
        k_bc = eng.solve_min_cut_verified(sp_a, frozenset({"b", "c"})).kappa
        self.assertEqual((k_empty, k_b, k_c, k_bc), (2, 2, 2, 1))
        self.assertGreater(k_b + k_c, k_bc + k_empty)

        # (b) K_S = {{a}, {b}} -> submodularity fails
        sp_b = eng.HypergraphSpec(
            "PropB2b",
            {"a": "infra", "b": "infra"},
            {"ca": frozenset({"a"}), "cb": frozenset({"b"})},
            (frozenset({"ca"}), frozenset({"cb"})),
        )
        self.assertEqual(eng.solve_min_cut_verified(sp_b).kappa, 1)
        self.assertEqual(eng.solve_min_cut_verified(sp_b, frozenset({"a"})).kappa, 0)
        self.assertEqual(eng.solve_min_cut_verified(sp_b, frozenset({"b"})).kappa, 0)
        self.assertEqual(eng.solve_min_cut_verified(sp_b, frozenset({"a", "b"})).kappa, 0)

    def test_cyclic_reduction_closure_and_empty_clutter_infinity(self) -> None:
        # Cyclic equivalence a <-> b in R_math
        sp = eng.HypergraphSpec(
            "CyclicMath",
            {"a": "math", "b": "math", "c": "auth"},
            {"c1": frozenset({"a"}), "c2": frozenset({"b"})},
            (frozenset({"c1", "c2"}),),
            reductions={"a": frozenset({"b"}), "b": frozenset({"a"})},
        )
        res = eng.solve_min_cut_verified(sp)
        self.assertEqual(res.kappa, 1)
        self.assertEqual(res.witnesses, (("a",), ("b",)))

        # Empty target clutter -> kappa = None (+infinity)
        sp_empty = eng.HypergraphSpec("EmptyClutter", {"a": "math"}, {"c1": frozenset({"a"})}, tuple())
        self.assertIsNone(eng.solve_min_cut_verified(sp_empty).kappa)

    def test_malformed_inputs_rejected_fail_closed(self) -> None:
        with self.assertRaises(ValueError):
            eng.HypergraphSpec("BadStratum", {"r1": "invalid_stratum"}, {"c1": frozenset({"r1"})}, (frozenset({"c1"}),))
        with self.assertRaises(ValueError):
            eng.HypergraphSpec("EmptyDeps", {"r1": "math"}, {"c1": frozenset()}, (frozenset({"c1"}),))
        with self.assertRaises(ValueError):
            eng.HypergraphSpec("NonMathReduction", {"r1": "infra", "r2": "math"}, {"c1": frozenset({"r1"})}, (frozenset({"c1"}),), reductions={"r1": frozenset({"r2"})})
        with self.assertRaises(ValueError):
            eng.StageUTXO("bad_sats", -1, 1, ("c",), "p", "q", frozenset({"a_ECC"}), tuple(), 1, 1)
        with self.assertRaises(ValueError):
            eng.StageUTXO("over_21m", eng.BTC_MAX_SUPPLY_SATS + 1, 1, ("c",), "p", "q", frozenset({"a_ECC"}), tuple(), 1, 1)


class TestCorrection6OpenWorldCounterexample(unittest.TestCase):
    def test_c_unk_size2_preserves_eq_C10a_yet_collapses_kappa_to_2(self) -> None:
        d7_uni = eng.build_historical_d0_d6_and_d7()["D7"].unified_hypergraph(eng.AUTH_PATHS)
        ow = eng.evaluate_open_world_uncertainty(d7_uni, frozenset({"rep1", "rep2"}))
        # Eq. (C.10a) holds because no size-3 target is contained in {rep1, rep2}
        self.assertTrue(ow["eq_C10a_holds"])
        self.assertEqual(ow["kappa_known_upper"], 3)
        # Complete augmented cut is 2 (NOT 3!), witnessed by {d_unk, d_admin_3} etc.
        self.assertEqual(ow["kappa_under_lower"], 2)
        self.assertTrue(ow["counterexample_C10a_holds_but_kappa_lt_known"])
        self.assertIn(["d_admin_3", "d_unk"], ow["augmented_witnesses"])


class TestCorrection7ByzantineCheckpoints(unittest.TestCase):
    def test_exhaustive_quorum_thresholds_and_assumption_violations(self) -> None:
        audit = eng.run_exhaustive_byzantine_checkpoint_audit()
        for row in audit["exhaustive_quorum_grid"]:
            if row["f"] == 1:
                self.assertEqual(row["masking_eq_C1_exact_all"], row["prop_C2i_masking_ineq"])
                self.assertEqual(row["dissemination_eq_C2_exact_all"], row["prop_C2ii_dissem_ineq"])

        # Table C1b: only row 1 preserves both rollback and inflation protection
        t1b = audit["table_C1b_hybrid_audit"]
        self.assertTrue(t1b[0]["rollback_protected"] and t1b[0]["inflation_protected"])
        self.assertTrue(t1b[1]["rollback_protected"] and not t1b[1]["inflation_protected"])
        self.assertTrue(not t1b[2]["rollback_protected"] and not t1b[2]["inflation_protected"])
        self.assertTrue(not t1b[3]["rollback_protected"] and not t1b[3]["inflation_protected"])
        self.assertTrue(not t1b[4]["inflation_protected"])

        # Assumption-violation negative controls
        av = audit["assumption_violation_controls"]
        self.assertTrue(av["A1_duplicate_id_breaks_masking"])
        self.assertTrue(av["A2_exceeded_fault_budget_causes_rollback"])
        self.assertTrue(av["A6_wrong_epoch_rejected_when_enforced"])
        self.assertTrue(av["A7_uncommitted_signed_proposal_breaks_without_soundness"])
        self.assertTrue(av["A7_uncommitted_signed_proposal_blocked_with_soundness"])


class TestCorrection4And5AdaptiveMigrationAndUTXO(unittest.TestCase):
    def test_example_C1_and_table_B1_and_utxo_sweep_regimes(self) -> None:
        mig = eng.run_migration_and_utxo_experiments()

        # Example C.1 exact reproduction + brute-force verification
        ex1 = mig["example_C1"]
        self.assertTrue(ex1["dp_verified_against_bruteforce"])
        self.assertEqual(ex1["J1_static_augmented"], 1)
        self.assertEqual(ex1["J1_adapt_augmented"], 1)
        self.assertEqual(ex1["J2_static_hours"], 1)
        self.assertEqual(ex1["J2_adapt_hours"], 3)

        # Table B1 exact reproduction from stage hypergraphs
        self.assertEqual(mig["table_B1_drop_before_add"]["J1_static_augmented"], 0)
        self.assertEqual(mig["table_B1_drop_before_add"]["J2_static_hours"], 3)
        self.assertEqual(mig["table_B1_make_before_break"]["J1_static_augmented"], 2)
        self.assertEqual(mig["table_B1_make_before_break"]["J2_static_hours"], 1)

        # Unique UTXO (1,200 BTC-h) vs credential-weighted double count (2,400 BTC-h)
        dc = mig["unique_vs_credential_double_count"]
        self.assertAlmostEqual(dc["J3_static_BTC_hours"], 1200.0)
        self.assertAlmostEqual(dc["credential_weighted_index_static_BTC_hours"], 2400.0)

        # Prop. B.4 snapshot insufficiency
        b4 = mig["prop_B4_snapshot_insufficiency"]
        self.assertEqual(b4["J1_snapshot_static"], 2)
        self.assertEqual(b4["J1_static_augmented"], 0)

        # Sweep 5a: Largest-first wins
