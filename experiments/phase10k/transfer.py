"""Exact worst-case exposure multiplier with checkable covering and pricing witnesses."""
from dataclasses import dataclass
from fractions import Fraction as Q
from math import inf


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


@dataclass(frozen=True)
class Witness:
    demand: tuple
    factor: object
    cover: tuple  # indexed by supplied comparison rows
    price: tuple  # indexed by observables


def check(w, rows):
    """Check a single demand without pivoting or relying on an optimizer status."""
    if (not rows or len(w.price) != len(w.demand)
            or any(len(row) != len(w.price) for row in rows)
            or any(type(x) not in (int, Q) or x < 0
                   for seq in (*rows, w.demand, w.price, w.cover) for x in seq)):
        return False
    if w.factor == inf:
        return (not w.cover and dot(w.price, w.demand) > 0
                and all(dot(w.price, row) == 0 for row in rows))
    return (type(w.factor) in (int, Q) and len(w.cover) == len(rows)
            and all(dot(w.cover, col) >= x for x, col in zip(w.demand, zip(*rows)))
            and all(dot(w.price, row) <= 1 for row in rows)
            and sum(w.cover) == w.factor == dot(w.price, w.demand))


def solve(demand, rows):
    """Maximize demand·price subject to rows·price ≤ 1, price ≥ 0. Bland pivots."""
    n, m = len(demand), len(rows)
    if (not n or not m or any(len(r) != n for r in rows)
            or any(type(x) not in (int, Q) or x < 0 for r in (*rows, demand) for x in r)):
        raise ValueError("nonempty aligned nonnegative rational profiles required")
    for j, x in enumerate(demand):
        if x and not any(r[j] for r in rows):
            ray = tuple(Q(k == j) for k in range(n))
            return Witness(demand, inf, (), ray)

    basis = list(range(n, n + m))
    table = [[*map(Q, r), *(Q(i == j) for j in range(m)), Q(1)]
             for i, r in enumerate(rows)]
    cost = [-Q(x) for x in demand] + [Q(0)] * (m + 1)
    while True:
        j = next((k for k, x in enumerate(cost[:-1]) if x < 0), None)
        if j is None:
            break
        _, _, i = min((r[-1] / r[j], basis[i], i)
                      for i, r in enumerate(table) if r[j] > 0)
        pivot = [x / table[i][j] for x in table[i]]

        def eliminate(row):
            return [x - row[j] * y for x, y in zip(row, pivot)]

        table = [pivot if k == i else eliminate(row) for k, row in enumerate(table)]
        cost = eliminate(cost)
        basis[i] = j

    price = [Q(0)] * n
    for i, j in enumerate(basis):
        if j < n:
            price[j] = table[i][-1]
    return Witness(demand, cost[-1], tuple(cost[n:-1]), tuple(price))


def transfer(demands, rows):
    """Return every per-row certificate. A maximizer also gives a worst reweighting."""
    if not demands:
        raise ValueError("empty demand family")
    proofs = tuple(solve(d, rows) for d in demands)
    if not all(check(p, rows) for p in proofs):
        raise AssertionError("invalid covering or pricing certificate")
    return max(p.factor for p in proofs), proofs


def unmatched(demand, supply):
    """Match (cut, tagged amount) lots to comparison lots with no larger cut."""
    from collections import defaultdict

    delta = defaultdict(int)
    for sign, lots in ((1, demand), (-1, supply)):
        for cut, value in lots:
            if (type(value) is not int or value < 0 or
                    (cut != inf and (type(cut) is not int or cut < 0))):
                raise ValueError("invalid lot")
            if cut != inf:
                delta[cut] += sign * value
    prefix = defect = 0
    threshold = None
    for cut in sorted(delta):
        prefix += delta[cut]
        if prefix > defect:
            defect, threshold = prefix, cut + 1
    return defect, threshold
