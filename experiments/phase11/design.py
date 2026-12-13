"""Co-design for a fixed committee. A root disables or controls every incident lane."""
from itertools import combinations
from containment import nat


def coverage(lanes):
    if (not lanes or not all(type(x) is frozenset and x for x in lanes)):
        raise ValueError("unbound lane")
    # Each union is a distinct set of lanes. Retain its least root cost.
    costs = {frozenset(): 0}
    for root in sorted(frozenset().union(*lanes)):
        effect = frozenset(i for i, lane in enumerate(lanes) if root in lane)
        for active, cost in tuple(costs.items()):
            target = active | effect
            costs[target] = min(costs.get(target, cost + 1), cost + 1)
    return tuple(max(len(s) for s, k in costs.items() if k <= b)
                 for b in range(len(lanes) + 1))


def quorums(lanes, bad, outage, peak):
    if not all(map(nat, (bad, outage, peak))):
        raise ValueError("resource budget")
    g = coverage(lanes)
    n = len(lanes)
    return tuple(range(1 + g[min(n, bad)] + peak, 1 + n - g[min(n, outage)]))


def placements():
    # Hypothetical labels, never attestations of real independence.
    options = [(i, i, i) for i in range(4)]
    options += [(i, (i + 1) % 4, (i + 2) % 4) for i in range(4)]
    lanes = [frozenset((f"site:{i}", f"admin:{j}", f"family:{k}"))
             for i, j, k in options]
    for ids in combinations(range(8), 4):
        yield ids, tuple(lanes[i] for i in ids)
