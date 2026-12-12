"""Paired synthetic incidence and factorial generators and bounded cut search."""
from itertools import combinations
import random
import time

from experiments.phase7b_cuts import saturated


def cut(spec, limit, targets=None):
    """Enumerate cardinality layers; a greedy feasible cover bounds unfinished layers."""
    start = time.perf_counter()
    targets = list(spec["paths"].values()) if targets is None else targets
    names = {name: 1 << i for i, name in enumerate(sorted(spec["deps"]))}
    masks = [sum(names[c] for c in set(target)) for target in targets]
    evaluated = 0

    def pack(lo, hi, status, witness, count):
        return {"lo": lo, "hi": hi, "status": status, "witness": witness,
                "count": count, "examined": evaluated, "wall_ms": round(1000*(time.perf_counter()-start), 4)}

    if 0 in masks:
        return pack(0, 0, "exact", [], 1)
    impacts = []
    for root in sorted(spec["roots"]):
        closure = saturated(spec, [root])
        footprint = sum(names[c] for c, dep in spec["deps"].items() if closure.intersection(dep))
        if footprint:
            impacts.append((root, footprint))
    possible = 0
    for _, footprint in impacts:
        possible |= footprint
    feasible = [m for m in masks if m & possible == m]
    if not feasible:
        return pack(None, None, "infinite", None, 0)

    def cover(mask):
        witness = []
        while mask:
            root, hits = max(impacts, key=lambda pair: (pair[1] & mask).bit_count())
            witness.append(root)
            mask &= ~hits
        return sorted(witness)

    best = min((cover(mask) for mask in feasible), key=lambda w: (len(w), w))
    for size in range(1, len(best)+1):
        count = 0
        example = None
        for rows in combinations(impacts, size):
            if evaluated >= limit:
                hi = size if count else len(best)
                return pack(size, hi, "witness_count_bounded" if size == hi else "bounded",
                            example if count else best, None)
            evaluated += 1
            footprint = 0
            for _, impact in rows:
                footprint |= impact
            if any(m & footprint == m for m in feasible):
                count += 1
                if example is None:
                    example = [root for root, _ in rows]
        if count:
            return pack(size, size, "exact", example, count)
    raise AssertionError("Greedy cover was not enumerated")


def graph(seed, profile, nc, nr):
    rng = random.Random(seed*101+profile)
    roots = {f"r{i}": ("infra","auth","math","impl")[i%4] for i in range(nr)}
    pools = {kind: [r for r, t in roots.items() if t == kind] for kind in set(roots.values())}
    comps = [f"c{i}" for i in range(nc)]
    deps = {}
    for i, c in enumerate(comps):
        infra = pools["infra"][i%len(pools["infra"])]
        admin = pools["auth"][rng.randrange(len(pools["auth"]))]
        if profile == 1 and i < nc//2:
            infra = pools["infra"][0]
        if profile == 2 and i < (2*nc)//3:
            admin = pools["auth"][0]
        more = rng.sample(pools["impl"]+pools["math"], rng.randint(1, 2+profile))
        deps[c] = sorted({infra, admin, *more})
    density = "high" if seed%2 else "low"
    if density == "high":
        for comp in comps:
            deps[comp] = sorted(set(deps[comp]) | set(rng.sample(pools["impl"], 2)))
    k = rng.randint(3, min(6, nc))
    paths = {f"p{i}": sorted(rng.sample(comps, rng.randint(k-1,k+1))) for i in range(rng.randint(2, 6))}
    order = rng.sample(comps, len(comps))
    coupled = seed%3 == 0
    edges = {a: [b] for a,b in zip(pools["math"],pools["math"][1:])} if coupled else {}
    return {"roots":roots,"deps":deps,"paths":paths,"edges":edges},order,density,coupled


