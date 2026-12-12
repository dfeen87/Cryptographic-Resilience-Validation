"""Exact finite trajectory and settlement experiments."""
from fractions import Fraction
from itertools import combinations
import random

from experiments.phase7b_temporal import stage_metrics, subsets


def optimize_trace(stages, states, transition, threshold):
    rewards = []
    for t,stage in enumerate(stages):
        layer = {}
        for f in states:
            k,sats,_ = stage_metrics(stage,f,threshold)
            hours = stage["hours"]
            layer[f] = (k if t else 100, hours if k<threshold else 0, hours*sats)
        rewards.append(layer)
    def search(mode):
        def key(value):
            j1,j2,j3 = value
            return {"J1":(-j1,), "J2":(j2,), "J3":(j3,), "joint":(j2,j3)}[mode]
        dp = {f:(rewards[0][f], [sorted(f)]) for f in states}
        for t,layer in enumerate(rewards[1:],1):
            new = {}
            for b in states:
                u,v,w = layer[b]
                best = None
                for a,(prefix,trace) in dp.items():
                    if transition(t,a,b):
                        j1,j2,j3 = prefix
                        cand = min(j1,u), j2+v, j3+w
                        if best is None or key(cand) > key(best[0]):
                            best = cand,trace
                if best is not None:
                    new[b] = best[0], best[1]+[sorted(b)]
            dp = new
        return max(dp.values(), key=lambda pair:key(pair[0]))
    optima = [search(mode) for mode in ("J1","J2","J3","joint")]
    val = [optima[i][0][i] for i in range(3)]
    return {**dict(zip(("J1","J2","J3"),val)),
            "witnesses": [item[1] for item in optima],
            "optimizer_overlap": optima[3][0][2] == val[2]}


def trajectory(seed, threshold):
    rng = random.Random(seed*307)
    ops = ["a","b","c","d"]
    maths = {"m0","m1"}
    roots = ops+sorted(maths)
    b = 1+seed%2
    horizon = 4+seed%3
    states = subsets(roots,b)
    stages = []
    rotating = seed%4 != 0
    for t in range(horizon):
        governance = rng.sample(roots, b+1) if rotating else roots[:b+1]
        asset_count = 1+rng.randrange(3)
        stages.append({"hours":rng.randint(1,4) if seed%3 else 1,
                       "governance":[governance],"assets":[
                           {"id":f"stage-{t}-u{i}","sats":rng.randint(10,2000)*(1 if i else 2),
                            "cuts":[rng.sample(roots,rng.randint(b+1,b+2))]} for i in range(asset_count)]})
    releases = {t:set(rng.sample(ops,rng.randint(1,3))) for t in range(1,horizon)}
    rates = {t:rng.randrange(b+1) for t in range(1,horizon)}
    early,late = {1:set(ops)},{horizon-1:set(ops)}
    def goes(model,t,a,z):
        lost,new = a-z,z-a
        if model in ("static","restricted"):
            return a == z
        if model == "mobile":
            return True
        if model == "persistent":
            return not lost
        if model == "math_irreversible":
            return not lost & maths
        schedule = {"early":early, "late":late}.get(model,releases)
        admitted = lost <= schedule.get(t,set())
        if model == "rate_limited":
            return admitted and len(new)<=rates[t]
        if model == "mixed":
            return admitted and len(new)<=rates[t] and not (new & maths and len(new)>1)
        return admitted
    models = ("static","restricted","mobile","persistent","remediation","rate_limited",
              "math_irreversible","mixed","early","late")
    results = {model:optimize_trace(stages, [f for f in states if model!="restricted" or not f & maths],
                                    lambda t,a,z:goes(model,t,a,z),threshold) for model in models}
    return {"seed":seed,"roots":roots,"budget":b,"stages":stages,"rotating":rotating,
            "rates":rates,"releases":{t:sorted(v) for t,v in releases.items()},
            "results":results,"asset_hours":sum(s["hours"]*sum(a["sats"] for a in s["assets"]) for s in stages)}


STRATEGIES = ("smallest","largest","risk","density","batch","dependency")
ORDERS = ("drop_before_add","make_before_break")


def migration_inputs(seed):
    rng = random.Random(seed*509)
    n = 4+seed%2
    horizon = 6+seed%3
    concentrated = seed%4 in (0,1)
    assets = []
    for i in range(n):
        sats = rng.randint(23,71) if not concentrated else rng.randint(4,20)*(10 if i==0 else 1)
        legacy = rng.sample(["m0","m1","m2"], 1+int(rng.random()>.5))
        assets.append({"id":f"out{i}", "successor":f"out{i}:successor", "sats":sats*10**8,
                       "weight":rng.randint(1,3),"fee":rng.randint(1,4),
                       "eligible":rng.randint(1,2),"delay":rng.randint(1,3) if seed%3 else rng.randint(2,4),
                       "legacy":legacy,"terminal":["m0","m1","m2"]})
    capacity = 3+seed%3
    binding = seed%4 in (0,2)
    cost = sum(a["fee"] for a in assets)
    return assets,horizon,capacity,(cost-2 if binding else cost),concentrated,binding


