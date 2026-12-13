"""Exploratory sharp audit of the independent-token approximation, after fixing B."""
from collections import Counter
from itertools import product
import json

from containment import Probe, System, Token, powerset
from information import deficit, rank
from test_information import best_count


def audit(tokens, capacities, masks, public=()):
    """Return a largest simultaneous deletion preserving both ranks.

    Remove the granted and persistently observed tokens first. Include their
    parity observations in public. Use a common terminal deadline throughout.
    """
    keys = frozenset(t.key for t in tokens)
    if len(keys) != len(tokens) or masks.keys() != keys:
        raise ValueError("one mask per remaining token")

    def ranks(selected):
        return (len(selected) - deficit(selected, capacities),
                rank(public + tuple(masks[t.key] for t in selected)) - rank(public))

    full = ranks(tokens)
    best = frozenset()
    for removed in powerset(keys):
        if len(removed) > len(best) and ranks([t for t in tokens if t.key not in removed]) == full:
            best = removed
    return best


def challenge():
    """All 3-token, 2-slot incidence graphs × all 3-row binary 2-column matrices."""
    histogram = Counter()
    for windows in product(range(4), repeat=3):
        tokens = tuple(Token(k, frozenset(), frozenset(
            t for t in range(2) if w >> t & 1)) for k, w in zip("abc", windows))
        caps = (1, 1)
        requests = tuple(powerset("abc"))

        def residual(masks, bits, s):
            route = tuple((k, 1) for k in sorted(s))
            m = System(caps, frozenset(), tokens, frozenset(), (), (Probe(1, 1, (route,)),))
            count = best_count(m, masks, (), 0, bits)
            if count <= 0 or count & (count - 1):
                raise AssertionError("non-dyadic optimum")
            return bits - (count.bit_length() - 1)

        independent = [residual(dict(a=1, b=2, c=4), 3, s) for s in requests]
        for rows in product(range(4), repeat=3):
            masks = dict(zip("abc", rows))
            witness = audit(tokens, caps, masks)
            errors = [base - residual(masks, 2, s) for base, s in zip(independent, requests)]
            if min(errors) < 0 or max(errors) != len(witness) or errors[-1] != len(witness):
                raise AssertionError((windows, rows, errors, witness))
            histogram[len(witness)] += 1
    return dict(pairs=sum(histogram.values()), requests=8 * sum(histogram.values()),
                sharp_error_bits=dict(histogram), discrepancies=0)


if __name__ == "__main__":
    print(json.dumps(challenge(), indent=2, sort_keys=True))
