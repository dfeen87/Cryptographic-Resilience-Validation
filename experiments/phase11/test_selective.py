"""Brute-force validation over all lane subsets at every boundary."""
from functools import lru_cache
from itertools import product
import unittest

from selective import minimum


@lru_cache(None)
def subsets(n, limit):
    return tuple(i for i in range(1 << n) if i.bit_count() <= limit)


def safe(n, q, b, loads, plan):
    # Track every possible set of effective captures. Old knowledge persists,
    # but a replaced version can never authorize again in this experiment.
    for permanent in subsets(n, b):
        possible = {0}
        for new, load in zip(plan, loads):
            possible = {(old & ~new) | extra
                        for old in possible for extra in subsets(n, load)}
            if any((permanent | active).bit_count() >= q for active in possible):
                return False
    return True


def price(prices, plan):
    return sum(p for mask in plan for i, p in enumerate(prices) if mask >> i & 1)


def explicit(prices, q, b, loads):
    n = len(prices)
    return min((price(prices, (0,) + tail)
                for tail in product(range(1 << n), repeat=len(loads) - 1)
                if safe(n, q, b, loads, (0,) + tail)), default=None)


class Selective(unittest.TestCase):
    def check_case(self, prices, q, b, loads):
        best = minimum(prices, q, b, loads)
        if best is not None:
            cost, steps = best
            plan = [0] * len(loads)
            for t, lanes in steps:
                self.assertTrue(0 < t < len(plan) and not plan[t])
                self.assertTrue(set(lanes) <= set(range(len(prices))))
                plan[t] = sum(1 << i for i in lanes)
            self.assertTrue(safe(len(prices), q, b, loads, plan))
            self.assertEqual(price(prices, plan), cost)
        return best[0] if best else None

    def test_every_three_lane_plan(self):
        for prices in ((1, 1, 1), (7, 0, 2)):
            for loads in product((0, 1), repeat=4):
                for q in range(1, 4):
                    for b in (0, 1):
                        self.assertEqual(self.check_case(prices, q, b, loads),
                                         explicit(prices, q, b, loads),
                                         (prices, q, b, loads))

    def test_weighted_separation(self):
        self.assertEqual(self.check_case((1, 1, 1, 100), 4, 1, (1,)*6), 12)
        self.assertEqual(self.check_case((1, 1, 1, 1), 4, 1, (1,)*6), 8)
        self.assertEqual(self.check_case((1, 1, 1, 1, 100), 4, 1, (1,)*6), 16)
        # At q = 3 one honest lane may be unavailable. Now the time margin
        # is smaller and a single persistent root forces all four replacements.
        self.assertEqual(self.check_case((1, 1, 1, 100), 3, 1, (1,)*6), 515)
        self.assertIsNone(minimum((1, 1), 2, 0, (0, 2)))

    def test_unit_closed_form(self):
        for n in range(1, 8):
            for k in range(2, n+1):
                for size in range(1, 20):
                    r = k-1
                    remaining = max(0, size-r)
                    expected = remaining + (n-r)*((remaining + r-1)//r)
                    self.assertEqual(minimum((1,)*n, k, 0, (1,)*size)[0], expected)

    def test_multislot(self):
        for loads in product(range(3), repeat=3):
            for b in (0, 1):
                self.assertEqual(self.check_case((2, 3, 1, 7), 4, b, loads),
                                 explicit((2, 3, 1, 7), 4, b, loads))
