"""Evidence-consistent scenarios and exact, finite adverse trace frontiers."""
from dataclasses import dataclass
from itertools import combinations
from math import inf

from ledger import Ledger, View, label, natural


def diagnoses(conflicts):
    """Inclusion-minimal persistent sets hitting all mismatching report scopes."""
    choices = {frozenset()}
    for scope in conflicts:
        candidates = {b | {r} for b in choices for r in scope}
        choices = {b for b in candidates if not any(c < b for c in candidates)}
    return choices


def joint_cut(event, conflicts, prior):
    """Additional domains to explain discrepancies AND trigger an event, once each."""
    best = inf
    for clause in event:
        base = prior | clause
        unmet = (scope for scope in conflicts if not scope & base)
        for hit in diagnoses(unmet):
            best = min(best, len(clause - prior) + len(hit))
    return best


def persistent_sets(roots, conflicts, budget):
    """Minimal explanations alone can miss harmful supersets."""
    for b in diagnoses(conflicts):
        other = sorted(roots - b)
        for n in range(min(budget - len(b), len(other)) + 1):
            for extra in combinations(other, n):
                yield b.union(extra)


@dataclass(frozen=True)
class Rule:
    governance: tuple
    assets: tuple  # (live name, monotone DNF)


@dataclass(frozen=True)
class World:
    ledger: Ledger
    roots: frozenset
    conflicts: tuple
    rules: tuple
    states: frozenset
    edges: tuple


def validate(world, views):
    r = world.roots
    if type(r) is not frozenset or not r or not all(map(label, r)):
        raise ValueError("root universe")

    def family(ev):
        return type(ev) is tuple and all(type(x) is frozenset and x <= r for x in ev)

    if not family(world.conflicts):
        raise ValueError("conflict scopes")
    if (type(world.states) is not frozenset or not world.states
            or any(type(f) is not frozenset or not f <= r for f in world.states)):
        raise ValueError("states")
    if (len(world.rules) != len(views) or len(world.edges) != len(views) - 1
            or any(type(edges) is not frozenset or any(
                type(e) is not tuple or len(e) != 2 or any(s not in world.states for s in e)
                for e in edges) for edges in world.edges)):
        raise ValueError("transition system")
    for view, rule in zip(views, world.rules):
        live = dict(world.ledger.stock(view.tip).live)
        if (not family(rule.governance) or len(rule.assets) != len(live)
                or {u for u, _ in rule.assets} != live.keys()
                or not all(family(ev) for _, ev in rule.assets)):
            raise ValueError("event coverage")


def stage(live, rule, prior, threshold):
    def cut(ev):
        return min((len(c - prior) for c in ev), default=inf)

    whole, amount = cut(rule.governance), 0
    for name, event in rule.assets:
        k = cut(event)
        whole = min(whole, k)
        if k < threshold:
            amount += live[name].tag
    return whole, amount


def frontier(rows):
    """Keep lower cuts and higher tagged exposures, separately at every time."""
    def dominates(p, q):
        return all(a <= b and x >= y for (a, x), (b, y) in zip(p, q))

    kept = set()
    for row in rows:
        if not any(dominates(p, row) for p in kept):
            kept = {p for p in kept if not dominates(row, p)}
            kept.add(row)
    return kept


def profiles(worlds, views, threshold, budget):
    """Each returned row is attainable. Never switch world or diagnosis mid-trace."""
    natural(budget)
    if (not natural(threshold) or type(views) is not tuple or len(views) < 2
            or any(type(v) is not View or not label(v.tip) for v in views)
            or not sum(natural(v.hours) for v in views)):
        raise ValueError("threshold or horizon")
    rows = set()
    for world in worlds:
        validate(world, views)
        stocks = [dict(world.ledger.stock(v.tip).live) for v in views]
        for fixed in set(persistent_sets(world.roots, world.conflicts, budget)):
            # The mobile component is separate from the persistent budget.
            prev = {s: {()} for s in world.states}
            for t, rule in enumerate(world.rules):
                nxt = {}
                for s in world.states:
                    value = stage(stocks[t], rule, fixed | s, threshold)
                    parents = [s] if not t else [
                        f for f in prev if (f, s) in world.edges[t - 1]]
                    if parents:
                        nxt[s] = frontier(p + (value,) for f in parents for p in prev[f])
                prev = nxt
            rows.update(p for ps in prev.values() for p in ps)
    if not rows:
        raise ValueError("no coherent history")
    return frontier(rows)


def objectives(rows, views, threshold):
    """CSTRAT indexing. Rows must have been built at this threshold and horizon."""
    if not rows or any(len(row) != len(views) for row in rows):
        raise ValueError("history domain")
    return (min(k for row in rows for k, _ in row[1:]),
            max(sum(v.hours for v, (k, _) in zip(views, row) if k < threshold)
                for row in rows),
            max(sum(v.hours * amount for v, (_, amount) in zip(views, row))
                for row in rows))
