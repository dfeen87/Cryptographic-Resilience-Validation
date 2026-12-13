"""Phase 11 deterministic finite experiment. Fail before reporting on a discrepancy."""
from itertools import product
import json
from math import inf
from random import Random
from pathlib import Path
import sys

from containment import (Probe, System, Token, causes, contained, costs, exposure, powerset)
from scenarios import committee, heterogeneous, scenarios, FS, DWELL
from renewal import cheapest, feedback, threshold_for, unit_certificate, windows
import reference as ref

# Historical experiment imported read-only for the stationary special case.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase10k"))
from dynamics import joint_cut


def equal(left, right, context):
    if left != right:
        raise AssertionError((context, left, right))


def serial(k):
    return "infinity" if k == inf else k


def compare(m, limit=None):
    table = costs(m)
    expected, brute, count = ref.forward(m, limit)
    equal(table, expected, "joint cost")
    for b, maximum in enumerate(brute):
        if maximum is None:
            if table[FS()] <= b:
                raise AssertionError("inconsistent family accepted")
            for evaluate in (lambda: exposure(m, table, b), lambda: contained(table, b)):
                try:
                    evaluate()
                except ValueError:
                    continue
                raise AssertionError("infeasible budget was scored")
        else:
            equal(exposure(m, table, b), maximum, ("exposure", b))
            equal(contained(table, b), all(expected[FS([i])] > b for i in range(len(m.probes))),
                  ("containment", b))
    return table, brute, count


def relation_matrix():
    hist = [0] * 4
    histories = 0
    for edges in product((0, 1), repeat=9):
        tokens = tuple(Token(k, FS(k), FS(t for t in range(3) if edges[i*3+t]))
                       for i, k in enumerate("abc"))
        path = tuple((k, 2) for k in "abc")
        m = System((1, 1, 1), FS("abc"), tokens, FS(), (), (Probe(2, 1, (path,)),))
        table, _, count = compare(m)
        hist[table[FS([0])]] += 1
        histories += count
    return dict(relations=sum(hist), cost_histogram=hist, forward_histories=histories)


def heterogeneous_matrix():
    seeds = (11, 29, 71, 113)
    histories = impossible = 0
    rows = []
    for seed in seeds:
        rng = Random(seed)
        for i in range(24):
            m = heterogeneous(rng)
            table, brute, count = compare(m)
            histories += count
            impossible += sum(x is None for x in brute[:3])
            rows.append([seed, i, [serial(table[s]) for s in powerset(range(3))], brute[:3]])
    return dict(systems=len(rows), subset_costs=len(rows)*8, budgets=len(rows)*3,
                infeasible_budgets=impossible, forward_histories=histories, rows=rows)


def stationary():
    # Singleton persistent suppliers, known tokens also available to explain a
    # conflict only after removing already explained conflicts, no mobile actions.
    roots = FS("abc")
    clauses = tuple(powerset(roots))
    total = 0
    for prior, clause, scope in product(clauses, repeat=3):
        event = (clause,)
        residual_conflicts = () if prior & scope else (scope,)
        tokens = tuple(Token(k, FS(k), FS()) for k in "abc")
        m = System((0,), roots, tokens, prior, residual_conflicts,
                   (Probe(0, 1, (tuple((k, 0) for k in sorted(clause)),)),))
        equal(costs(m)[FS([0])], joint_cut(event, (scope,), prior), "Phase 10K reduction")
        total += 1
    return total


def architectures():
    report = {}
    total = 0
    for name, (m, legitimate) in scenarios().items():
        if not ref.honest_service(m, legitimate):
            raise AssertionError(("honest service", name))
        # Every case has constructive finite witnesses within four roots.
        limit = {"hybrid_distinct": 4, "hybrid_shared_verifier": 3}.get(name, 2)
        table, brute, count = compare(m, limit)
        if any(k == inf for k in table.values()):
            raise AssertionError(("reference cap insufficient", name))
        total += count
        singles = [table[FS([t])] for t in range(4)]
        report[name] = dict(cuts=singles, all_views=table[FS(range(4))],
                            contains_b1=contained(table, 1), exposure_b012=brute[:3],
                            endpoint="gate_hours" if name == "external_gate" else "tagged_unit_hours")
    for name, value in {"static": 600, "fresh": 0, "derived_from_old": 600,
                        "legacy_final": 700, "external_gate": 0,
                        "returned_epoch": 100, "shared_recovery": 700}.items():
        equal(report[name]["exposure_b012"][1], value, name)
    return dict(rows=report, forward_histories=total)


