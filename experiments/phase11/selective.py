"""Least-cost staggered replacement under nonreturning, independently renewable lanes."""
from containment import nat


def minimum(prices, quorum, persistent, loads):
    """Return cost and (start time, renewed lane IDs) for each paid segment."""
    n = len(prices)
    if (not n or not loads or not all(map(nat, prices)) or not all(map(nat, loads))
            or not nat(quorum) or not 1 <= quorum <= n or not nat(persistent)):
        raise ValueError("renewal inputs")
    k = quorum - persistent
    order = sorted(range(n), key=lambda i: (prices[i], i))
    prefix = [0]
    for i in order:
        prefix.append(prefix[-1] + prices[i])
    best = {0: (0, ())}
    for end in range(1, len(loads) + 1):
        demand = 0
        choices = []
        for start in range(end - 1, -1, -1):
            demand += loads[start]
            if demand >= k:
                break
            if start == 0:
                choices.append((0, ()))
            elif start in best:
                cost, path = best[start]
                count = n - k + 1 + demand
                choices.append((cost + prefix[count], path + ((start, tuple(order[:count])),)))
        if choices:
            best[end] = min(choices, key=lambda x: (x[0], len(x[1]), x[1]))
    return best.get(len(loads))
