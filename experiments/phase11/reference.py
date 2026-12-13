"""Small independent forward and schedule references. No inverse-model imports."""
from itertools import combinations, product
from math import inf


def pick(items, limit):
    xs = sorted(items)
    return tuple(frozenset(c) for k in range(min(limit, len(xs)) + 1)
                 for c in combinations(xs, k))


def forward(m, limit=None):
    """Explore every slot's learned subset including idling and redundant captures."""
    n = len(m.probes)
    table = {s: inf for s in pick(range(n), n)}
    if limit is None:
        limit = len(m.roots)
    maxima = [None] * (limit + 1)
    histories = 0
    moves = [pick([tok.key for tok in m.tokens if t in tok.slots], c)
             for t, c in enumerate(m.capacities)]
    for bad in pick(m.roots, limit):
        if any(not (bad & scope) for scope in m.conflicts):
            continue
        permanent = m.known.union(tok.key for tok in m.tokens if tok.roots & bad)
        for captures in product(*moves):
            histories += 1
            learned = permanent
            records = []
            for new in captures:
                learned = learned | new
                records.append(learned)
            hits = frozenset(i for i, p in enumerate(m.probes)
                             if any(all(key in records[due] for key, due in path)
                                    for path in p.paths))
            for s in table:
                if s <= hits and table[s] > len(bad):
                    table[s] = len(bad)
            value = sum(m.probes[i].weight for i in hits)
            for b in range(len(bad), limit + 1):
                if maxima[b] is None or maxima[b] < value:
                    maxima[b] = value
    return table, maxima, histories


def schedules(worlds, prices):
    """Enumerate all resets and accrue uncompensated load since the last reset."""
    candidates = []
    for selected in pick(range(1, len(prices) + 1), len(prices)):
        admissible = True
        for loads, thresholds in worlds:
            accumulated = 0
            for t, load in enumerate(loads):
                if t in selected:
                    accumulated = 0
                accumulated += load
                if accumulated >= thresholds[t]:
                    admissible = False
        if admissible:
            candidates.append((sum(prices[j - 1] for j in selected), tuple(sorted(selected))))
    return min(candidates, key=lambda x: (x[0], len(x[1]), x[1]), default=None)


def honest_service(m, current):
    """Every probe has a declared path available to a legitimate actor."""
    return all(any(all(key in current[deadline] for key, deadline in path)
                   for path in p.paths) for p in m.probes)


def policies(worlds, prices, signals):
    """Enumerate binary actions at each distinct noninitial observation prefix."""
    nodes = {tuple(s[:i]) for s in signals for i in range(2, len(s) + 1)}
    best = None
    for policy in pick(nodes, len(nodes)):
        costs = []
        for (loads, targets), report in zip(worlds, signals):
            spent, total = 0, 0
            for t in range(len(loads)):
                if tuple(report[:t+1]) in policy:
                    spent += prices[t-1]
                    total = 0
                total += loads[t]
                if total >= targets[t]:
                    break
            else:
                costs.append(spent)
        if len(costs) == len(worlds):
            score = max(costs)
            if best is None or score < best:
                best = score
    return best


def realized(plan, weights, q, b):
    """A mobile visitor takes the first missing authority in the current version."""
    memory = set()
    amount = 0
    for v, w in zip(plan, weights):
        for lane in range(b, q):
            if (v, lane) not in memory:
                memory.add((v, lane))
                break
        if all((v, lane) in memory for lane in range(b, q)):
            amount += w
    return amount


def all_reuses(weights, d, q, b):
    return min(realized(plan, weights, q, b)
               for plan in product(range(d), repeat=len(weights)))