def pricing():
    total = infeasible = candidates = 0
    for n in range(2, 7):
        prices = tuple(1 + (j * 5) % 7 for j in range(1, n))
        for loads in product((0, 1), repeat=n):
            for demand in (1, 2, 3):
                worlds = ((loads, (demand,) * n),)
                size, intervals = windows(worlds)
                best = cheapest(size, intervals, prices)
                equal(best, ref.schedules(worlds, prices), (loads, demand))
                unit = unit_certificate(intervals)
                gold = ref.schedules(worlds, (1,) * (n-1))
                if best is None:
                    equal((unit, gold), (None, None), "unavoidable")
                    infeasible += 1
                else:
                    points, witnesses = unit
                    equal((len(points), len(witnesses)), (gold[0], gold[0]), "unit optimum")
                    if not (all(any(l <= p <= r for p in points) for l, r in intervals)
                            and all(a[1] < b[0] for a, b in zip(witnesses, witnesses[1:]))):
                        raise AssertionError("bad unit certificate")
                total += 1
                candidates += 2 ** (n-1)
    return dict(profiles=total, boundary_subsets_per_pricing=candidates, infeasible=infeasible)


def frontier():
    # Same 3-of-4 committee, same exposure clock, one honest lane can be down.
    target = threshold_for(4, 3, 1, 1)
    prices = (5, 1, 2)
    rows = []
    for boundaries in powerset((1, 2, 3)):
        versions = tuple(sum(j <= t for j in boundaries) for t in range(4))
        m, legitimate = committee(versions)
        table, _, _ = compare(m, 2)
        equal(ref.honest_service(m, legitimate), True, "service")
        risk = exposure(m, table, 1)
        worst = min(table[FS([t])] for t in range(4))
        rows.append(dict(reset=sorted(boundaries), cost=sum(prices[j-1] for j in boundaries),
                         cut=worst, exposure=risk))
        clock = 0
        expected = 0
        for t, h in enumerate(DWELL):
            clock = 1 if t in boundaries else clock + 1
            expected += 100 * h * int(clock >= target)
        equal(risk, expected, "joint renewal payoff")

    def dominates(x, y):
        a = (x["cost"], -x["cut"], x["exposure"])
        b = (y["cost"], -y["cut"], y["exposure"])
        return a != b and all(i <= j for i, j in zip(a, b))

    return [dict(**row, efficient=not any(dominates(x, row) for x in rows)) for row in rows]


def public_information():
    # Exploratory, discovered by search over pairs of short binary histories.
    loads = ((1, 0, 0, 1, 1), (1, 0, 1, 1, 0))
    worlds = tuple((a, (2,) * 5) for a in loads)
    prices = (2, 3, 1, 2)
    result = {}
    for label, signals in (("full_foreknowledge", [(i,)*5 for i in range(2)]),
                           ("public_prefix", loads), ("no_signal", [(0,)*5]*2)):
        cost, reset = feedback(worlds, prices, signals)
        equal(cost, ref.policies(worlds, prices, signals), label)
        result[label] = dict(cost=cost, reset_prefixes=reset)
    equal([x["cost"] for x in result.values()], [3, 4, 5], "strict information gap")
    equal(cheapest(*windows(worlds), prices), ref.schedules(worlds, prices), "robust")
    equal(result["no_signal"]["cost"], ref.schedules(worlds, prices)[0], "fixed")
    return result


def run():
    return dict(relations=relation_matrix(), heterogeneous=heterogeneous_matrix(),
                phase10k_reductions=stationary(), architectures=architectures(),
                schedule=pricing(), pareto=frontier(), information=public_information(),
                discrepancies=0)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True, allow_nan=False))
