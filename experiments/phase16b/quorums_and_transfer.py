"""Small, explicit reference certificates for same-stage quorum and exposure models."""
from itertools import combinations, product
from math import inf

from maintenance_reference import matching


def subsets(values):
    values = tuple(values)
    return (frozenset(s) for k in range(len(values)+1) for s in combinations(values,k))


def quorum_check(universe, minimal_quorums, compromises, outages):
    universe = frozenset(universe)
    minimal_quorums, compromises, outages = (
        tuple(map(frozenset, family)) for family in (minimal_quorums, compromises, outages))
    if (not minimal_quorums or not compromises or not outages or any(
            not S <= universe for S in (*minimal_quorums, *compromises, *outages))):
        raise ValueError("invalid finite quorum universe or admitted family")
    safety_failure = next(((F,Q) for F,Q in product(compromises,minimal_quorums) if Q <= F), None)
    unavailable = next((U for U in outages if not any(not Q & U for Q in minimal_quorums)), None)
    checked = 0
    failed = None
    for F in compromises:
        for i, Q in enumerate(minimal_quorums):
            for Q2 in minimal_quorums[i:]:
                checked += 1
                if not (Q & Q2) - F:
                    failed = (F,Q,Q2)
                    break
            if failed is not None:
                break
        if failed is not None:
            break

    def encode(failure):
        return None if failure is None else [sorted(s) for s in failure]

    return {"minimal_quorums": len(minimal_quorums), "checked_intersection_pairs": checked,
            "safety_failure": encode(safety_failure), "unavailable": None if unavailable is None else sorted(unavailable),
            "intersection_failure": encode(failed)}


def site_fixture(sizes, q, voting, mobile=0):
    if voting not in {"complete", "represented", "representative"}:
        raise ValueError("invalid site interpretation")
    sites = []
    offset = 0
    for size in sizes:
        sites.append(tuple(range(offset, offset+size)))
        offset += size
    universe = frozenset(range(offset))
    if voting == "represented":
        quorums = [frozenset(Q) for indices in combinations(sites,q) for Q in product(*indices)]
    elif voting == "representative":
        quorums = [frozenset(site[0] for site in indices) for indices in combinations(sites,q)]
    else:
        quorums = [frozenset().union(*indices) for indices in combinations(sites,q)]
    compromises = [frozenset(site).union(extra) for site in sites
                   for extra in combinations(sorted(universe-set(site)), mobile)]
    outages = [frozenset().union(*pair) for pair in combinations(sites,2)]
    return quorum_check(universe,quorums,compromises,outages)


def residual(clauses, prior):
    return min((len(set(clause)-set(prior)) for clause in clauses), default=inf)


def check_root_map(concrete_roots, abstract_roots, concrete, abstract, image, extra_roots=()):
    if (set(image) != set(concrete_roots) or not set(image.values()) <= set(abstract_roots)
            or set(abstract_roots) - set(image.values()) != set(extra_roots)
            or any(not set(c) <= set(concrete_roots) for c in concrete)
            or any(not set(c) <= set(abstract_roots) for c in abstract)):
        raise ValueError("incomplete root map or clause outside its universe")
    necessary = all(any(set(a) <= {image[r] for r in c} for a in abstract) for c in concrete)
    bad = next((F for F in subsets(concrete_roots)
                if residual(abstract,{image[r] for r in F}) > residual(concrete,F)), None)
    if necessary != (bad is None):
        raise RuntimeError("root-cover correspondence mismatch")
    return {"clause_cover": necessary, "counterexample_prior": None if bad is None else sorted(bad)}


def route_certificate(windows, suppliers, capacities, requests, prior=(), discrepancies=()):
    """One finite complete route, with standing suppliers and earliest deadlines."""
    if (set(windows) != set(suppliers)
            or any(type(c) is not int or c < 0 for c in capacities)
            or any(type(t) is not int or t < 0 or t >= len(capacities)
                   for times in windows.values() for t in times)
            or any(token not in windows or type(deadline) is not int or not 0 <= deadline < len(capacities)
                   for token,deadline in requests)):
        raise ValueError("incompatible acquisition window or deadline")
    deadlines = {}
    for tok,t in requests:
        deadlines[tok] = min(deadlines.get(tok,t), t)
    slots = [(t,k) for t,c in enumerate(capacities) for k in range(c)]
    tokens = tuple(sorted(deadlines))

    def windows_for(tokens):
        return [tuple(i for i,(t,_) in enumerate(slots) if t <= deadlines[tok] and t in windows[tok])
                for tok in tokens]

    def deficient(T):
        return len(matching(windows_for(sorted(T)))) < len(T)

    circuits = [T for T in subsets(tokens) if deficient(T) and all(not deficient(T-{i}) for i in T)]
    scopes = [frozenset().union(*(suppliers[t] for t in T)) for T in circuits]
    scopes.extend(map(frozenset,discrepancies))
    universe = set().union(*map(set,suppliers.values()),*map(set,discrepancies))
    best = None
    for extra in subsets(sorted(universe-set(prior))):
        roots = extra | set(prior)
        unmet = [t for t in tokens if not roots.intersection(suppliers[t])]
        matched = matching(windows_for(unmet))
        direct = len(matched) == len(unmet) and all(roots.intersection(D) for D in discrepancies)
        inverse = all(roots & scope for scope in scopes)
        if direct != inverse:
            raise RuntimeError("direct/inverse route certificate disagreement")
        if direct and (best is None or len(extra) < len(best["additional_roots"])):
            best = {"additional_roots": sorted(extra),
                    "assignment": [(unmet[i],slots[j]) for i,j in matched]}
    return {"witness": best, "circuits": [sorted(C) for C in circuits],
            "scopes": [sorted(scope) for scope in scopes]}


def assured(histories, threshold):
    """Admit only complete, aligned paths. Missing admissible evidence is unknown."""
    metrics = []
    for stages in histories:
        if not stages:
            continue
        total, time, alarm, post_cut = 0, 0, False, []
        for t, (cut,dwell,tags) in enumerate(stages):
            if (type(cut) is not int or cut < 0 or type(dwell) is not int or dwell < 0
                    or any(type(weight) is not int or weight < 0 for _,weight in tags)):
                raise ValueError("invalid threshold stage data")
            if len(dict(tags)) != len(tags):
                raise ValueError("ambiguous duplicate live tag")
            if t:
                post_cut.append(cut)
            if cut < threshold:
                time += dwell
                total += dwell * sum(dict(tags).values())
                alarm = True
        metrics.append({"post_initial_cut": min(post_cut,default=None),
                        "elapsed_below": time,"exposure": total,"alarm": alarm})
    return {"status": "evaluated" if metrics else "inconsistent_or_unknown", "histories": metrics}
