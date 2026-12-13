"""Finite synthetic correspondence certificate. No deployment or transaction interface."""
from dataclasses import dataclass
from math import inf


@dataclass(frozen=True)
class Asset:
    name: str
    value: int
    event: tuple


@dataclass(frozen=True)
class Stage:
    hours: int
    governance: tuple
    assets: tuple


@dataclass(frozen=True)
class Model:
    roots: frozenset
    states: frozenset
    edges: tuple
    stages: tuple
    threshold: int


def require(ok, message):
    if not ok:
        raise ValueError(message)


def natural(value):
    return type(value) is int and value >= 0


def label(value):
    return type(value) is str and bool(value.strip())


def event_valid(event, roots):
    return type(event) is tuple and all(type(c) is frozenset and c <= roots for c in event)


def validate(m):
    require(type(m) is Model, "model")
    require(type(m.roots) is frozenset and m.roots and all(map(label, m.roots)), "roots")
    require(type(m.states) is frozenset and m.states and all(
        type(f) is frozenset and f <= m.roots for f in m.states), "states")
    require(type(m.stages) is tuple and len(m.stages) >= 2
            and type(m.edges) is tuple and len(m.edges) == len(m.stages)-1, "horizon")
    require(natural(m.threshold) and m.threshold > 0, "threshold")
    for e in m.edges:
        require(type(e) is frozenset and all(type(pair) is tuple and len(pair) == 2
                and all(type(f) is frozenset and f in m.states for f in pair)
                for pair in e), "edges")
        require(all((f, f) in e for f in m.states), "self loops")
    for s in m.stages:
        require(type(s) is Stage and natural(s.hours)
                and event_valid(s.governance, m.roots) and type(s.assets) is tuple, "stage")
        require(all(type(a) is Asset and label(a.name) and natural(a.value)
                    and event_valid(a.event, m.roots) for a in s.assets), "asset")
        require(len({a.name for a in s.assets}) == len(s.assets), "duplicate asset")
    require(sum(s.hours for s in m.stages) > 0, "clock")
    return m


def image(f, mapping):
    return frozenset(mapping[r] for r in f)


def entails(concrete, abstract, mapping):
    # This finite clause condition is equivalent to universal implication
    # on root sets for monotone DNF. Empty clauses and families are distinct.
    return all(any(b <= image(c, mapping) for b in abstract) for c in concrete)


def certificate(concrete, abstract, mapping):
    validate(concrete)
    validate(abstract)
    require(type(mapping) is dict and mapping.keys() == concrete.roots
            and all(label(v) and v in abstract.roots for v in mapping.values()), "root map")
    require(len(concrete.stages) == len(abstract.stages), "horizon mismatch")
    require(concrete.threshold == abstract.threshold, "threshold mismatch")
    require(all(image(f, mapping) in abstract.states for f in concrete.states), "state image")
    for ce, ae in zip(concrete.edges, abstract.edges):
        require(all((image(f, mapping), image(g, mapping)) in ae for f, g in ce), "edge image")
    for cs, ms in zip(concrete.stages, abstract.stages):
        require(cs.hours == ms.hours, "clock mismatch")
        ca, ma = {a.name: a for a in cs.assets}, {a.name: a for a in ms.assets}
        require(ca.keys() == ma.keys(), "asset identities")
        require(all(ca[k].value == ma[k].value for k in ca), "asset value")
        require(entails(cs.governance, ms.governance, mapping), "governance implication")
        require(all(entails(ca[k].event, ma[k].event, mapping) for k in ca), "asset implication")
    return True


def cut(event, f):
    return min((len(c-f) for c in event), default=inf)


def rewards(s, f, threshold):
    whole = s.governance + tuple(c for a in s.assets for c in a.event)
    k = cut(whole, f)
    return (k, s.hours * int(k < threshold),
            s.hours * sum(a.value for a in s.assets if cut(a.event, f) < threshold))


def extrema(m):
    """Exact stage-local dynamic program; all states are initially available."""
    validate(m)
    prev = {f: (inf, *rewards(m.stages[0], f, m.threshold)[1:]) for f in m.states}
    for s, edges in zip(m.stages[1:], m.edges):
        nxt = {}
        for f in m.states:
            preds = [prev[g] for g in prev if (g, f) in edges]
            if preds:
                k, d, w = rewards(s, f, m.threshold)
                nxt[f] = (min(k, min(x[0] for x in preds)),
                          d + max(x[1] for x in preds), w + max(x[2] for x in preds))
        prev = nxt
    return min(x[0] for x in prev.values()), max(x[1] for x in prev.values()), max(x[2] for x in prev.values())


def transfer(concrete, abstract, mapping):
    """Return conditional finite-model bounds only after the certificate passes."""
    certificate(concrete, abstract, mapping)
    c, a = extrema(concrete), extrema(abstract)
    if not (a[0] <= c[0] and c[1] <= a[1] and c[2] <= a[2]):
        raise AssertionError("proved bound violated")
    return c, a
