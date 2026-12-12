"""Interval-valued paired inference with seed-cluster resampling."""
from collections import Counter, defaultdict
from random import Random
from statistics import mean,median


def band(record, metric="cut", budget=1):
    lo,hi = record["lo"],record["hi"]
    if lo is None:
        if metric=="cut":
            return None
        return (0,0)
    if metric=="singleton":
        return (int(lo==hi==1),int(lo<=1<=hi))
    if metric=="under_target":
        return (int(hi<budget+2),int(lo<budget+2))
    return lo,hi


def delta(t,b):
    return None if t is None or b is None else (t[0]-b[1],t[1]-b[0])


def point(x):
    return x,x


def quantile(values, p):
    i = p*(len(values)-1)
    a = int(i)
    return values[a]+(i-a)*(values[min(a+1,len(values)-1)]-values[a])


def paired(rows,p):
    groups=defaultdict(list)
    unavailable=0
    for seed,value in rows:
        if value is None:
            unavailable+=1
        else:
            groups[seed].append(value)
    if not groups:
        return {"n":0,"unavailable":unavailable}
    values = [v for vs in groups.values() for v in vs]
    cluster = [tuple(mean(v[i] for v in groups[g]) for i in (0,1)) for g in sorted(groups)]
    lower,upper = zip(*cluster)
    rng=Random(p["bootstrap_seed"])
    boot=[[],[]]
    for _ in range(p["bootstrap_draws"]):
        indices = rng.choices(range(len(cluster)),k=len(cluster))
        for dst,src in zip(boot,(lower,upper)):
            dst.append(mean(src[i] for i in indices))
    for x in boot:
        x.sort()
    intervals={}
    for k,tail in (("ordinary_95",.025),("familywise_95",p["familywise_alpha"]/(2*p["primary_comparisons"]))):
        intervals[k]=[quantile(boot[0],tail),quantile(boot[1],1-tail)]
    labels = Counter("positive" if l>0 else "negative" if h<0 else "tie" if l==h==0 else "uncertain" for l,h in values)
    return {"n":len(values),"clusters":len(cluster),"unavailable":unavailable,"mean":[mean(lower),mean(upper)],
            "median":[median(v[0] for v in values),median(v[1] for v in values)],
            "range":[min(v[0] for v in values),max(v[1] for v in values)],"counts":dict(labels),"intervals":intervals,
            "prefix_means":{str(n):[mean(lower[:n]),mean(upper[:n])] for n in (8,16,32) if n<=len(cluster)},
            "leave_one_out_range":[min((sum(lower)-x)/(len(cluster)-1) for x in lower),
                                   max((sum(upper)-x)/(len(cluster)-1) for x in upper)] if len(cluster)>1 else None}


