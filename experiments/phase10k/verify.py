"""Reproduce the prospective matrix and the exploratory grid. No network or SDK."""
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
from math import inf
from pathlib import Path
from random import Random
import sys

import reference as ref
from dynamics import joint_cut, objectives, persistent_sets, profiles
from fixtures import branches, grid, mobile, scope_world, views_of
from ledger import allocations
from transfer import transfer

# Isolate the historical 10H experiment and leave its sources untouched.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase10h"))
import correspondence as h
import campaign as historical


def same(x, y, context):
    if x != y:
        raise AssertionError((context, x, y))


def antichains(roots):
    subsets = ref.subsets(roots)
    for k in range(len(subsets) + 1):
        for family in combinations(subsets, k):
            if not any(x < y for x in family for y in family):
                yield family


def audit_h():
    report = historical.run()
    digest = sha256((json.dumps(report, sort_keys=True, indent=2) + "\n").encode()).hexdigest()
    same(digest, "561e36411a8c2dc0d7be1eed53476e6d369fc83a3a1fa4eb5aab5e29a8e37f70", "10H")
    stages = 0
    for seed in historical.SEEDS:
        rng = Random(seed)
        for i in range(32):
            c, m, _ = historical.fixture(rng, i)
            for model in (c, m):
                direct = min(h.rewards(s, f, model.threshold)[0]
                             for s in model.stages[1:] for f in model.states)
                same(direct, h.extrema(model)[0], ("J1", seed, i))
                stages += 1
    concrete = frozenset("abc")
    tested = accepted = priors = 0
    for target in ("xy", "xyz"):
        abstract = frozenset(target)
        for image in product(target, repeat=3):
            mapping = dict(zip("abc", image))
            for ce, ae in product(antichains(concrete), antichains(abstract)):
                ok = h.entails(ce, ae, mapping)
                truth, ordered = True, True
                for f in ref.subsets(concrete):
                    g = frozenset(mapping[r] for r in f)
                    truth &= not any(c <= f for c in ce) or any(a <= g for a in ae)
                    ordered &= ref.residual(abstract, ae, g) <= ref.residual(concrete, ce, f)
                    priors += 1
                same((truth, ordered), (ok, ok), (ce, ae, mapping))
                tested += 1
                accepted += int(ok)
    return dict(digest=digest, model_J1_checks=stages, predicate_map_cases=tested,
                accepted=accepted, prior_checks=priors)


def accounting():
    cases = routings = 0
    for caps in product(range(3), range(3), range(3), range(2), range(2)):
        if not 1 <= sum(caps) <= 6:
            continue
        for tag in range(sum(caps) + 1):
            got = list(allocations(caps, tag))
            expected = ref.permuted_units(caps, tag)
            same((set(got), len(got)), (expected, len(expected)), (caps, tag))
            cases += 1
            routings += len(got)
    return dict(capacity_tag_cases=cases, distinct_routings=routings)


def vector(s, n):
    return tuple(int(i in s) for i in range(n))


def project(family, window):
    return {s & window for s in family}


def measured(worlds, views, threshold, budget):
    rows, count = ref.traces(worlds, views, threshold, budget)
    got = profiles(worlds, views, threshold, budget)
    same(got, ref.maximal(rows), "attainable frontier")
    values = [(min(r[0] for r in row[1:]),
               sum(v.hours for v, (k, _) in zip(views, row) if k < threshold),
               sum(v.hours * r[1] for v, r in zip(views, row))) for row in rows]
    same(objectives(got, views, threshold),
         (min(x[0] for x in values), max(x[1] for x in values), max(x[2] for x in values)),
         "extrema")
    return rows, count


