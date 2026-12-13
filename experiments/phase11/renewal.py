"""Exact boundary scheduling for irreversible, synchronous global refresh."""
from containment import nat


def windows(worlds):
    """Return inclusive ranges of eligible refresh boundaries, including empty ones."""
    if not worlds:
        raise ValueError("no histories")
    n = len(worlds[0][0])
    result = set()
    for loads, targets in worlds:
        if (not n or len(loads) != n or len(targets) != n
                or not all(map(nat, loads)) or not all(map(nat, targets))):
            raise ValueError("misaligned opportunity profiles")
        for t, required in enumerate(targets):
            obtained = 0
            for s in range(t, -1, -1):
                obtained += loads[s]
                if obtained >= required:
                    result.add((s + 1, t))
                    break
    return n, tuple(sorted(result, key=lambda x: (x[1], x[0])))


def cheapest(n, obligations, prices):
    """DAG over successive chosen boundaries. Node n is a free terminal sentinel."""
    if (not nat(n) or not n or len(prices) != n - 1 or not all(map(nat, prices))
            or any(not nat(l) or not nat(r) or not 1 <= l <= r + 1 or r >= n
                   for l, r in obligations)):
        raise ValueError("timing problem")
    if any(l > r for l, r in obligations):
        return None
    best = {0: (0, ())}
    for nxt in range(1, n + 1):
        choices = []
        for last, (cost, path) in best.items():
            if any(last < l and r < nxt for l, r in obligations):
                continue
            if nxt == n:
                choices.append((cost, path))
            else:
                choices.append((cost + prices[nxt - 1], path + (nxt,)))
        if choices:
            # Minimize cost first, then count and lexicographic order.
            best[nxt] = min(choices, key=lambda t: (t[0], len(t[1]), t[1]))
    return best.get(n)


def unit_certificate(obligations):
    """A feasible stabbing set and equally many pairwise disjoint witnesses."""
    chosen, witnesses = [], []
    for l, r in sorted(obligations, key=lambda w: w[1]):
        if l > r:
            return None
        if not chosen or chosen[-1] < l:
            chosen.append(r)
            witnesses.append((l, r))
    return tuple(chosen), tuple(witnesses)


def threshold_for(n, quorum, persistent, unavailable):
    """Return residual demand only if the declared honest outage profile can serve."""
    if (not all(map(nat, (n, quorum, persistent, unavailable)))
            or not 1 <= quorum <= n - unavailable):
        raise ValueError("honest quorum unavailable")
    return max(0, quorum - persistent)


def feedback(worlds, prices, signals):
    """Minimum worst-case cost using only public signal prefixes available before capture."""
    n, _ = windows(worlds)
    if (len(signals) != len(worlds) or any(len(s) != n for s in signals)
            or len(prices) != n - 1 or not all(map(nat, prices))):
        raise ValueError("information structure")

    from functools import lru_cache
    from math import inf

    def split(indices, t):
        groups = {}
        for i in indices:
            groups.setdefault(signals[i][t], []).append(i)
        return tuple(tuple(g) for g in groups.values())

    @lru_cache(None)
    def value(indices, t, start):
        options = []
        for reset in ((False, True) if t else (False,)):
            s = t if reset else start
            if any(sum(worlds[i][0][s:t+1]) >= worlds[i][1][t] for i in indices):
                continue
            future = [] if t + 1 == n else [
                value(g, t + 1, s) for g in split(indices, t + 1)]
            if any(cost == inf for cost, _ in future):
                continue
            cost = (prices[t - 1] if reset else 0) + max((v for v, _ in future), default=0)
            steps = ((tuple(signals[indices[0]][:t+1]),) if reset else ())
            options.append((cost, steps + tuple(k for _, child in future for k in child)))
        return min(options, key=lambda x: (x[0], len(x[1])), default=(inf, ()))

    roots = [value(g, 0, 0) for g in split(range(len(worlds)), 0)]
    if any(cost == inf for cost, _ in roots):
        return None
    return max(v for v, _ in roots), tuple(k for _, child in roots for k in child)


def reuse_floor(weights, versions, quorum, persistent):
    """Optimal worst exposure with freely selectable reusable versions and unit loads."""
    if (not weights or not all(map(nat, weights)) or not nat(versions) or not versions
            or not nat(quorum) or not quorum or not nat(persistent)):
        raise ValueError("recycling problem")
    r = max(0, quorum - persistent - 1)
    debt = max(0, len(weights) - versions * r)
    # Place the first r calls and cheapest unavoidable exposures on version 0.
    # Give other versions at most r uses apiece.
    order = sorted(range(r, len(weights)), key=lambda i: (weights[i], i))
    exposed = set(order[:debt])
    plan, used = [], 0
    for t in range(len(weights)):
        if t < r or t in exposed:
            plan.append(0)
        else:
            plan.append(1 + used // r)
            used += 1
    return sum(weights[i] for i in exposed), tuple(plan)
