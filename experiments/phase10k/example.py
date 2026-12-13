"""From contradictory observations to a counterexample with a tight certificate."""
from itertools import combinations
import json

from dynamics import objectives, profiles
from fixtures import branches, scope_world, views_of
from obligations import minimum_budget, obstructions
from transfer import transfer


def example():
    views = views_of(3)
    ledger = branches(3)
    indices = frozenset(range(3))
    patterns = [frozenset(c) for k in range(4) for c in combinations(range(3), k)]
    pairs = [p for p in patterns if len(p) == 2]

    def evaluate(windows):
        worlds = [scope_world(ledger, windows, p, 3) for p in patterns]
        rows = profiles(worlds, views, threshold=1, budget=1)
        amounts = tuple(sorted({tuple(x for _, x in row) for row in rows}))
        return worlds, amounts, objectives(rows, views, 1)

    _, d, jd = evaluate([indices])
    models, m, jm = evaluate(pairs)
    costs = {s: minimum_budget(models, views, 1, [(t, 1) for t in s]) for s in patterns}
    factor, (witness,) = transfer(d, m)
    return dict(shared=jd, pair_scopes=jm, comparison_frontier=m,
                minimal_missing=[sorted(s) for s in sorted(obstructions(costs, 1), key=sorted)],
                full_budget=costs[indices], multiplier=str(factor),
                cover=list(map(str, witness.cover)), prices=list(map(str, witness.price)))


if __name__ == "__main__":
    print(json.dumps(example(), indent=2, allow_nan=False))