def cover_families():
    n = 3
    full = frozenset(range(n))
    sets = ref.subsets(full)
    ledger = branches(n)
    views = views_of(n)
    families = scenarios = checked = projections = traces = 0
    histogram = {}
    for size in range(1, len(sets)):
        for windows in combinations(sets[1:], size):
            if frozenset().union(*windows) != full:
                continue
            families += 1
            worlds = tuple(scope_world(ledger, windows, s, n) for s in sets)
            for budget in range(4):
                for w in worlds:
                    expected = ref.possible(w.roots, w.conflicts, budget)
                    got = set(persistent_sets(w.roots, w.conflicts, budget))
                    same(got, expected, ("persistent", windows, budget))
                    scenarios += 1
                rows, count = measured(worlds, views, 1, budget)
                traces += count
                supports = {frozenset(i for i, (_, x) in enumerate(row) if x) for row in rows}
                admitted = {s for s in sets if any(
                    s <= frozenset().union(*cover)
                    for cover in combinations(windows, min(size, budget)))}
                same(supports, admitted, "unions of windows")
                output = tuple(sorted(vector(s, n) for s in supports))
                demand = (vector(full, n),)
                factor, _ = transfer(demand, output)
                same(factor, ref.factor(demand, output), ("vertex", windows, budget))
                checked += 1
                if budget == 1:
                    for window in windows:
                        same(project(supports, window), project(sets, window), "window")
                        projections += 1
                    tight, _ = transfer(demand, tuple(vector(w, n) for w in windows))
                    same(factor, tight, "sharp fractional cover")
                    histogram[str(factor)] = histogram.get(str(factor), 0) + 1
    return dict(covering_families=families, diagnosis_budget_cases=scenarios,
                trace_occurrences=traces, vertex_comparisons=checked,
                complete_window_projections=projections, one_domain_factors=histogram)


def uniform():
    rows = []
    for n in range(1, 7):
        full = frozenset(range(n))
        masks = ref.subsets(full)
        for k in range(1, n + 1):
            accepted = {f for f in masks if len(f) <= k}
            windows = [f for f in masks if len(f) == k]
            for w in windows:
                same(project(accepted, w), project(masks, w), ("projection", n, k))
            gamma, (proof,) = transfer((vector(full, n),), tuple(vector(w, n) for w in windows))
            same(gamma, Fraction(n, k), ("n/k", n, k))
            rows.append(dict(n=n, k=k, factor=str(gamma), windows=len(windows),
                             price=list(map(str, proof.price)), cover=list(map(str, proof.cover))))
    return rows


def coupled():
    roots = frozenset("abc")
    count = absent = 0
    for scopes, event in product(antichains(roots), repeat=2):
        for prior in ref.subsets(roots):
            got = joint_cut(event, scopes, prior)
            same(got, ref.residual(roots, event, prior, scopes), (event, scopes, prior))
            count += 1
            absent += int(got == inf)
    return dict(joint_cuts=count, infinite=absent)


def binary():
    supports = [tuple(vector(s, 3) for s in f) for f in antichains(range(3)) if f]
    count = unbounded = 0
    for a, b in product(supports, repeat=2):
        gamma, _ = transfer(a, b)
        same(gamma, ref.factor(a, b), ("binary", a, b))
        inclusion = all(any(all(x <= y for x, y in zip(d, m)) for m in b) for d in a)
        same(gamma <= 1, inclusion, "binary trace criterion")
        count += 1
        unbounded += int(gamma == inf)
    return dict(ordered_pairs=count, infinite=unbounded)


def interaction():
    result = []
    for a, b in ((2, 2), (2, 3), (3, 3)):
        risks = []
        maxima = []
        for shared, pooled in ((True, True), (False, True), (True, False), (False, False)):
            worlds, views = grid(a, b, shared, pooled)
            rows, _ = measured(worlds, views, 1, 1)
            risk = tuple(sorted({tuple(x for _, x in row) for row in rows}))
            risks.append(risk)
            maxima.append(max(map(sum, risk)))
        same(maxima, [a * b, b, a, 1], "joint exposure")
        factors = [transfer(risks[i], risks[j])[0] for i, j in ((0, 1), (1, 3), (0, 3))]
        same(factors, [a, b, a * b], "sharp composition")
        result.append(dict(grid=[a, b], maxima=maxima, factors=list(map(str, factors))))
    return result


def run():
    mobile_count = 0
    for seed in range(24):
        _, count = measured(*mobile(seed))
        mobile_count += count
    return dict(audit=audit_h(), accounting=accounting(), joint=coupled(),
                moving=dict(fixtures=24, trace_occurrences=mobile_count),
                evidence=cover_families(), binary=binary(), uniform=uniform(),
                exploratory_grid=interaction(), disagreements=0)


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2, allow_nan=False))
