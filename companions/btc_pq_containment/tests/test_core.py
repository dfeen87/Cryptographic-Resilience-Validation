"""Unit tests for Section 3-4 exact engine (Theorems 1 & 2 and conservation)."""
from __future__ import annotations

from fractions import Fraction
import unittest

from btc_pq_containment.core import (
    ProbeSpec,
    Route,
    RoutePair,
    TokenSpec,
    WorldSpec,
    evaluate_exposure,
    rho,
    verify_exposure_conservation,
)


class TestCoreTheorems1And2(unittest.TestCase):
    def test_section4_two_probe_shared_slot_and_shared_discrepancy(self) -> None:
        """Reproduce Section 4 p. 5 example: singletons 0, joint 1, E(0)=6, E(1)=11."""
        tokens = {
            "x": TokenSpec("x", frozenset({"a"}), frozenset({0})),
            "y": TokenSpec("y", frozenset({"b"}), frozenset({0})),
        }
        probes = {
            "p1": ProbeSpec("p1", 0, Fraction(5), (Route("rx", (RoutePair("x", 0),)),)),
            "p2": ProbeSpec("p2", 0, Fraction(6), (Route("ry", (RoutePair("y", 0),)),)),
        }
        world = WorldSpec(
            world_id="w_two_probe",
            initial_knowledge=frozenset({"Q"}),
            roots=frozenset({"a", "b"}),
            discrepancies=(),
            tokens=tokens,
            capacities=(1,),
            probes=probes,
        )
        self.assertEqual(rho((world,), ("p1",)).cost, 0)
        self.assertEqual(rho((world,), ("p2",)).cost, 0)
        joint = rho((world,), ("p1", "p2"))
        self.assertEqual(joint.cost, 1)
        self.assertEqual(joint.minimal_circuits, (("x", "y"),))

        e0 = evaluate_exposure((world,), budget=0)
        self.assertEqual(e0.status, "EXPOSED")
        self.assertEqual(e0.max_exposure, Fraction(6))

        e1 = evaluate_exposure((world,), budget=1)
        self.assertEqual(e1.max_exposure, Fraction(11))

        # Two discrepant reports both scoped to {a}: total cost remains 1 (not 2).
        world_with_disc = WorldSpec(
            world_id="w_two_probe_disc",
            initial_knowledge=frozenset({"Q"}),
            roots=frozenset({"a", "b"}),
            discrepancies=(frozenset({"a"}), frozenset({"a"})),
            tokens=tokens,
            capacities=(1,),
            probes=probes,
        )
        joint_disc = rho((world_with_disc,), ("p1", "p2"))
        self.assertEqual(joint_disc.cost, 1)
        self.assertEqual(joint_disc.hitting_set, ("a",))

    def test_appendix_a1_internal_release_gate(self) -> None:
        """Reproduce Appendix A.1 p. 25-26 shared-cause release gate."""
        tokens = {
            "x": TokenSpec("x", frozenset({"r"}), frozenset({0})),
            "y": TokenSpec("y", frozenset({"v"}), frozenset({0})),
        }
        probes = {
            "release": ProbeSpec(
                "release",
                0,
                Fraction(1),
                (Route("gate", (RoutePair("x", 0), RoutePair("y", 0))),),
            )
        }
        world = WorldSpec(
            world_id="w_a1",
            initial_knowledge=frozenset({"Q"}),
            roots=frozenset({"r", "v", "w"}),
            discrepancies=(frozenset({"r", "w"}),),
            tokens=tokens,
            capacities=(1,),
            probes=probes,
        )
        self.assertEqual(rho((world,), ()).cost, 1)
        res_rel = rho((world,), ("release",))
        self.assertEqual(res_rel.cost, 1)
        self.assertEqual(res_rel.hitting_set, ("r",))

        b0 = evaluate_exposure((world,), budget=0)
        self.assertEqual(b0.status, "INCONSISTENT_OR_UNKNOWN")
        self.assertIsNone(b0.contained)

        b1 = evaluate_exposure((world,), budget=1)
        self.assertEqual(b1.status, "EXPOSED")
        self.assertFalse(b1.contained)
        self.assertEqual(b1.max_exposure, Fraction(1))

    def test_boundary_empty_route_empty_family_and_empty_discrepancy(self) -> None:
        """Verify Theorem 1 boundary semantics: empty route=0, empty family/scope=inf."""
        w_uncond = WorldSpec(
            world_id="w_uncond",
            initial_knowledge=frozenset({"Q"}),
            roots=frozenset({"r"}),
            discrepancies=(),
            tokens={},
            capacities=(),
            probes={"p": ProbeSpec("p", 0, Fraction(10), (Route("empty_route", ()),))},
        )
        self.assertEqual(rho((w_uncond,), ("p",)).cost, 0)

        w_impossible_probe = WorldSpec(
            world_id="w_imp",
            initial_knowledge=frozenset({"Q"}),
            roots=frozenset({"r"}),
            discrepancies=(),
            tokens={},
            capacities=(),
            probes={"p": ProbeSpec("p", 0, Fraction(10), ())},
        )
        self.assertIsNone(rho((w_impossible_probe,), ("p",)).cost)

        w_empty_disc = WorldSpec(
            world_id="w_empty_disc",
            initial_knowledge=frozenset({"Q"}),
            roots=frozenset({"r"}),
            discrepancies=(frozenset(),),
            tokens={},
            capacities=(),
            probes={"p": ProbeSpec("p", 0, Fraction(10), (Route("empty_route", ()),))},
        )
        self.assertIsNone(rho((w_empty_disc,), ()).cost)
        self.assertEqual(evaluate_exposure((w_empty_disc,), budget=5).status, "INCONSISTENT_OR_UNKNOWN")

    def test_per_world_aligned_valuation_prevents_cross_world_mixing(self) -> None:
        """Verify Theorem 2 Scope (p. 5): never pair world 1's cheap route with world 2's weight 100."""
        tokens = {"tok": TokenSpec("tok", frozenset({"r1", "r2"}), frozenset())}
        # World 1: p_a is free (weight 1), p_b needs 1 root (weight 100)
        w1 = WorldSpec(
            world_id="w1",
            initial_knowledge=frozenset({"Q"}),
            roots=frozenset({"r1", "r2"}),
            discrepancies=(),
            tokens=tokens,
            capacities=(0,),
            probes={
                "p_a": ProbeSpec("p_a", 0, Fraction(1), (Route("free", ()),)),
                "p_b": ProbeSpec("p_b", 0, Fraction(100), (Route("paid", (RoutePair("tok", 0),)),)),
            },
        )
        # World 2: p_a needs 1 root (weight 100), p_b is free (weight 1)
        w2 = WorldSpec(
            world_id="w2",
            initial_knowledge=frozenset({"Q"}),
            roots=frozenset({"r1", "r2"}),
            discrepancies=(),
            tokens=tokens,
            capacities=(0,),
            probes={
                "p_a": ProbeSpec("p_a", 0, Fraction(100), (Route("paid", (RoutePair("tok", 0),)),)),
                "p_b": ProbeSpec("p_b", 0, Fraction(1), (Route("free", ()),)),
            },
        )
        e0 = evaluate_exposure((w1, w2), budget=0)
        self.assertEqual(e0.max_exposure, Fraction(1))

    def test_conservation_of_exposure(self) -> None:
        ok = verify_exposure_conservation(
            Fraction(1), Fraction(25, 100), Fraction(104, 100), Fraction(20, 100), Fraction(1, 100)
        )
        self.assertTrue(ok["conserved"])
        bad = verify_exposure_conservation(
            Fraction(1), Fraction(25, 100), Fraction(105, 100), Fraction(20, 100), Fraction(1, 100)
        )
        self.assertFalse(bad["conserved"])


if __name__ == "__main__":
    unittest.main()
