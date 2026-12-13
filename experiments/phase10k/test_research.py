from dataclasses import replace
from fractions import Fraction as Q
from math import inf
import unittest

from dynamics import (World, Rule, joint_cut, diagnoses, persistent_sets, profiles,
                      objectives)
from fixtures import EMPTY, STATIC, LOOP, branches, grid, mobile, views_of, scope_world
from ledger import Ledger, Transfer, Lot, View, Observations, allocations
from obligations import minimum_budget, obstructions
import reference as ref
from transfer import check, transfer


class Accounting(unittest.TestCase):
    def test_causal_flows_and_reversal(self):
        ledger = Ledger()
        ledger.add("g", None, Transfer((), (("a", Lot(8, 5)),), inflow=Lot(8, 5)))
        ledger.add("s", "g", Transfer(("a",), (("b", Lot(3, 2)), ("c", Lot(4, 3))),
                                      fee=Lot(1, 0)))
        ledger.add("m", "s", Transfer(("b", "c"), (("d", Lot(5, 3)),),
                                      inflow=Lot(3, 1), exit=Lot(3, 2), fee=Lot(2, 1)))
        ledger.add("alt", "s", Transfer(("c",), (("d", Lot(3, 2)),), fee=Lot(1, 1)))
        obs = Observations(ledger)
        first = obs.observe("m", 4)
        self.assertEqual(obs.active(first).fees, Lot(3, 1))
        changed = obs.observe("alt", 2)
        self.assertEqual(obs.active(changed).fees, Lot(2, 1))
        self.assertEqual(dict(obs.active(changed).live)["b"], Lot(3, 2))
        again = obs.observe("m", 4)
        self.assertEqual(obs.active(again).left, Lot(3, 2))
        for handle in (first, changed, View("m", 4)):
            with self.assertRaisesRegex(ValueError, "stale"):
                obs.active(handle)
        self.assertEqual(ledger.path("m"), ("g", "s", "m"))
        for tip in ("g", "s", "m", "alt"):
            self.assertEqual(ledger.stock(tip), ledger.replay(tip))
            self.assertEqual(dict(ledger.stock(tip).live), ref.stock(ledger, tip))

        def score(views):
            # Only d on m has an adverse event. No reversal of elapsed dwell.
            rules = tuple(Rule((), tuple((u, (EMPTY,) if v.tip == "m" and u == "d" else ())
                                         for u, _ in ledger.stock(v.tip).live)) for v in views)
            w = World(ledger, frozenset("r"), (), rules, STATIC, (LOOP,) * (len(views)-1))
            return objectives(profiles((w,), views, 1, 0), views, 1)

        self.assertEqual(score(obs.history), (0, 8, 24))
        self.assertEqual(score(tuple(View(k, 1) for k in ledger.path("m"))), (0, 1, 3))
        self.assertEqual(score(tuple(View(k, 1) for k in ledger.path("alt"))), (inf, 0, 0))

    def test_no_creation_reuse_or_rewriting_history(self):
        tree = branches(2)
        for tx in (Transfer(("c0",), (("x", Lot(2, 1)),)),
                   Transfer(("c0",), (("x", Lot(1, 0)),)),
                   Transfer(("c0",), (("c0", Lot(1, 1)),)),
                   Transfer(("c0",), (("deposit", Lot(1, 1)),)),
                   Transfer(("c0", "c0"), (("x", Lot(2, 2)),)),
                   Transfer(("absent",), ()),
                   Transfer(("marker",), (("x", Lot(2, 0)),))):
            with self.assertRaises(ValueError):
                tree.add("bad", "v0", tx)
        with self.assertRaises(ValueError):
            tree.add("split", "fund", Transfer((), ()))
        with self.assertRaises(ValueError):
            tree.stock("bad")
        for gross, tagged in ((True, 1), (1, 2), (2, -1), (2, 1.0)):
            with self.assertRaises(ValueError):
                Lot(gross, tagged)
        with self.assertRaises(ValueError):
            list(allocations((1, 1), 3))

    def test_single_hidden_tag_cannot_migrate_between_siblings(self):
        worlds, views = grid(1, 3, False, False)
        rows = profiles(worlds, views, 1, 1)
        self.assertEqual(objectives(rows, views, 1), (0, 3, 1))
        self.assertEqual(sum(max(row[t][1] for row in rows) for t in range(3)), 3)
        # Each placement is individually feasible, none exposes the tag three times.
        self.assertEqual(len(rows), 3)