def aggregate(s,a,t,m,p):
    primary=defaultdict(list)
    profiles=defaultdict(list)
    radii=defaultdict(list)
    unknown=defaultdict(list)
    sensitivities=defaultdict(list)
    gaps=Counter()
    for row in s:
        seed=row["seed"]
        cases=row["cases"]
        s1=delta(band(cases["infra_add:100"],"singleton"),band(cases["infra_add:0"],"singleton"))
        s2=delta(band(cases["admin_replace:100"]),band(cases["admin_replace:0"]))
        primary["S1"].append((seed,s1));primary["S2"].append((seed,s2))
        profiles[row["family"]].append((seed,s1))
        sensitivities[f"S1:density:{row['density']}"].append((seed,s1))
        sensitivities[f"S1:coupled:{row['coupled']}"].append((seed,s1))
        sensitivities[f"S2:family:{row['family']}"].append((seed,s2))
        unknown[row["family"]].append((seed,delta(band(cases["unknown:25"]),band(cases["infra_add:0"]))))
        for kind in ("infra_add","admin_add","admin_replace"):
            prev=None
            for r in p["structural_radii_percent"]:
                v=cases[f"{kind}:{r}"]
                radii[kind,r].append((seed,band(v,"under_target")))
                if prev is not None and prev["lo"]-v["hi"]>=2:
                    gaps[kind,r]+=1
                prev=v
    factors=defaultdict(list)
    masking=Counter()
    for row in a:
        seed=row["seed"];cells=row["cells"]
        outcomes=[band(c["total"]) for c in cells]
        primary["A1"].append((seed,delta(outcomes[31],outcomes[0])))
        for branch in (0,32):
            for i in range(5):
                key=f"{branch}:{i}"
                comparisons=[delta(outcomes[branch+j+(1<<i)],outcomes[branch+j]) for j in range(32) if not j&(1<<i)]
                factors[key].append((seed,tuple(mean(x[k] for x in comparisons) for k in (0,1))))
            for response in ("gov","outage","total"):
                d=delta(band(cells[31+branch][response]),band(cells[branch][response]))
                factors[f"{branch}:{response}_all"].append((seed,d))
            for j in range(1,32):
                if j.bit_count()<3:
                    continue
                # Boolean contrast evaluated at the all-off background with other factors fixed.
                lo,hi=0,0
                for k in range(32):
                    if k&j!=k:
                        continue
                    l,h=outcomes[branch+k]
                    if (j.bit_count()-k.bit_count())%2:
                        lo,hi=lo-h,hi-l
                    else:
                        lo,hi=lo+l,hi+h
                factors[f"{branch}:interaction_{j}"].append((seed,(lo,hi)))
        if cells[31]["gov"]["lo"]>cells[0]["gov"]["hi"]:
            masking["classical_gov_gain"]+=1
            if outcomes[31]==outcomes[0] and outcomes[31][0]==outcomes[31][1]:
                masking["classical_gain_masked"]+=1
    traj=defaultdict(list)
    overlaps=Counter()
    non_nested=Counter()
    for row in t:
        seed=row["seed"];base=row["results"]["static"]
        for model,r in row["results"].items():
            for metric in ("J1","J2","J3"):
                denom=row["asset_hours"] if metric=="J3" else 1
                d=point((r[metric]-base[metric])/denom)
                traj[model,metric].append((seed,d))
                if model=="mobile" and metric in ("J2","J3"):
                    comparison={"J2":"T1","J3":"T2"}[metric]
                    primary[comparison].append((seed,d))
                    sensitivities[f"{comparison}:budget:{row['budget']}"].append((seed,d))
                    sensitivities[f"{comparison}:rotating:{row['rotating']}"].append((seed,d))
            overlaps[model]+=not r["optimizer_overlap"]
        for metric in ("J2","J3"):
            x=row["results"]["early"][metric]-row["results"]["late"][metric]
            non_nested[f"{metric}:{(x>0)-(x<0)}"]+=1
    migration=defaultdict(list)
    counts=Counter()
    for row in m:
        seed=row["seed"];denom=sum(x["sats"] for x in row["assets"])*row["horizon"]
        for direction,case in row["rows"].items():
            base=case["online"]["largest"]
            off=case["offline"]
            for name,r in {**case["online"],"offline":off["best"]}.items():
                complete=not r["remaining_count"]
                counts[f"{name}:complete"]+=complete
                bound=(r["J3"]-base["J3"])/denom
                migration[name,"unconditional"].append((seed,point(bound)))
                migration[name,"both_complete"].append((seed,point(bound) if complete and not base["remaining_count"] else None))
                for k in ("J1","J2","remaining_sats","fee","weight","completion"):
                    d=None if r[k] is None or base[k] is None else point(r[k]-base[k])
                    migration[name,k].append((seed,d))
                if name=="batch":
                    primary["M1"].append((seed,point(bound)))
                    for k in ("binding","concentrated","capacity","horizon"):
                        sensitivities[f"M1:{k}:{row[k]}"].append((seed,point(bound)))
                counts[f"{name}:offline_dominated"]+=r.get("dominated_by_offline",False)
            l,b=case["online"]["largest"],case["online"]["batch"]
            counts["batch_lower_exposure_with_more_unsettled"]+=b["J3"]<l["J3"] and b["remaining_sats"]>l["remaining_sats"]
            counts["exact_oracles"]+=off["status"]=="exact"
    def summarize(mapping):
        return {":".join(map(str,k)) if isinstance(k,tuple) else k:paired(v,p) for k,v in mapping.items()}
    return {"primary":summarize(primary),"structural_by_family":summarize(profiles),"fall_below_target":summarize(radii),
            "unknown_root":summarize(unknown),"grid_drops_ge_2":{f"{k}:{r}":n for (k,r),n in gaps.items()},
            "factorial":summarize(factors),"classical_masking":dict(masking),"trajectories":summarize(traj),
            "non_nested":dict(non_nested),"disjoint_optimizer_sets":dict(overlaps),
            "migration":summarize(migration),"migration_counts":dict(counts),"sensitivity":summarize(sensitivities)}
