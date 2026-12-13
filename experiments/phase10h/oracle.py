"""Independent exhaustive residual subset and full-trace oracle."""
from itertools import combinations, product
from math import inf


def brute_cut(event, roots, prior):
    remaining = sorted(roots-prior)
    for size in range(len(remaining)+1):
        for added in combinations(remaining, size):
            augmented = prior.union(added)
            if any(all(r in augmented for r in clause) for clause in event):
                return size
    return inf


def brute(m):
    values = []
    for trace in product(m.states, repeat=len(m.stages)):
        if any((trace[t-1], trace[t]) not in e for t, e in enumerate(m.edges, 1)):
            continue
        cuts, hours, sats = [], 0, 0
        for t, (s, f) in enumerate(zip(m.stages, trace)):
            g = brute_cut(s.governance, m.roots, f)
            assets = [(a.value, brute_cut(a.event, m.roots, f)) for a in s.assets]
            k = min([g]+[a[1] for a in assets])
            if t:
                cuts.append(k)
            if k < m.threshold:
                hours += s.hours
            for value, k_asset in assets:
                if k_asset < m.threshold:
                    sats += s.hours*value
        values.append((min(cuts), hours, sats))
    if not values:
        raise ValueError("no traces")
    return (min(v[0] for v in values), max(v[1] for v in values),
            max(v[2] for v in values)), len(values)
