"""Independent, adaptive finite reference. Count successful secrets directly."""
from collections import Counter, defaultdict
from dataclasses import replace
from functools import lru_cache
from itertools import combinations, product
from math import inf
import unittest

from containment import Probe, System, Token, costs
from information import terminal


def choices(xs, b):
    return [s for k in range(min(len(xs), b) + 1) for s in combinations(sorted(xs), k)]


def best_count(m, masks, public, b, bits):
    """Count correct final answers across all sources. Never compute a rank or matching."""
    def partition(domain, rows):
        groups = defaultdict(list)
        for source in domain:
            obs = tuple((source & a).bit_count() % 2 for a in rows)
            groups[obs].append(source)
        return tuple(tuple(v) for v in groups.values())

    @lru_cache(None)
    def play(t, candidates):
        if t == len(m.capacities):
            def majority(path):
                outcomes = Counter(tuple((x & masks[k]).bit_count() % 2 for k, _ in path)
                                   for x in candidates)
                return max(outcomes.values())
            return max((majority(path) for path in m.probes[0].paths), default=0)
        now = [tok.key for tok in m.tokens if t in tok.slots]
        return max(sum(play(t+1, group) for group in partition(
            candidates, [masks[k] for k in move])) for move in choices(now, m.capacities[t]))

    scores = []
    for bad in choices(m.roots, b):
        if any(set(bad).isdisjoint(c) for c in m.conflicts):
            continue
        view = public + tuple(masks[t.key] for t in m.tokens
                              if t.key in m.known or not t.roots.isdisjoint(bad))
        scores.append(sum(play(0, g) for g in partition(range(2**bits), view)))
    return max(scores, default=None)


def make(rows):
    ts = tuple(Token(k, frozenset(k), frozenset(t for t in range(3) if rows[i] >> t & 1))
               for i, k in enumerate("abc"))
    route = tuple((k, 2) for k in "abc")
    return System((1,)*3, frozenset("abc"), ts, frozenset(), (), (Probe(2, 1, (route,)),))


class Information(unittest.TestCase):
    def test_all_incidence_budgets(self):
        independent = dict(a=1, b=2, c=4)
        for rows in product(range(8), repeat=3):
            m = make(rows)
            cost = costs(m)[frozenset([0])]
            for b in range(4):
                d = terminal(m, b)
                self.assertEqual(d == 0, cost <= b)
                self.assertEqual(d, terminal(m, b, independent))
                self.assertEqual(best_count(m, independent, (), b, 3), 2**(3-d))

    def test_correlated_and_extra_tokens(self):
        for rows in product(range(4), repeat=3):
            m = make(rows)
            for routes in (((("a", 2), ("b", 2)),),
                           ((("a", 2), ("b", 2)), (("c", 2),))):
                case = replace(m, probes=(Probe(2, 1, routes),))
                for c in range(8):
                    masks = dict(a=1, b=2, c=c)
                    d = terminal(case, 0, masks, (4,))
                    self.assertEqual(best_count(case, masks, (4,), 0, 3), 2**(3-d))
        # Only c can be captured. With public a XOR b and c = a, both are determined.
        m = replace(make((0, 0, 1)), probes=(Probe(2, 1, ((("a", 2), ("b", 2)),)),))
        self.assertEqual(terminal(m, 0), 2)
        self.assertEqual(terminal(m, 0, dict(a=1, b=2, c=1), (3,)), 0)

    def test_semantics(self):
        m = make((0, 0, 0))
        self.assertEqual(terminal(m, 0, dict(a=1, b=1, c=1)), 1)
        self.assertEqual(terminal(replace(m, probes=(Probe(2, 1, ()),)), 0), inf)
        with self.assertRaises(ValueError):
            terminal(replace(m, conflicts=(frozenset(),)), 3)
        with self.assertRaises(ValueError):
            terminal(replace(m, probes=(Probe(2, 1, ((("a", 1),),)),)), 0)
        with self.assertRaises(ValueError):
            terminal(m, 0, dict(a=1, b=2))
