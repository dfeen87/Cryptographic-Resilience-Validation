"""Matched factorial architectures and configurable stochastic graph families."""
import itertools
import math
import random

from experiments.phase7b_cuts import STRATA, cut_record, family, oracle, smt_cut, worst_case

PATHS = ("spend", "rotate", "recover", "migrate", "emergency", "L1")


def choices(items, k):
    return list(map(list, itertools.combinations(items, k)))


def architecture(mask, l1, alternative="matched", injection="none"):
    roots = {}
    deps = {}
    outages = {}
    rep = [f"r{i}" for i in range(4)]
    state = [f"s{i}" for i in range(4)]
    for prefix, stratum in (("host", "infra"), ("admin", "auth"), ("hsm", "prim"),
                            ("parser", "impl"), ("store", "infra")):
        roots.update({f"{prefix}{i}": stratum for i in range(4)})
        roots[f"{prefix}_shared"] = stratum
    roots.update({f"m{i}": "math" for i in range(3)})
    roots.update({f"{p}_single": "auth" for p in ("rotation", "recovery", "emergency")})
    roots.update({"inject_host": "infra", "inject_admin": "auth", "payload": "impl"})
    for i in range(4):
        replicas = [f"host{i}" if mask & 1 else "host_shared",
                    f"admin{i}" if mask & 1 else "admin_shared",
                    f"hsm{i}" if mask & 4 else "hsm_shared",
                    f"parser{i}" if mask & 8 else "parser_shared"]
        state_dep = f"store{i}" if mask & 2 else "store_shared"
        deps[f"r{i}"] = sorted(replicas)
        deps[f"s{i}"] = sorted([state_dep, replicas[0]])
        outages[f"r{i}"] = replicas[:3]
        outages[f"s{i}"] = [state_dep]
    for i in range(3):
        deps[f"m{i}"] = [f"m{i}"]
    for p in ("rotation", "recovery", "emergency"):
        deps[f"{p}_single"] = [f"{p}_single"]
    injections = {
        "none": ((), ()), "host_partial": ((0, 1), ()), "admin_partial": ((), (1, 2)),
        "disjoint_combined": ((0, 1), (2, 3)), "overlapping_combined": ((0, 1), (1, 2)),
        "host_global": ((0, 1, 2, 3), ()), "admin_global": ((), (0, 1, 2, 3)),
        "global_combined": ((0, 1, 2, 3), (0, 1, 2, 3)),
    }
    host, admin = injections[injection]
    for r, indices in (("inject_host", host), ("inject_admin", admin)):
        for i in indices:
            deps[f"r{i}"].append(r)
            outages[f"r{i}"].append(r)
    outages["payload"] = ["payload"]
    q = 3 if mask & 1 else 1
    family_target = ["m0", "m1", "m2"] if mask & 16 else ["m0"]
    security = {p: choices(rep, q) + [family_target] for p in PATHS[:-1]}
    security["recover"] = [r + state_quorum for r, state_quorum in itertools.product(
        choices(rep, q), choices(state, 2 if mask & 2 else 1),
    )]
    security["L1"] = [["m0"]] if l1 == "classical" else [["m0", "m1", "m2"]]
    if alternative != "matched":
        path = {"rotation_single": "rotate", "recovery_single": "recover", "emergency_single": "emergency"}[alternative]
        security[path] = [[alternative]]
    availability = {
        "spend": choices(rep, 4 - q + 1),
        "recover": choices(state, 2) if mask & 2 else choices(state, 3) + [["payload"]],
    }
    return (
        {"roots": roots, "deps": deps, "paths": security, "edges": {}},
        {"roots": roots, "deps": outages, "paths": availability, "edges": {}},
    )


def architecture_rows(protocol):
    p = protocol["architecture"]
    full = (1 << len(p["planes"])) - 1
    cells = [(mask, l1, "matched", "none") for mask, l1 in itertools.product(range(full + 1), p["layer1"])]
    cells += [(full, l1, alt, "none") for l1, alt in itertools.product(p["layer1"], p["rotations"][1:])]
    cells += [(full, l1, "matched", inj) for l1, inj in itertools.product(p["layer1"], p["injections"][1:])]
    rows = []
    for mask, l1, alt, inj in cells:
        safety, outage = architecture(mask, l1, alt, inj)
        b = p["budget"]
        path_cuts = {path: cut_record(safety, (b,), targets) for path, targets in safety["paths"].items()}
        availability = {path: cut_record(outage, (b,), targets) for path, targets in outage["paths"].items()}
        typed = {s: cut_record(safety, (b,), allowed=[r for r, st in safety["roots"].items() if st == s])
                 for s in STRATA}
        rows.append({
            "provenance": "phase7b_synthetic_factorial", "mask": mask,
            "enabled": [name for i, name in enumerate(p["planes"]) if mask & (1 << i)],
            "layer1": l1, "authority": alt, "injection": inj, "safety": safety, "outage": outage,
            "total": cut_record(safety, (b,)), "paths": path_cuts, "strata": typed, "availability": availability,
        })
    return rows


