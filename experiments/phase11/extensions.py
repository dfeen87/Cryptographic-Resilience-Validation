"""Exploratory tests after the registered matrix. Separate report and failure gates."""
from itertools import combinations, product
import json

from containment import Probe, System, Token, costs, exposure
from design import placements, quorums
from reference import all_reuses, forward, realized
from renewal import reuse_floor, feedback
from reference import policies


def recycling():
    examples = schedules = 0
    for n in range(1, 7):
        for weights in product((1, 3), repeat=n):
            for d in (1, 2, 3):
                for q in (2, 3, 4, 5):
                    minimum, plan = reuse_floor(weights, d, q, 1)
                    golden = all_reuses(weights, d, q, 1)
                    if (minimum != golden or len(plan) != n or not set(plan) <= set(range(d))
                            or realized(plan, weights, q, 1) != minimum):
                        raise AssertionError((n, weights, d, q, minimum, golden, plan))
                    examples += 1
                    schedules += d**n
    return dict(instances=examples, schedules=schedules)


def retained():
    # Verify the single mobile strategy against *all* captures on short histories.
    count = visits = 0
    for plan in product((0, 1), repeat=4):
        for quorum in (2, 3):
            tokens = tuple(Token(f"{v}/{r}", frozenset([str(r)]),
                                 frozenset(i for i, e in enumerate(plan) if e == v))
                           for v in sorted(set(plan)) for r in range(3))
            weights = (1, 3, 2, 4)
            probes = tuple(Probe(t, w, tuple(tuple((f"{plan[t]}/{r}", t) for r in lanes)
                                            for lanes in combinations(range(3), quorum)))
                           for t, w in enumerate(weights))
            m = System((1,)*4, frozenset("012"), tokens, frozenset(), (), probes)
            direct, maxima, occurrences = forward(m)
            inverse = costs(m)
            if direct != inverse:
                raise AssertionError("reused version costs")
            for budget in range(4):
                if (maxima[budget] != realized(plan, weights, quorum, budget)
                        or maxima[budget] != exposure(m, inverse, budget)):
                    raise AssertionError("simultaneous attainability")
                count += 1
            visits += occurrences
    return dict(budget_checks=count, forward_histories=visits)


def placement_search():
    approved = []
    count = 0
    for ids, lanes in placements():
        roots = set().union(*lanes)
        # Check emergency loss and unauthorized control directly, with one
        # persistent incident and one mobile lane, under the same placement.
        permitted = []
        for q in range(1, 5):
            live = all(sum(root not in lane for lane in lanes) >= q for root in roots)
            excluded = all(sum(root in lane or i == mobile for i, lane in enumerate(lanes)) < q
                           for root in roots for mobile in range(4))
            if live and excluded:
                permitted.append(q)
            count += 1
        if tuple(permitted) != quorums(lanes, 1, 1, 1):
            raise AssertionError("placement")
        if permitted:
            approved.append([ids, permitted])
        collapsed = tuple(lane | {"common-build"} for lane in lanes)
        if quorums(collapsed, 1, 1, 1):
            raise AssertionError("common dependency")
    return dict(placement_quorum_pairs=count, passing=approved, common_build_passes=0)


def signals():
    count = 0
    for a, b in combinations(product((0, 1), repeat=4), 2):
        worlds = ((a, (2,)*4), (b, (2,)*4))
        for observations in ((a, b), ((0,)*4, (0,)*4), ((0,)*4, (1,)*4)):
            prices = (2, 3, 1)
            got = feedback(worlds, prices, observations)
            if got[0] != policies(worlds, prices, observations):
                raise AssertionError("public information")
            for load, obs in zip((a, b), observations):
                cost = active = 0
                for t, slots in enumerate(load):
                    if tuple(obs[:t+1]) in got[1]:
                        active = 0
                        cost += prices[t-1]
                    active += slots
                    if active >= 2 or cost > got[0]:
                        raise AssertionError("policy witness")
            count += 1
    return count


if __name__ == "__main__":
    print(json.dumps(dict(recycling=recycling(), retained=retained(), placement=placement_search(),
                          policy_cases=signals(), discrepancies=0), sort_keys=True, indent=2))
