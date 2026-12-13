"""Explicit-plan checking and separate explicit/compact renewal synthesis."""
from dataclasses import dataclass
from functools import cache
from itertools import combinations
from math import inf

from maintenance_reference import matching


def nat(x):
    return type(x) is int and x >= 0


@dataclass(frozen=True)
class Explicit:
    prices: tuple
    loads: tuple
    b: int
    q: int

    def __post_init__(self):
        if not self.prices or not self.loads or any(not group for group in self.prices):
            raise ValueError("nonempty domains and horizon required")
        if (not all(map(nat, (*self.loads, *self.flat_prices, self.b, self.q)))
                or self.b >= len(self.prices) or not 1 <= self.q <= self.n):
            raise ValueError("invalid prices, loads, threshold or domain budget")

    @property
    def flat_prices(self):
        return tuple(price for group in self.prices for price in group)

    @property
    def sizes(self):
        return tuple(map(len, self.prices))

    @property
    def n(self):
        return sum(self.sizes)

    @property
    def labels(self):
        return tuple(i for i, size in enumerate(self.sizes) for _ in range(size))

    @property
    def compromised(self):
        return tuple(combinations(range(len(self.prices)), self.b))


def prefix_cutoffs(model, installed, t, banned):
    """Counts in order j=0,...,t, plus the saturated maximum matching rank."""
    outside = tuple(s for domain, s in zip(model.labels, installed) if domain not in banned)
    n = model.n
    load = 0
    cutoffs = []
    for j in range(t, -1, -1):
        load += model.loads[j]
        cutoffs.append(n - sum(s >= j for s in outside) + load)
    return tuple(reversed(cutoffs))


def check_plan(model, plan, *, direct=True):
    if len(plan) != len(model.loads):
        raise ValueError("certificate length differs from horizon")
    installed = [0] * model.n
    rows, paid, violations, common = [], [], [], []
    for t, batch in enumerate(plan):
        if (len(set(batch)) != len(batch)
                or any(not nat(lane) or lane >= model.n for lane in batch)):
            raise ValueError("invalid lane in plan")
        for lane in batch:
            installed[lane] = t
            paid.append((t, lane, model.flat_prices[lane]))
        common_j = set(range(t + 1))
        for banned in model.compromised:
            cutoffs = prefix_cutoffs(model, installed, t, banned)
            rank = min(model.n, *cutoffs)
            legal = tuple(j for j, count in enumerate(cutoffs) if count < model.q)
            if direct:
                slots = [t_slot for t_slot in range(t + 1)
                         for _ in range(min(model.n, model.loads[t_slot]))]
                outside = [i for i, domain in enumerate(model.labels) if domain not in banned]
                windows = [tuple(index for index, slot in enumerate(slots) if slot >= installed[i])
                           for i in outside]
                direct_rank = model.n - len(outside) + len(matching(windows))
                if direct_rank != rank:
                    raise RuntimeError(f"cutoff mismatch at time {t}, domains {banned}")
            if not legal:
                violations.append((t, banned))
            common_j.intersection_update(legal)
            rows.append({"t": t, "B": banned, "cutoffs": cutoffs, "rank": rank, "legal": legal})
        common.append(tuple(sorted(common_j)))
    return {"async": not violations, "common": all(common), "common_cutoffs": common,
            "witness_matrix": rows, "violations": violations, "events": paid,
            "cost": sum(cost for _, _, cost in paid)}


def graph_schedule(vertices, edges, b):
    if (not nat(vertices) or not nat(b) or not 0 <= b < vertices or not edges
            or len(set(map(frozenset, edges))) != len(edges)
            or any(len(set(edge)) != 2 or any(not nat(v) or v >= vertices for v in edge)
                   for edge in edges)):
        raise ValueError("invalid graph, edges or budget")
    N, h = len(edges) + 1, vertices - b
    model = Explicit(tuple((1,) * (4*N) for _ in range(vertices)),
                     (4*h+1,) + (4*h,) * (N-2) + (2,), b, 4*vertices*N-4*h+3)
    plan = [[] for _ in range(N)]
    for vertex in range(vertices):
        suffix = [4*N, *(4*(N-j) - int(vertex in edges[j-1]) for j in range(1, N)), 0]
        offset = vertex * 4*N + suffix[0] - suffix[1]
        for t in range(1, N):
            size = suffix[t] - suffix[t+1]
            plan[t].extend(range(offset, offset + size))
            offset += size
        if offset != (vertex + 1) * 4*N:
            raise RuntimeError("lane group realization failed")
    return model, tuple(map(tuple, plan))


@dataclass(frozen=True)
class CompactTwo:
    """Binary count per fixed price, with no explicit lane expansion."""
    runs: tuple
    loads: tuple
    b: int
    q: int

    def __post_init__(self):
        if (not self.runs or len(self.loads) != 2
                or any(not group or not sum(count for count, _ in group) for group in self.runs)
                or not all(map(nat, (*self.loads, self.b, self.q)))
                or any(not nat(count) or not nat(price) for group in self.runs for count, price in group)
                or self.b >= len(self.runs) or not 1 <= self.q <= sum(self.sizes)):
            raise ValueError("invalid compact input")

    @property
    def sizes(self):
        return tuple(sum(count for count, _ in group) for group in self.runs)

    @property
    def free(self):
        return tuple(sum(count for count, price in group if price == 0) for group in self.runs)


