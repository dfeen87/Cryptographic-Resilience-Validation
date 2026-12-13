from dataclasses import replace
from math import inf
import unittest

from containment import (System, Probe, Token, causes, contained, costs, exposure,
                         hall_scopes, route_obligations)
from design import quorums
from reference import forward, schedules, policies
from renewal import cheapest, feedback, reuse_floor, unit_certificate, windows
from scenarios import committee, FS, Q, STATIC, VERSIONS


def atom(key, due):
    return ((key, due),)


def one():
    return System((1, 0), FS("ab"),
                  (Token("x", FS("a"), FS([0])), Token("y", FS("b"), FS([0]))),
                  FS(), (), (Probe(0, 5, (atom("x", 0),)), Probe(1, 6, (atom("y", 1),))))


class JointHistories(unittest.TestCase):
    def test_one_slot_cannot_pay_twice(self):
        m = one()
        table = costs(m)
        self.assertEqual(table, forward(m)[0])
        self.assertEqual([table[FS([i])] for i in range(2)], [0, 0])
        self.assertEqual(table[FS([0, 1])], 1)
        self.assertEqual(causes(m, [0, 1]), {FS("a"), FS("b")})
        self.assertEqual(exposure(m, table, 0), 6)
        self.assertEqual(exposure(m, table, 1), 11)

    def test_evidence_can_pay_for_the_deficit(self):
        m = replace(one(), conflicts=(FS("a"), FS("a")))
        self.assertEqual(causes(m, [0, 1]), {FS("a")})
        self.assertEqual(costs(m)[FS()], 1)
        with self.assertRaises(ValueError):
            contained(costs(m), 0)
        impossible = replace(m, conflicts=(FS(),))
        self.assertEqual(costs(impossible)[FS()], inf)
        with self.assertRaises(ValueError):
            exposure(impossible, costs(impossible), 2)

    def test_repeated_and_expired_delegation(self):
        m = replace(one(), capacities=(0, 1), tokens=(Token("x", FS("a"), FS([1])),),
                    probes=(Probe(1, 1, ((("x", 1), ("x", 0)),)),))
        self.assertEqual(costs(m)[FS([0])], 1)
        late = replace(m, probes=(Probe(1, 1, (atom("x", 1),)),))
        self.assertEqual(costs(late)[FS([0])], 0)
        # A captured, durable recovery appointment can outlive its issuing epoch.
        installed = replace(m, capacities=(1, 0), tokens=(Token("x", FS(), FS([0])),))
        self.assertEqual(costs(installed)[FS([0])], 0)
        revoked = replace(installed, probes=(Probe(1, 1, ()),))
        self.assertEqual(costs(revoked)[FS([0])], inf)

    def test_empty_path_and_never(self):
        m = replace(one(), probes=(Probe(0, 0, ((),)), Probe(0, 1, ())))
        self.assertEqual(costs(m)[FS([1])], inf)
        self.assertEqual(exposure(m, costs(m), 0), 0)
        self.assertFalse(contained(costs(m), 0))

    def test_minimal_time_conflict(self):
        req = tuple((FS(k), FS([0, 2])) for k in "abc")
        self.assertEqual(hall_scopes(req, (1, 8, 1)), {FS("abc")})
        self.assertEqual(hall_scopes(req, (1, 8, 2)), set())
        self.assertEqual(route_obligations(one(), (atom("x", 0), atom("x", 1))), set())

    def test_no_unbound_or_future_authority(self):
        m = one()
        for diff in (dict(known=FS("q")), dict(capacities=(True, 0)),
                     dict(tokens=m.tokens * 2), dict(conflicts=(FS("g"),)),
                     dict(probes=(Probe(0, 1, (atom("x", 1),)),)),
                     dict(probes=(Probe(1, -1, ()),)),
                     dict(tokens=(Token("x", FS(), FS([2])),))):
            with self.assertRaises(ValueError):
                replace(m, **diff)
        with self.assertRaises(ValueError):
            causes(m, [-1])


class Boundaries(unittest.TestCase):
    def test_quantum_alone(self):
        for options, safe in ((dict(), True), (dict(legacy=(0,)), False),
                              (dict(legacy=(0,), endpoint="gate"), True),
                              (dict(recovery="classical"), False)):
            m, _ = committee(**options)
            quiet = replace(m, capacities=(0,)*4)
            self.assertEqual(contained(costs(quiet), 0), safe)
            # In this contrast the only classical token has no other suppliers.
            intact = replace(quiet, known=FS())
            self.assertTrue(contained(costs(intact), 0))
            self.assertIn(Q, m.known)

    def test_rollback_and_progress(self):
        for m, result in ((committee(STATIC)[0], 600), (committee()[0], 0),
                          (committee(VERSIONS)[0], 100), (committee(inherited=True)[0], 600),
                          (committee(recovery="correlated")[0], 700)):
            self.assertEqual(exposure(m, costs(m), 1), result)

    def test_recovery_choke_point(self):
        m, _ = committee(recovery="correlated")
        self.assertIn(FS(["recovery-admin"]), causes(m, range(4)))
        self.assertTrue(contained(costs(committee(recovery="separate")[0]), 1))

    def test_one_physical_dependency(self):
        lanes = tuple(FS([i]) for i in range(4))
        self.assertEqual(quorums(lanes, 1, 1, 1), (3,))
        self.assertEqual(quorums(tuple(lane | {4} for lane in lanes), 1, 1, 1), ())

    def test_hypothetical_math_controls(self):
        for pq, expected in (("distinct", 4), ("common", 3), ("lost", 2)):
            m, _ = committee(pq=pq)
            self.assertEqual(costs(m)[FS([0])], expected)


class Schedules(unittest.TestCase):
    def test_no_reset_can_save_this_slot(self):
        worlds = [((1, 2), (2, 2))]
        n, intervals = windows(worlds)
        self.assertIsNone(unit_certificate(intervals))
        self.assertIsNone(cheapest(n, intervals, (1,)))
        self.assertIsNone(feedback(worlds, (1,), [(0, 0)]))

    def test_price_and_observation(self):
        signals = ((1, 0, 0, 1, 1), (1, 0, 1, 1, 0))
        worlds = [(a, (2,)*5) for a in signals]
        prices = (2, 3, 1, 2)
        self.assertEqual(cheapest(*windows(worlds), prices), (5, (1, 3, 4)))
        self.assertEqual(feedback(worlds, prices, signals)[0], 4)
        self.assertEqual(policies(worlds, prices, signals), 4)
        self.assertEqual(max(schedules([w], prices)[0] for w in worlds), 3)

    def test_reuse_floor_does_not_erase_history(self):
        self.assertEqual(reuse_floor((1, 4, 1, 9), 2, 3, 1), (5, (0, 0, 0, 1)))
        self.assertEqual(reuse_floor((2, 2, 2), 9, 1, 1)[0], 6)
        self.assertEqual(reuse_floor((2, 2, 2), 2, 4, 1)[0], 0)

    def test_infeasible_inputs(self):
        with self.assertRaises(ValueError):
            windows([])
        with self.assertRaises(ValueError):
            cheapest(2, (), (False,))
        with self.assertRaises(ValueError):
            reuse_floor((1, 2), 0, 2, 0)


if __name__ == "__main__":
    unittest.main()
