"""Exploratory inverse-budget and separation checks, added after the first matrix."""
from fractions import Fraction as Q
from itertools import combinations
import json
from math import comb, inf

from dynamics import profiles
from fixtures import branches, grid, mobile, scope_world, views_of
from obligations import minimum_budget, obstructions
from reference import subsets, traces
from transfer import transfer


def compare(worlds, views, tau, probes):
    targets = subsets(probes)
    table = {s: minimum_budget(worlds, views, tau, s) for s in targets}
    bound = max(len(w.roots) for w in worlds)
    matched, count = {}, 0
    for budget in range(bound + 1):
        rows, occurrences = traces(worlds, views, tau, budget)
        count += occurrences
        possible = {frozenset((t, q) for t, q in probes
                              if (row[t][0] < tau if q == 0 else row[t][1] >= q)) for row in rows}
        enabled = {s for s in targets if any(s <= p for p in possible)}
        for s in enabled:
            matched.setdefault(s, budget)
        if enabled:
            forbidden = obstructions(table, budget)
            reconstructed = {s for s in targets if not any(f <= s for f in forbidden)}
            if reconstructed != enabled:
                raise AssertionError((budget, forbidden, enabled))
            dynamic = profiles(worlds, views, tau, budget)
            if any(row not in rows for row in dynamic):
                raise AssertionError("unattainable history")
    if any(table[s] != matched.get(s, inf) for s in targets):
        raise AssertionError((table, matched))
    return len(targets), count


def ranks():
    """Every minimal forbidden set must be tested, possibly inside a larger window."""
    items = frozenset(range(3))
    masks = subsets(items)
    ledger = branches(3)
    views = views_of(3)
    ranks_seen, checks = {}, 0
    for n in range(1, len(masks)):
        for windows in combinations(masks[1:], n):
            if frozenset().union(*windows) != items:
                continue
            worlds = tuple(scope_world(ledger, windows, s, 3) for s in masks)
            table = {s: minimum_budget(worlds, views, 1, [(i, 1) for i in s]) for s in masks}
            for s in masks:
                direct = min(k for k in range(n + 1) if any(
                    s <= frozenset().union(*choice) for choice in combinations(windows, k)))
                if table[s] != direct:
                    raise AssertionError((windows, s, direct))
                checks += 1
            forbidden = obstructions(table, 1)
            rank = max(map(len, forbidden), default=0)
            ranks_seen[str(rank)] = ranks_seen.get(str(rank), 0) + 1
            for edge in forbidden:
                r = len(edge)
                # Restrict prices and supports to this minimal obstruction.
                restricted = tuple(tuple(int(i in w) for i in sorted(edge)) for w in windows)
                if transfer(((1,) * r,), restricted)[0] != Q(r, r - 1):
                    raise AssertionError((windows, edge))
    return dict(rank_histogram=ranks_seen, cost_comparisons=checks)


def symmetric():
    result = []
    for m, r, b in ((4, 2, 1), (4, 2, 2), (6, 3, 2), (6, 3, 3), (6, 3, 4)):
        views = list(combinations(range(m), r))
        rows = tuple(tuple(int(bool(set(v) & set(c))) for v in views)
                     for c in combinations(range(m), b))
        gamma = transfer(((1,) * len(views),), rows)[0]
        exact = Q(comb(m, r), comb(m, r) - comb(m - b, r))
        first = min(k for k in range(m + 1) if any(
            all(set(c) & set(v) for v in views) for c in combinations(range(m), k)))
        if gamma != exact or first != m - r + 1:
            raise AssertionError((m, r, b, gamma, first))
        result.append(dict(domains=m, scope_size=r, budget=b, full_cost=first, factor=str(gamma)))
    return result


def run():
    probes = ((0, 0), (1, 1), (1, 2), (2, 1), (3, 0))
    checks = [compare(*mobile(seed)[:3], probes) for seed in range(24)]
    for shared in (False, True):
        for pooled in (False, True):
            worlds, views = grid(2, 2, shared, pooled)
            checks.append(compare(worlds, views, 1, [(t, 1) for t in range(4)]))
    return dict(inverse_budget_cases=sum(n for n, _ in checks),
                trace_occurrences_across_budgets=sum(n for _, n in checks),
                fixtures=len(checks), local=ranks(), symmetric=symmetric(), disagreements=0)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
