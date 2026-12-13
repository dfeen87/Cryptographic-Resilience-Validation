"""Invert exposure requirements to persistent-domain budgets without enumerating worlds' paths."""
from itertools import combinations
from math import inf

from dynamics import diagnoses, validate
from ledger import View, natural


def minimal(sets):
    family = set(sets)
    return {s for s in family if not any(t < s for t in family)}


def both(left, right):
    """Minimal generators of the intersection of two upward-closed families."""
    return minimal(a | b for a in left for b in right)


def triggered(event, state, tau):
    # Fewer than tau missing roots iff every tau-subset of the remainder is hit.
    return minimal(hit for c in event for hit in diagnoses(
        tuple(frozenset(sub) for sub in combinations(sorted(c - state), tau))
        if tau <= len(c - state) else ()))


def required(rule, live, state, tau, level):
    """Level 0 asks for the stage alarm. Positive levels ask for at least that much tag."""
    if level is None:
        return {frozenset()}
    if level == 0:
        whole = rule.governance + tuple(c for _, ev in rule.assets for c in ev)
        return triggered(whole, state, tau)
    # Each key is a guaranteed amount, capped at the requested level.
    partial = {0: {frozenset()}}
    for u, ev in rule.assets:
        tag = live[u].tag
        if not tag:
            continue
        cause = triggered(ev, state, tau)
        nxt = partial.copy()
        for amount, choices in partial.items():
            target = min(level, amount + tag)
            nxt[target] = minimal(nxt.get(target, set()) | both(choices, cause))
        partial = nxt
    return partial.get(level, set())


def minimum_budget(worlds, views, tau, probes):
    """Minimum persistent budget for joint probes on a *complete* admissible trace."""
    if (not natural(tau) or type(views) is not tuple or len(views) < 2
            or any(type(v) is not View for v in views)
            or not sum(natural(v.hours) for v in views)):
        raise ValueError("threshold or horizon")
    demand = {}
    for t, q in probes:
        if natural(t) >= len(views):
            raise ValueError("probe index")
        demand[t] = max(natural(q), demand.get(t, 0))
    best = inf
    for w in worlds:
        validate(w, views)
        initial = diagnoses(w.conflicts)
        prev = {s: initial for s in w.states}
        for t, (v, rule) in enumerate(zip(views, w.rules)):
            live = dict(w.ledger.stock(v.tip).live)
            nxt = {}
            for s in w.states:
                incoming = initial if t == 0 else minimal(
                    b for f in prev if (f, s) in w.edges[t - 1] for b in prev[f])
                if incoming:
                    need = required(rule, live, s, tau, demand.get(t))
                    nxt[s] = both(incoming, need)
            prev = nxt
        best = min(best, min((len(b) for family in prev.values() for b in family), default=inf))
    return best


def obstructions(costs, budget):
    """Require a complete cost table including the empty set for this finite audit."""
    natural(budget)
    universe = frozenset().union(*costs)
    if len(costs) != 2**len(universe):
        raise ValueError("incomplete cost table")
    if costs[frozenset()] > budget:
        raise ValueError("no coherent history")
    return minimal(s for s, cost in costs.items() if cost > budget)