def factorial(rows, protocol):
    p = protocol["architecture"]
    n = len(p["planes"])
    masks = range(1 << n)
    interventions = []
    for l1 in p["layer1"]:
        cuts = {r["mask"]: r["total"]["cut"] for r in rows
                if r["layer1"] == l1 and r["authority"] == "matched" and r["injection"] == "none"}
        for mask in list(masks)[1:]:
            subs = [s for s in masks if s & mask == s]
            effects = sum((-1) ** (mask.bit_count() - s.bit_count()) * cuts[s] for s in subs)
            interventions.append({"layer1": l1, "treatment_mask": mask, "order": mask.bit_count(),
                                  "inclusion_exclusion_delta": effects,
                                  "full_leave_one_out_delta": cuts[(1 << n) - 1] - cuts[((1 << n) - 1) ^ mask],
                                  "increment_from_previous_registered_mask": (
                                      cuts[mask] - cuts[mask >> 1] if mask & (mask + 1) == 0 else None)})
    return interventions


def generate_graph(size, family_name, seed):
    """Generate a fully replayable raw incidence structure."""
    rng = random.Random(seed + 1009 * size + 100003 * ("sparse", "dense", "clustered", "hierarchical", "adversarial").index(family_name))
    roots = {f"r{i:03d}": STRATA[i % 5] for i in range(size)}
    rs = list(roots)
    width = {"sparse": 2, "dense": 12, "clustered": 5, "hierarchical": 4, "adversarial": 3}[family_name]
    count = 8 + rng.randrange(5)
    comps = [f"c{i:02d}" for i in range(count)]
    deps = {}
    for i, c in enumerate(comps):
        k = min(size, rng.randint(max(1, width // 2), width))
        pool = rs
        if family_name == "clustered":
            pool = [r for j, r in enumerate(rs) if j % 3 == i % 3] or rs
        selected = set(rng.sample(pool, min(k, len(pool))))
        if family_name == "hierarchical":
            selected |= {rs[3 + (i % 2) * 5 % (size - 3)], rs[4 + (i // 4) % (size - 4)]}
        if family_name == "adversarial" and i < count - 2:
            selected.add(rs[3])
        deps[c] = sorted(selected)
    paths = {}
    for i in range(rng.randint(2, 5)):
        q = rng.randint(2, 5)
        paths[f"path{i}"] = [sorted(rng.sample(comps, q)) for _ in range(rng.randint(1, 3))]
    math_roots = [r for r in roots if roots[r] == "math"]
    edges = {}
    if family_name in ("clustered", "hierarchical", "adversarial"):
        for a, b in zip(math_roots, math_roots[1:]):
            if family_name == "adversarial" or rng.random() < 0.6:
                edges.setdefault(a, []).append(b)
        if family_name == "adversarial" and len(math_roots) >= 2:
            edges.setdefault(math_roots[-1], []).append(math_roots[0])
    uncertainty_order = comps[:]
    rng.shuffle(uncertainty_order)
    graph = {"roots": roots, "deps": deps, "paths": paths, "edges": edges}
    return graph, uncertainty_order


def graph_rows(protocol):
    p = protocol["graphs"]
    for size, name, seed in itertools.product(p["sizes"], p["families"], protocol["seeds"]):
        graph, order = generate_graph(size, name, seed)
        outcomes = {}
        for radius in p["uncertainty_fractions"]:
            n = math.floor(radius * len(order))
            spec = graph
            if n:
                uncharted = set(order[:n])
                spec = {**graph, "roots": {**graph["roots"], "unknown": "infra"},
                        "deps": {c: rs + (["unknown"] if c in uncharted else []) for c, rs in graph["deps"].items()}}
            result = smt_cut(spec, p["smt_timeout_ms_per_query"], p["process_timeout_seconds"])
            if len(spec["roots"]) <= p["exact_oracle_max_roots"]:
                k, witnesses = oracle(spec)
                result["enumeration"] = {"cut": k, "witnesses": witnesses}
                if result["status"] in ("optimal", "infinite") and result["upper"] != k:
                    raise AssertionError((size, name, seed, radius, k, result))
            result["uncertainty_components"] = order[:n]
            if result["status"] == "optimal":
                result["worst_case_by_budget"] = {
                    str(b): {"cut": worst_case(result["upper"], b),
                             "F": result["witness"][:b], "remaining_witness": result["witness"][b:]}
                    for b in p["budgets"]
                }
            elif result["status"] == "infinite":
                result["worst_case_by_budget"] = {str(b): {"cut": None, "status": "infinite"} for b in p["budgets"]}
            else:
                result["worst_case_by_budget"] = {
                    str(b): {"lower": worst_case(result["lower"], b), "upper": worst_case(result["upper"], b)}
                    for b in p["budgets"]
                }
            outcomes[str(radius)] = result
        yield {"size": size, "family": name, "seed": seed, "graph": graph, "uncertainty_order": order,
               "density": sum(map(len, graph["deps"].values())) / (size * len(order)),
               "target_cardinalities": list(map(len, family(graph))), "queries": outcomes}