class Adversary(unittest.TestCase):
    def test_diagnosis_and_event_overlap(self):
        a, b = frozenset("a"), frozenset("b")
        self.assertEqual(diagnoses((a | b, a)), {a})
        self.assertEqual(diagnoses((EMPTY,)), set())
        self.assertEqual(joint_cut((a,), (a, a), EMPTY), 1)
        self.assertEqual(joint_cut((b,), (a,), EMPTY), 2)
        self.assertEqual(joint_cut((b,), (a,), a), 1)
        self.assertEqual(joint_cut((), (), EMPTY), inf)
        self.assertEqual(joint_cut((EMPTY,), (EMPTY,), a), inf)
        self.assertIn(a | b, set(persistent_sets(a | b, (a,), 2)))

    def test_coherent_splicing_and_infeasible_cases(self):
        ledger, views = branches(2), views_of(2)
        windows = ({0}, {1})
        ws = [scope_world(ledger, windows, pat, 2) for pat in ({0}, {1}, {0, 1})]
        self.assertEqual(objectives(profiles(ws, views, 1, 1), views, 1), (0, 1, 1))
        self.assertEqual(objectives(profiles(ws, views, 1, 2), views, 1), (0, 2, 2))
        for worlds in ([], [ws[-1]], [replace(ws[0], edges=(frozenset(),))],
                       [replace(ws[0], conflicts=(EMPTY,))]):
            with self.assertRaisesRegex(ValueError, "no coherent"):
                profiles(worlds, views, 1, 1)
        with self.assertRaisesRegex(ValueError, "event coverage"):
            profiles([replace(ws[0], rules=(Rule((), ()), ws[0].rules[1]))], views, 1, 1)
        for tau, budget in ((0, 1), (1, False), (True, 1), (1, -1)):
            with self.assertRaises(ValueError):
                profiles(ws, views, tau, budget)

    def test_edge_loss_and_dead_prefix(self):
        ledger = branches(3)
        a, b = frozenset("a"), frozenset("b")
        states = frozenset((a, b))
        rules = tuple(Rule((), tuple((u, (x,) if u == "c0" else ())
                                    for u, _ in ledger.stock(f"v{t}").live))
                      for t, x in enumerate((a, b, a)))
        full = frozenset((x, y) for x in states for y in states)
        loops = frozenset((x, x) for x in states)
        views = views_of(3)

        def evaluate(edges):
            w = World(ledger, a | b, (), rules, states, edges)
            return objectives(profiles([w], views, 1, 0), views, 1)

        self.assertEqual(evaluate((full, full)), (0, 3, 3))
        self.assertEqual(evaluate((loops, loops)), (0, 2, 2))
        # Only b→a→b survives. J1 can now change as well.
        self.assertEqual(evaluate((full - {(a, a)}, frozenset([(a, b)]))), (1, 0, 0))

    def test_nonstationary_reference(self):
        worlds, views, tau, budget = mobile(3)
        rows, _ = ref.traces(worlds, views, tau, budget)
        self.assertEqual(profiles(worlds, views, tau, budget), ref.maximal(rows))


class Inversion(unittest.TestCase):
    def test_worked_example(self):
        from example import example
        report = example()
        self.assertEqual(report["shared"], (0, 3, 3))
        self.assertEqual(report["pair_scopes"], (0, 2, 2))
        self.assertEqual(report["minimal_missing"], [[0, 1, 2]])
        self.assertEqual(report["full_budget"], 2)
        self.assertEqual(report["multiplier"], "3/2")
        self.assertEqual(report["prices"], ["1/2"] * 3)

    def test_subsets_and_joint_tag_levels(self):
        tree = branches(2, (1, 1))
        roots = frozenset("abc")
        views = views_of(2)
        rule = Rule((), tuple((u, (frozenset("ab"),) if u == "c0" else
                               (frozenset("bc"),) if u == "c1" else ())
                              for u, _ in tree.stock("v0").live))
        w = World(tree, roots, (), (rule, rule), STATIC, (LOOP,))
        self.assertEqual(minimum_budget([w], views, 1, [(0, 2)]), 3)
        self.assertEqual(minimum_budget([w], views, 2, [(0, 0), (0, 2)]), 1)
        self.assertEqual(minimum_budget([w], views, 3, [(1, 2)]), 0)
        self.assertEqual(minimum_budget([w], views, 2, [(1, 3)]), inf)
        # Evidence already needs a or c, but neither alone exposes two units at tau=2.
        w = replace(w, conflicts=(frozenset("ac"),))
        self.assertEqual(minimum_budget([w], views, 2, []), 1)
        self.assertEqual(minimum_budget([w], views, 2, [(0, 2), (1, 1)]), 2)
        self.assertEqual(minimum_budget([replace(w, edges=(frozenset(),))], views, 1, []), inf)
        with self.assertRaises(ValueError):
            minimum_budget([w], views, 1, [(2, 1)])

    def test_inconsistency_is_not_a_universal_bound(self):
        with self.assertRaisesRegex(ValueError, "incomplete"):
            obstructions({EMPTY: 0, frozenset("ab"): 2}, 1)
        with self.assertRaisesRegex(ValueError, "no coherent"):
            obstructions({EMPTY: inf}, 9)

    def test_all_single_views_pass_but_one_pair_fails(self):
        worlds, views = grid(1, 2, True, False)
        table = {s: minimum_budget(worlds, views, 1, [(t, 1) for t in s])
                 for s in ref.subsets(range(2))}
        self.assertEqual(obstructions(table, 1), {frozenset({0, 1})})
        self.assertEqual(table[frozenset({0, 1})], inf)