def compact_partition(values):
    if len(values) < 4 or len(values) % 2 or not all(map(nat, values)) or sum(values) % 2:
        raise ValueError("expected even-cardinality list of even total")
    b, M = len(values) // 2, sum(values) // 2
    L = 2*M+1
    return CompactTwo(tuple(((L-a, 0), (L+2*a, 1)) for a in values),
                      (b*L+2*M, M+1), b, 3*b*L+4*M+1)


def zero_two(model):
    if len(model.loads) != 2:
        raise ValueError("expected two decisions")
    free = model.free if isinstance(model, CompactTwo) else tuple(g.count(0) for g in model.prices)
    sizes, n = model.sizes, sum(model.sizes)
    c0, c1 = model.loads
    total_free = sum(free)

    def unsafe(size, inside_free):
        return (min(n, size + c0) >= model.q
                or min(n, size + c0 + c1, n - total_free + inside_free + c1) >= model.q)

    if isinstance(model, CompactTwo):
        # Runs stay compact. Enumerating subsets does not claim polynomial synthesis.
        for B in combinations(range(len(sizes)), model.b):
            if unsafe(sum(sizes[i] for i in B), sum(free[i] for i in B)):
                return {"safe": False, "violating_domains": B, "representation": "compact"}
        return {"safe": True, "representation": "compact"}

    reachable = {(0, 0, 0): ()}
    for i, (size, count) in enumerate(zip(sizes, free)):
        reachable.update({(k+1, s+size, f+count): (*chosen, i)
                          for (k,s,f), chosen in reachable.items() if k < model.b})
    for (k, s, f), chosen in reachable.items():
        if k == model.b and unsafe(s, f):
            return {"safe": False, "violating_domains": chosen, "states": len(reachable)}
    return {"safe": True, "states": len(reachable)}


def equal_two(model):
    if len(model.loads) != 2 or len(set(model.sizes)) != 1:
        raise ValueError("expected explicit equal-sized domains and two decisions")
    m, s = len(model.sizes), model.sizes[0]
    c0, c1 = model.loads
    if model.b * s + c0 >= model.q:
        return None
    if model.b * s + c0 + c1 < model.q:
        return {"lanes": (), "cost": 0, "cap": 0}
    K = model.n - model.q + 1 + c1
    if K > (m - model.b) * s:
        return None
    groups = [sorted((price, i*s+j) for j, price in enumerate(prices))
              for i, prices in enumerate(model.prices)]
    best = None
    for cap in range(1, s+1):
        pool = sorted(lane for group in groups for lane in group[:cap])
        count = K + model.b * cap
        if count <= len(pool):
            selection = pool[:count]
            cost = sum(price for price, _ in selection)
            if best is None or cost < best["cost"]:
                best = {"lanes": tuple(lane for _, lane in selection), "cost": cost, "cap": cap}
    return best


def exact_plans(model):
    """Small explicit instance oracle, with no cap transformation."""
    if model.n > 8:
        raise ValueError("explicit exhaustive oracle size limit")
    actions = [(tuple(i for i in range(model.n) if mask >> i & 1), 0)
               for mask in range(1 << model.n)]
    actions = [(batch, sum(model.flat_prices[i] for i in batch)) for batch, _ in actions]
    actions.sort(key=lambda item: (item[1], item[0]))

    @cache
    def cutoffs(installed, t):
        masks = []
        for B in model.compromised:
            outside = [i for i, domain in enumerate(model.labels) if domain not in B]
            j_set = set()
            for j in range(t + 1):
                slots = sum(model.loads[j:t+1])
                old = sum(installed[i] < j for i in outside)
                if model.n - len(outside) + old + slots < model.q:
                    j_set.add(j)
            masks.append(j_set)
        return all(masks), bool(set.intersection(*masks))

    def solve(common):
        @cache
        def visit(t, installed):
            if t == len(model.loads):
                return (0, ())
            best, plan = inf, None
            # Every renewal in an initially-safe prefix can be moved forward
            # to its first failing time at equal or lower cost and younger age.
            options = actions
            if t == 0 or all(sum(model.sizes[i] for i in B) + sum(model.loads[:t+1])
                             < model.q for B in model.compromised):
                options = [((), 0)]
            for batch, cost in options:
                if cost >= best:
                    break
                new = tuple(t if i in batch else s for i, s in enumerate(installed))
                if cutoffs(new, t)[int(common)]:
                    tail, schedule = visit(t+1, new)
                    if cost + tail < best:
                        best, plan = cost + tail, (batch, *schedule)
            return best, plan

        cost, plan = visit(0, (0,) * model.n)
        if plan is None:
            return None
        checked = check_plan(model, plan)
        if not checked["common" if common else "async"] or checked["cost"] != cost:
            raise RuntimeError("reference optimum certificate mismatch")
        return {"cost": cost, "plan": plan, "checked": checked}

    return solve(False), solve(True)


def reuse(loads, weights, D, r):
    if (not nat(D) or D == 0 or not nat(r) or len(loads) != len(weights)
            or not all(map(nat, (*loads, *weights)))):
        raise ValueError("invalid reuse input")
    states = {(0,) * D: (0, ())}
    for load, weight in zip(loads, weights):
        nxt = {}
        for state, (cost, path) in states.items():
            for d in range(D):
                new_load = min(r+1, state[d] + load)
                new_state = (*state[:d], new_load, *state[d+1:])
                item = (cost + weight * (new_load > r), (*path, d))
                if new_state not in nxt or item < nxt[new_state]:
                    nxt[new_state] = item
        states = nxt
    cost, assignment = min(states.values())
    return {"cost": cost, "assignment": assignment}