def intervene(spec, order, percent, kind, replacement=False):
    fresh = "common_"+kind
    affected = set(order[:len(order)*percent//100])
    deps = {c: sorted(set([r for r in entries if not
                         (replacement and c in affected and spec["roots"][r]==kind)]
                         + ([fresh] if c in affected else []))) for c,entries in spec["deps"].items()}
    return {**spec,"roots": {**spec["roots"],fresh:kind},"deps":deps}


def structure(seed, p):
    for profile,(nc,nr) in enumerate(p["structural_sizes"]):
        spec, order, density, coupled = graph(seed,profile,nc,nr)
        cases = {}
        replay = {}
        for treatment, kind, replace in (("infra_add","infra",False),("admin_add","auth",False),
                                         ("admin_replace","auth",True),("unknown","impl",False)):
            grid = [25] if treatment == "unknown" else p["structural_radii_percent"]
            for radius in grid:
                key = f"{treatment}:{radius}"
                variant = intervene(spec,order,radius,kind,replace)
                record = cut(variant,p["cut_candidate_limit"])
                cases[key] = record
                if record["status"] != "exact":
                    replay[key] = cut(variant,p["exploratory_cut_candidate_limit"])
        for group in ("infra_add","admin_add"):
            sequence = [cases[f"{group}:{r}"] for r in p["structural_radii_percent"]]
            if any(new["lo"] > old["hi"] for old,new in zip(sequence,sequence[1:])):
                raise AssertionError("Pure dependency addition has inconsistent cut bounds")
        for r in cases.values():
            r["worst_residual_by_budget"] = {
                str(b): [max(0,r["lo"]-b),max(0,r["hi"]-b)] for b in (0,1,2)
            }
        yield {"seed":seed,"family":("dispersed","grouped","uneven")[profile],
               "spec":spec,"order":order,"density":density,"coupled":coupled,
               "cases":cases,"replay":replay}


def architecture(seed,p):
    rng = random.Random(seed*157)
    roots = {f"{kind}{i}": kind for kind in ("infra","auth","impl","prim") for i in range(4)}
    roots.update({r:"math" for r in ("m0","m1","m2")})
    roots.update({"shared_host":"infra","shared_hw":"prim","shared_parser":"impl","payload":"impl",
                  "continuity":"auth","exception":"auth","checkpoint_left":"auth","checkpoint_right":"auth"})
    grouping = [(rng.randrange(4),rng.randrange(4)) for _ in range(4)]
    fallback = rng.choice([False,False,True])
    classical_two = bool(seed%2)
    reserve_overlap = rng.choice([0,1,2])
    rows = []
    for mask in range(64):
        q,c,h,t,f,l = [bool(mask & (1<<i)) for i in range(6)]
        deps = {r:[r] for r in roots}
        outages = {r:[r] for r in roots}
        for i,(a,b) in enumerate(grouping):
            deps[f"rep{i}"] = [f"infra{i}" if q else "shared_host",
                             f"auth{i}" if q else f"auth{a}",
                             f"impl{i}" if t else "shared_parser",f"prim{i}" if h else "shared_hw"]
            if i < reserve_overlap:
                deps[f"rep{i}"].append(f"auth{b}")
            outages[f"rep{i}"] = [f"infra{i}" if q else "shared_host",
                                  f"prim{i}" if h else "shared_hw"]
        replicas = [f"rep{i}" for i in range(4)]
        path = {f"spend{i}":list(rows) for i,rows in enumerate(combinations(replicas,3 if q else 1))}
        diversity = ["m0","m1","m2"] if f else ["m0"]
        path["family"] = diversity
        path["recover"] = ["checkpoint_left","checkpoint_right", "rep0"] if c else ["continuity","rep0"]
        if fallback:
            path["emergency"] = ["exception"]
        layer1 = ["m0","m1","m2"] if l else (["m0","prim0"] if classical_two else ["m0"])
        a = {"roots":roots,"deps":deps,"paths":path,"edges":{}}
        k_g = cut(a, p["cut_candidate_limit"])
        k_l = cut(a, p["cut_candidate_limit"], [layer1])
        k_all = cut(a,p["cut_candidate_limit"], list(path.values())+[layer1])
        outage_targets = [list(sets) for sets in combinations(replicas, 2 if q else 4)]
        outage_targets += [["checkpoint_left","checkpoint_right"]] if c else [["payload"]]
        k_out = cut({**a,"deps":outages,"paths":{str(i):v for i,v in enumerate(outage_targets)}},
                    p["cut_candidate_limit"])
        rows.append({"mask":mask,"gov":k_g,"l1":k_l,"total":k_all,"outage":k_out,
                     "governance_targets":path,"l1_target":layer1,"outage_targets":outage_targets})
    return {"seed":seed,"roots":roots,"grouping":grouping,"fallback":fallback,
            "classical_two":classical_two,"reserve_overlap":reserve_overlap,"cells":rows}
