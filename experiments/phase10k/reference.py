"""Independent small-instance references. No calls to the optimized model or LP solver."""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
from math import inf


def subsets(values):
    items = sorted(values)
    return [frozenset(c) for k in range(len(items) + 1) for c in combinations(items, k)]


def permuted_units(caps, tagged):
    total = sum(caps)
    starts = [sum(caps[:i]) for i in range(len(caps))]
    rows = set()
    for order in permutations(range(total)):
        rows.add(tuple(sum(unit < tagged for unit in order[s:s + c])
                       for s, c in zip(starts, caps)))
    return rows


def stock(ledger, tip):
    """Reconstruct by set difference of all creations and all consumptions."""
    txs = ledger.transfers(tip)
    created = {u: lot for tx in txs for u, lot in tx.outputs}
    consumed = {u for tx in txs for u in tx.inputs}
    live = {u: lot for u, lot in created.items() if u not in consumed}
    for field in ("gross", "tag"):
        if sum(getattr(lot, field) for lot in live.values()) != sum(
                getattr(tx.inflow, field) - getattr(tx.exit, field) - getattr(tx.fee, field)
                for tx in txs):
            raise AssertionError("net flows do not match unconsumed outputs")
    return live


def possible(roots, conflicts, budget):
    return {f for f in subsets(roots) if len(f) <= budget and all(
        any(r in f for r in scope) for scope in conflicts)}


def residual(roots, event, prior, conflicts=()):
    for additional in subsets(roots - prior):
        active = prior | additional
        if all(active & scope for scope in conflicts) and any(
                all(r in active for r in c) for c in event):
            return len(additional)
    return inf


def traces(worlds, views, threshold, budget):
    rows = set()
    count = 0
    for world in worlds:
        inventory = [stock(world.ledger, view.tip) for view in views]
        for trace in product(world.states, repeat=len(views)):
            if any(pair not in edge for pair, edge in zip(zip(trace, trace[1:]), world.edges)):
                continue
            for fixed in possible(world.roots, world.conflicts, budget):
                count += 1
                history = []
                for t, state in enumerate(trace):
                    rule = world.rules[t]
                    cuts = {u: residual(world.roots, e, state | fixed) for u, e in rule.assets}
                    cuts_g = residual(world.roots, rule.governance, state | fixed)
                    tagged = sum(lot.tag for u, lot in inventory[t].items() if cuts[u] < threshold)
                    history.append((min([cuts_g, *cuts.values()]), tagged))
                rows.add(tuple(history))
    return rows, count


def maximal(rows):
    """Pairwise strict dominance after changing the signs of cuts."""
    def flatten(row):
        return tuple(z for k, v in row for z in (-k, v))

    return {x for x in rows if not any(
        x != y and all(a <= b for a, b in zip(flatten(x), flatten(y))) for y in rows)}


def determinant(matrix):
    if not matrix:
        return 1
    return sum((-1)**j * x * determinant([r[:j] + r[j+1:] for r in matrix[1:]])
               for j, x in enumerate(matrix[0]))


@lru_cache(None)
def vertices(rows):
    """Cramer's rule on active constraints, intended for tiny integer instances."""
    n = len(rows[0])
    constraints = [(r, 1) for r in rows]
    constraints += [(tuple(-int(i == j) for i in range(n)), 0) for j in range(n)]
    points = set()
    for active in combinations(constraints, n):
        a, b = zip(*active)
        den = determinant(a)
        if den:
            p = tuple(Fraction(determinant(
                [r[:j] + (rhs,) + r[j+1:] for r, rhs in active]), den) for j in range(n))
            if all(sum(x * y for x, y in zip(r, p)) <= rhs for r, rhs in constraints):
                points.add(p)
    return points


def factor(demands, rows):
    if any(max(d[j] for d in demands) and not sum(r[j] for r in rows)
           for j in range(len(rows[0]))):
        return inf
    return max(sum(x * y for x, y in zip(p, d)) for p in vertices(tuple(rows)) for d in demands)


@lru_cache(None)
def unmatched_units(need, supply):
    """Leave the first unit unmatched or choose any eligible unused partner."""
    if not need:
        return 0
    best = 1 + unmatched_units(need[1:], supply)
    for i, other in enumerate(supply):
        if other <= need[0]:
            best = min(best, unmatched_units(need[1:], supply[:i] + supply[i+1:]))
    return best