class Correspondence(unittest.TestCase):
    def test_fractional_cover_and_bad_witnesses(self):
        rows = ((1, 1, 0), (1, 0, 1), (0, 1, 1))
        gamma, (p,) = transfer(((1, 1, 1),), rows)
        self.assertEqual(gamma, Q(3, 2))
        self.assertEqual(p.price, (Q(1, 2),) * 3)
        for altered in (replace(p, price=(1, 1, 1)), replace(p, cover=(0, 1, 0)),
                        replace(p, factor=1), replace(p, cover=(-1, 1, 1))):
            self.assertFalse(check(altered, rows))

    def test_unbounded_zero_and_rational(self):
        rows = ((1, 0),)
        self.assertEqual(transfer(((0, 0),), rows)[0], 0)
        gamma, (ray,) = transfer(((0, 1),), rows)
        self.assertEqual(gamma, inf)
        self.assertFalse(check(replace(ray, price=(1, 1)), rows))
        self.assertEqual(transfer(((Q(1, 4), 0),), rows)[0], Q(1, 4))
        for a, b in (((), rows), (rows, ()), (((1, 2, 3),), rows),
                     (((-1, 2),), rows), (((True, 2),), rows), (rows, ((1.0, 2),))):
            with self.assertRaises(ValueError):
                transfer(a, b)

    def test_nonbinary_dominance_without_single_trace(self):
        d, m = ((1, 1),), ((2, 0), (0, 2))
        self.assertEqual(transfer(d, m)[0], 1)
        self.assertFalse(any(x >= 1 and y >= 1 for x, y in m))
        for a, b in ((d, m), (((0, 5), (7, 1)), ((2, 3), (1, 4))),
                     (((2, 3, 1),), ((3, 0, 1), (1, 4, 0), (0, 1, 5)))):
            self.assertEqual(transfer(a, b)[0], ref.factor(a, b))

    def test_cut_ordered_transport(self):
        from itertools import product
        from transfer import unmatched

        def units(v):
            return tuple(k for k, amount in enumerate(v) for _ in range(amount))

        for a, b in product(product(range(3), repeat=3), repeat=2):
            amount, threshold = unmatched(enumerate(a), enumerate(b))
            self.assertEqual(amount, ref.unmatched_units(units(a), units(b)))
            if amount:
                self.assertEqual(sum(a[:threshold]) - sum(b[:threshold]), amount)
            else:
                self.assertIsNone(threshold)
        self.assertEqual(unmatched([(inf, 7), (0, 2)], [(1, 9)]), (2, 1))
        self.assertEqual(unmatched([(2, 6)], [(1, 2), (2, 4)]), (0, None))
        with self.assertRaises(ValueError):
            unmatched([(1, -3)], [])

    def test_simultaneous_costs(self):
        def rows(shared, pooled):
            ws, vs = grid(2, 3, shared, pooled)
            return tuple(tuple(x for k, x in row) for row in profiles(ws, vs, 1, 1))
        d, mid, m = rows(True, True), rows(False, True), rows(False, False)
        self.assertEqual(transfer(d, mid)[0], 2)
        self.assertEqual(transfer(mid, m)[0], 3)
        self.assertEqual(transfer(d, m)[0], 6)


if __name__ == "__main__":
    unittest.main()