def online(assets, horizon, capacity, fee, name):
    """Rank using declared asset attributes. Settlement delays are outside this interface."""
    plan = [0]*len(assets)
    popularity = {r:sum(r in a["legacy"] for a in assets) for r in ("m0","m1","m2")}
    def rank(i):
        a = assets[i]
        v = a["sats"]
        measure = {"smallest":-v,"largest":v,"risk":v*(3-len(a["legacy"])),
                   "density":Fraction(v,a["weight"]),
                   "dependency":Fraction(v*sum(popularity[r] for r in a["legacy"]),len(a["legacy"]))}
        return -measure[name],a["id"]
    for t in range(1,horizon):
        eligible = [i for i,a in enumerate(assets) if not plan[i] and t>=a["eligible"]]
        if name=="batch":
            if t==1:
                continue
            feasible = [v for j in range(len(eligible)+1) for v in combinations(eligible,j)
                        if sum(assets[i]["weight"] for i in v)<=capacity and sum(assets[i]["fee"] for i in v)<=fee]
            eligible = max(feasible,key=lambda v:(len(v),sum(assets[i]["sats"] for i in v)))
        else:
            eligible = sorted(eligible,key=rank)
        remaining = capacity
        for i in eligible:
            a = assets[i]
            if a["weight"]<=remaining and a["fee"]<=fee:
                plan[i] = t
                remaining -= a["weight"]
                fee -= a["fee"]
    return plan


def schedule_score(assets, horizon, plan, threshold, order):
    confirmations = [when+a["delay"] if when else None for a,when in zip(assets,plan)]
    remaining = [a for a,end in zip(assets,confirmations) if end is None or end>=horizon]
    legacy_hours = [min(end,horizon) if end else horizon for end in confirmations]
    j1,j2,j3 = 3,0,0
    for bad in (frozenset(),frozenset({"m0"}),frozenset({"m1"}),frozenset({"m2"})):
        gov = ["m0"] if order==ORDERS[0] else ["m0","m1","m2"]
        ks = [len({"m0","m1"}-bad), len(set(gov)-bad)] + [3-len(bad)]*(horizon-2)
        exposure = 0
        for a,n in zip(assets,legacy_hours):
            legacy_k = len(set(a["legacy"])-bad)
            if legacy_k < threshold:
                exposure += a["sats"]*n
            for t in range(n):
                ks[t] = min(ks[t],legacy_k)
        j1,j2,j3 = min(j1,min(ks[1:])),max(j2,sum(k<threshold for k in ks)),max(j3,exposure)
    return {"plan":tuple(plan),"confirmed_at":confirmations,"J1":j1,"J2":j2,"J3":j3,
            "remaining_count":len(remaining),"remaining_sats":sum(a["sats"] for a in remaining),
            "completion":None if remaining else max(confirmations),
            "fee":sum(a["fee"] for a,t in zip(assets,plan) if t),
            "weight":sum(a["weight"] for a,t in zip(assets,plan) if t)}


def objective(r,horizon):
    return r["remaining_sats"],-r["J1"],r["J2"],r["J3"],r["completion"] or horizon,r["fee"],r["weight"]


def dominates(a,b):
    return a != b and all(x<=y for x,y in zip(a,b))


def optimize_schedule(assets,horizon,capacity,fees,threshold,max_plans):
    plans = 0
    stopped = False
    fronts = {order:{} for order in ORDERS}
    used = [0]*horizon
    def walk(plan,remaining):
        nonlocal plans,stopped
        if plans>=max_plans:
            stopped=True
            return
        if len(plan)==len(assets):
            plans += 1
            for order,front in fronts.items():
                r = schedule_score(assets,horizon,plan,threshold,order)
                key = objective(r,horizon)
                if key not in front and not any(dominates(k,key) for k in front):
                    for k in list(front):
                        if dominates(key,k):
                            del front[k]
                    front[key]=r
            return
        a = assets[len(plan)]
        walk(plan+[0],remaining)
        if a["fee"]<=remaining:
            # Submissions whose confirmation is outside the evaluation horizon
            # have identical security exposure and strictly greater resource cost.
            for t in range(a["eligible"],horizon-a["delay"]):
                if not stopped and used[t]+a["weight"]<=capacity:
                    used[t]+=a["weight"]
                    walk(plan+[t],remaining-a["fee"])
                    used[t]-=a["weight"]
    walk([],fees)
    return {order:{"status":"bounded" if stopped else "exact","plans":plans,
                   "best":front[min(front)],"front":[front[k] for k in sorted(front)]} for order,front in fronts.items()}


def migration(seed,p):
    assets,horizon,capacity,fee,concentrated,binding = migration_inputs(seed)
    known = [{k:v for k,v in a.items() if k!="delay"} for a in assets]
    plans = {name:online(known,horizon,capacity,fee,name) for name in STRATEGIES}
    threshold=p["resilience_target"]
    exact=optimize_schedule(assets,horizon,capacity,fee,threshold,p["migration_max_plans"])
    rows = {}
    for order in ORDERS:
        results = {name:schedule_score(assets,horizon,plan,threshold,order) for name,plan in plans.items()}
        rows[order]={"online":results,"offline":exact[order]}
    return {"seed":seed,"assets":assets,"horizon":horizon,"capacity":capacity,"fee_budget":fee,
            "binding":binding,"concentrated":concentrated,"rows":rows}
