"""Inverse calculation for finite histories. No cryptographic or wallet operations."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
from math import inf


def nat(x):
    return type(x) is int and x >= 0


def name(x):
    return type(x) is str and bool(x.strip())


def powerset(items):
    seq = tuple(sorted(items))
    for size in range(len(seq) + 1):
        yield from (frozenset(xs) for xs in combinations(seq, size))


@dataclass(frozen=True)
class Token:
    key: str
    roots: frozenset  # any one persistent root supplies this capability
    slots: frozenset  # possible times of mobile acquisition


@dataclass(frozen=True)
class Probe:
    at: int
    weight: int
    paths: tuple  # alternatives of conjunctive (token key, latest acquisition time) pairs


@dataclass(frozen=True)
class System:
    capacities: tuple
    roots: frozenset
    tokens: tuple
    known: frozenset
    conflicts: tuple
    probes: tuple

    def __post_init__(self):
        n = len(self.capacities)
        if not (type(self.capacities) is tuple and n and all(map(nat, self.capacities))
                and type(self.roots) is frozenset and all(map(name, self.roots))
                and type(self.tokens) is tuple and type(self.probes) is tuple and self.probes):
            raise ValueError("history domain")
        keys = set()
        for tok in self.tokens:
            if not (type(tok) is Token and name(tok.key) and tok.key not in keys
                    and type(tok.roots) is frozenset and tok.roots <= self.roots
                    and type(tok.slots) is frozenset and all(nat(t) and t < n for t in tok.slots)):
                raise ValueError("token")
            keys.add(tok.key)
        if not (type(self.known) is frozenset and self.known <= keys
                and type(self.conflicts) is tuple
                and all(type(c) is frozenset and c <= self.roots for c in self.conflicts)):
            raise ValueError("prior or evidence")
        for p in self.probes:
            if not (type(p) is Probe and nat(p.at) and p.at < n and nat(p.weight)
                    and type(p.paths) is tuple):
                raise ValueError("probe")
            for path in p.paths:
                if type(path) is not tuple or not all(
                    type(u) is tuple and len(u) == 2 and u[0] in keys and nat(u[1])
                    and u[1] <= p.at for u in path
                ):
                    raise ValueError("path or deadline")


def minimal(items):
    family = set(items)
    return frozenset(x for x in family if not any(y < x for y in family))


@lru_cache(maxsize=4096)
def transversals(scopes):
    """Minimal persistent explanations. Empty scope makes the formula infeasible."""
    ans = frozenset([frozenset()])
    for scope in sorted(scopes, key=lambda s: (len(s), sorted(s))):
        ans = minimal(y for x in ans for y in (
            [x] if x & scope else [x | {r} for r in scope]))
        if not ans:
            break
    return ans


@lru_cache(maxsize=8192)
def hall_scopes(requirements, capacities):
    """Compile minimal deficient token sets into persistent-domain obligations.

    requirements is a tuple of (persistent suppliers, eligible slots) pairs.
    Disjoint time components cannot share a minimal Hall obstruction.
    """
    todo = set(range(len(requirements)))
    scopes = set()
    while todo:
        group = {todo.pop()}
        times = set(requirements[next(iter(group))][1])
        while True:
            linked = {i for i in todo if requirements[i][1] & times}
            if not linked:
                break
            todo -= linked
            group |= linked
            for i in linked:
                times.update(requirements[i][1])
        obstructions = []
        for part in powerset(group):
            if not part or any(c <= part for c in obstructions):
                continue
            slots = set().union(*(requirements[i][1] for i in part))
            if sum(capacities[t] for t in slots) < len(part):
                obstructions.append(part)
                scopes.add(frozenset().union(*(requirements[i][0] for i in part)))
    return minimal(scopes)


def route_obligations(model, paths):
    # A token acquired once satisfies every later use. Earliest use is binding.
    due = {}
    for path in paths:
        for key, t in path:
            if key not in model.known:
                due[key] = min(due.get(key, t), t)
    req = tuple((tok.roots, frozenset(s for s in tok.slots if s <= due[tok.key]))
                for tok in model.tokens if tok.key in due)
    return minimal(hall_scopes(req, model.capacities) | frozenset(model.conflicts))


def causes(model, wanted):
    indices = sorted(set(wanted))
    if not all(nat(i) and i < len(model.probes) for i in indices):
        raise ValueError("probe index")
    options = [model.probes[i].paths for i in indices]
    return minimal(b for paths in product(*options)
                   for b in transversals(route_obligations(model, paths)))


def costs(model):
    """Infinity means no realizing history. Always check the empty request first."""
    return {s: min(map(len, causes(model, s)), default=inf)
            for s in powerset(range(len(model.probes)))}


def exposure(model, table, budget):
    if not nat(budget) or table[frozenset()] > budget:
        raise ValueError("no admissible history or invalid budget")
    return max(sum(model.probes[i].weight for i in s) for s, k in table.items() if k <= budget)


def contained(table, budget):
    if not nat(budget) or table[frozenset()] > budget:
        raise ValueError("no admissible history or invalid budget")
    return all(k > budget for s, k in table.items() if len(s) == 1)
