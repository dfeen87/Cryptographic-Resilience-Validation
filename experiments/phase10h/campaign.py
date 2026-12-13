"""Registered 128-pair deterministic synthetic campaign."""
from itertools import combinations, product
import json
from math import inf
from random import Random

from correspondence import Asset, Stage, Model, image, transfer
from oracle import brute

SEEDS = (10, 29, 73, 101)


def subsets(roots):
    roots = sorted(roots)
    return [frozenset(s) for n in range(len(roots)+1) for s in combinations(roots, n)]


def fixture(rng, index):
    cr = frozenset(("a", "b", "c"))
    ar = frozenset(("x", "y", "z") if index % 2 else ("x", "y"))
    mapped = sorted(ar)
    rng.shuffle(mapped)
    mapping = dict(zip(sorted(cr), mapped + ([rng.choice(mapped)] if len(mapped)==2 else [])))
    cs = frozenset(f for f in subsets(cr) if not f or rng.randrange(2))
    ms = frozenset({image(f, mapping) for f in cs} |
                   {f for f in subsets(ar) if rng.randrange(3)==0})
    def edges(states):
        return frozenset((f,g) for f,g in product(states, repeat=2) if f==g or rng.randrange(3)==0)
    # Sort before random draws: independent of PYTHONHASHSEED.
    def ordered_edges(states):
        states = sorted(states, key=lambda f: tuple(sorted(f)))
        return edges(states)
    ce = tuple(ordered_edges(cs) for _ in range(2))
    me = tuple(frozenset((image(f,mapping),image(g,mapping)) for f,g in e)
               | ordered_edges(ms) for e in ce)
    def event(roots):
        pool = subsets(roots)
        return tuple(rng.choice(pool) for _ in range(rng.randrange(4)))
    def abstract_event(ev):
        return tuple(image(c,mapping) for c in ev) + (event(ar) if rng.randrange(3)==0 else ())
    hours = [rng.randrange(4) for _ in range(3)]
    if not any(hours):
        hours[-1]=1
    vals = [rng.choice((0,1,100,5000000000)) for _ in range(2)]
    cst = tuple(Stage(h,event(cr),tuple(Asset(str(k),v,event(cr)) for k,v in enumerate(vals)))
                for h in hours)
    ast = tuple(Stage(s.hours,abstract_event(s.governance),
                      tuple(Asset(a.name,a.value,abstract_event(a.event)) for a in s.assets))
                for s in cst)
    tau = rng.randrange(1,4)
    return Model(cr,cs,ce,cst,tau),Model(ar,ms,me,ast,tau),mapping


def run():
    rows=[]
    strict=[0,0,0]
    counts=[0,0]
    for seed in SEEDS:
        rng=Random(seed)
        for i in range(32):
            c,a,mapping=fixture(rng,i)
            got=transfer(c,a,mapping)
            cv,cn=brute(c)
            av,an=brute(a)
            if got!=(cv,av):
                raise AssertionError((seed,i,got,cv,av))
            changes=(av[0]<cv[0],cv[1]<av[1],cv[2]<av[2])
            strict=[x+int(y) for x,y in zip(strict,changes)]
            counts=[counts[0]+cn,counts[1]+an]
            def encode(v):
                return ["infinity" if x==inf else x for x in v]
            rows.append(dict(seed=seed,index=i,concrete=encode(cv),abstract=encode(av),
                             traces=[cn,an],strict=list(changes)))
    return dict(seeds=list(SEEDS),pairs=len(rows),objective_coordinate_comparisons=6*len(rows),
                transfer_inequalities=3*len(rows),oracle_disagreements=0,
                strict_counts=strict,trace_occurrences=counts,rows=rows)


if __name__=="__main__":
    print(json.dumps(run(),sort_keys=True,indent=2))
