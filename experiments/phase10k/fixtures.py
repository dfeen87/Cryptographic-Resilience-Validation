"""Deterministic synthetic cases. Every branch consumes a real live predecessor in the model."""
from itertools import product
from random import Random

from ledger import Ledger, Lot, Transfer, View
from dynamics import Rule, World

EMPTY = frozenset()
STATIC = frozenset([EMPTY])
LOOP = frozenset([(EMPTY, EMPTY)])


def branches(n, tagged_columns=(1,)):
    """Shared split, sibling views spending a separate marker. Reserve absorbs unused tags."""
    b = len(tagged_columns)
    ledger = Ledger()
    funds = Lot(2 * b + 1, b)
    ledger.add("fund", None, Transfer((), (("deposit", funds),), inflow=funds))
    outputs = tuple((f"c{j}", Lot(1, t)) for j, t in enumerate(tagged_columns))
    outputs += (("reserve", Lot(b - 1, b - sum(tagged_columns))), ("marker", Lot(2, 0)))
    ledger.add("split", "fund", Transfer(("deposit",), outputs))
    for i in range(n):
        ledger.add(f"v{i}", "split", Transfer(("marker",), (("change", Lot(1, 0)),),
                                               fee=Lot(1, 0)))
    return ledger


def views_of(n):
    return tuple(View(f"v{i}", 1) for i in range(n))


def scope_world(ledger, windows, pattern, n):
    """Mismatches with the all-clear reports require a persistent domain cover."""
    roots = frozenset(f"d{j}" for j in range(len(windows)))
    scopes = tuple(frozenset(f"d{j}" for j, window in enumerate(windows) if i in window)
                   for i in sorted(pattern))
    rules = tuple(Rule((), tuple((u, (EMPTY,) if i in pattern and u == "c0" else ())
                                 for u, _ in ledger.stock(f"v{i}").live))
                  for i in range(n))
    return World(ledger, roots, scopes, rules, STATIC, (LOOP,) * (n - 1))


def grid(a, b, shared, pooled):
    """Row-domain uncertainty crossed with attribution at the common split."""
    n = a * b
    roots = frozenset(["common"] if shared else [f"r{i}" for i in range(a)])
    assignments = [(1,) * b] if pooled else [
        tuple(int(j == k) for j in range(b)) for k in range(b)]
    worlds = []
    for allocation in assignments:
        ledger = branches(n, allocation)
        rules = []
        for t in range(n):
            r = "common" if shared else f"r{t // b}"
            clause = (frozenset([r]),)
            rules.append(Rule((), tuple((u, clause if u == f"c{t % b}" else ())
                                        for u, _ in ledger.stock(f"v{t}").live)))
        worlds.append(World(ledger, roots, (), tuple(rules), STATIC, (LOOP,) * (n - 1)))
    return tuple(worlds), views_of(n)


def mobile(seed):
    """A shared deposit, alternative tagged routings, competing spends and a return."""
    rng = Random(seed)
    roots = frozenset("abc")
    states = (EMPTY, frozenset("a"), frozenset("b"))
    views = tuple(View(t, h) for t, h in zip(("split", "v0", "v1", "v0"), (0, 2, 1, 3)))
    worlds = []
    for allocation in ((1, 0), (0, 1)):
        ledger = branches(2, allocation)
        edges = tuple(frozenset((x, y) for x, y in product(states, repeat=2)
                                if x == y or rng.randrange(3) == 0) for _ in range(3))
        rules = []
        for i, view in enumerate(views):
            rotation = (frozenset("abc"[(i + seed) % 3]),)
            assets = tuple((u, rotation if u == "c0" else (frozenset(rng.sample(
                sorted(roots), 2)),)) for u, _ in ledger.stock(view.tip).live)
            rules.append(Rule((), assets))
        conflicts = (frozenset("ac" if allocation[0] else "bc"),)
        worlds.append(World(ledger, roots, conflicts, tuple(rules), frozenset(states), edges))
    return tuple(worlds), views, 1 + seed % 2, 1
