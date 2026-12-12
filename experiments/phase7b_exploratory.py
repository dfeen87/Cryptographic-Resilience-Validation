"""Explicit Phase 7B.E1 finite counterexample to identical exposure optimizers."""
import itertools
import json

from experiments.phase7b_temporal import reductions_in_trace, score, subsets


def explore():
    stages = [
        {"hours": 1, "governance": [["a", "b"]], "assets": []},
        {"hours": 1, "governance": [["a", "b"]], "assets": []},
        {"hours": 1, "governance": [["c", "d", "e"]],
         "assets": [{"id": "incoming", "sats": 1000, "cuts": [["e", "f"]]}]},
        {"hours": 1, "governance": [["c", "d", "e"]],
         "assets": [{"id": "successor", "sats": 1000, "cuts": [["a", "c", "e"]]}]},
    ]
    remedies = {2: frozenset({"a", "b"})}
    results = {}
    for name in ("static_full", "unrestricted_mobile", "persistent", "remediated", "rate_limited"):
        feasible = [(trace, score(stages, trace, 2))
                    for trace in itertools.product(subsets("abcdef", 1), repeat=4)
                    if reductions_in_trace(name, trace, frozenset(), remedies, 0)]
        best = [min(values[0] for _, values in feasible), max(values[1] for _, values in feasible),
                max(values[2] for _, values in feasible)]
        optimizers = [{trace for trace, values in feasible if values[i] == best[i]} for i in range(3)]
        witnesses = [[list(f) for f in min(paths, key=lambda t: tuple(tuple(sorted(f)) for f in t))]
                     for paths in optimizers]
        results[name] = {"J1_J2_J3": best, "optimizers": witnesses, "admissible": len(feasible),
                         "J2_J3_optimizer_overlap": len(optimizers[1] & optimizers[2])}
    return {"classification": "Exploratory / Proposed / Modeled", "addendum": "7B.E1", "stages": stages,
            "declared_remediations": {"2": ["a", "b"]}, "results": results}


if __name__ == "__main__":
    print(json.dumps(explore(), indent=2, sort_keys=True))
