"""Exploratory one-shot experiment with private uniform bits and linear observations."""
from itertools import product
from math import inf

from containment import nat, powerset


def rank(rows):
    """Binary row rank. A nonnegative integer is a row of GF(2) coefficients."""
    basis = {}
    for v in rows:
        if not nat(v):
            raise ValueError("binary mask")
        while v:
            pivot = v.bit_length()
            if pivot not in basis:
                basis[pivot] = v
                break
            v ^= basis[pivot]
    return len(basis)


def deficit(tokens, capacities):
    """Number of requirements outside any maximum mobile matching."""
    return max(len(group) - sum(capacities[t] for t in set().union(*(
        tokens[i].slots for i in group))) for group in powerset(range(len(tokens))))


def terminal(model, budget, masks=None, public=()):
    """Minimum unknown bits. One final declared route, common deadline, one attempt.

    With no masks each distinct token is one independent bit. With masks,
    any captured or public parity may help, even outside the selected path.
    """
    n = len(model.capacities)
    if (not nat(budget) or len(model.probes) != 1 or model.probes[0].at != n - 1
            or any(t != n - 1 for path in model.probes[0].paths for _, t in path)):
        raise ValueError("requires one terminal decision")
    tokens = {t.key: t for t in model.tokens}
    if masks is None:
        if public:
            raise ValueError("provide masks with public observations")
    elif (set(masks) != set(tokens) or not all(map(nat, masks.values()))
          or type(public) is not tuple or not all(map(nat, public))):
        raise ValueError("incomplete binary observations")
    optimum = inf
    feasible = False
    for bad in powerset(model.roots):
        if len(bad) > budget or any(not bad & scope for scope in model.conflicts):
            continue
        feasible = True
        prior = model.known.union(t.key for t in model.tokens if t.roots & bad)
        for path in model.probes[0].paths:
            need = {k for k, _ in path} - prior
            if masks is None:
                optimum = min(optimum, deficit([tokens[k] for k in need], model.capacities))
                continue
            for mobile in powerset(tokens.keys() - prior):
                if deficit([tokens[k] for k in mobile], model.capacities):
                    continue
                obs = public + tuple(masks[k] for k in prior | mobile)
                full = obs + tuple(masks[k] for k in need)
                optimum = min(optimum, rank(full) - rank(obs))
    if not feasible:
        raise ValueError("no admissible history")
    return optimum
