"""Declared histories, kept separate from both solvers. All assets and identities synthetic."""
from itertools import combinations
from containment import Probe, System, Token

FS = frozenset
DWELL = (1, 2, 1, 3)
FRESH = (0, 1, 2, 3)
STATIC = (0, 0, 0, 0)
VERSIONS = (0, 1, 0, 2)
Q = "classical"


def committee(versions=FRESH, *, legacy=(), endpoint="final", shared=None,
              recovery=None, pq=None, inherited=False, conflicts=()):
    """Three of four authorization lanes. A returned version re-enables old grants."""
    if (endpoint not in ("gate", "final") or shared not in (None, "host", "operator")
            or recovery not in (None, "separate", "correlated", "classical")
            or pq not in (None, "distinct", "common", "lost")
            or len(versions) != 4 or not set(legacy) <= set(range(4))):
        raise ValueError("scenario")
    if inherited:
        # A deterministic derivation from a captured credential gives the same
        # capability for every future version, even if the labels change.
        versions = STATIC
    tokens = [Token(Q, FS(), FS())]
    known = {Q}
    permanent = {Q}
    for version in sorted(set(versions)):
        window = FS(i for i, v in enumerate(versions) if v == version)
        for role in range(4):
            suppliers = {f"device:{role}", f"admin:{role}"}
            if shared is not None:
                suppliers.add(shared)
            tokens.append(Token(f"{version}/{role}", FS(suppliers), window))
    if pq:
        for k in ("ML", "SLH"):
            roots = {"math:" + k}
            if pq == "common":
                roots.add("verifier")
            tokens.append(Token(k, FS(roots), FS()))
            permanent.add(k)
            if pq == "lost":
                known.add(k)
    if recovery in ("separate", "correlated"):
        for key in ("r1", "r2"):
            roots = {key}
            if recovery == "correlated":
                roots.add("recovery-admin")
            tokens.append(Token(key, FS(roots), FS()))
    probes, available = [], []
    for t, version in enumerate(versions):
        # An honest primary path exists at every observation, with one spare lane.
        active = [f"{version}/{i}" for i in range(4)]
        available.append(permanent.union(active))
        paths = [tuple((k, t) for k in (*sorted(permanent), *committee))
                 for committee in combinations(active, 3)]
        # A delegated controller installed at slot 0 remains empowered.
        if recovery:
            control = () if recovery == "classical" else (("r1", 0), ("r2", 0))
            paths.append(((Q, 0),) + control)
        if endpoint == "final" and t in legacy:
            paths.append(((Q, t),))
        weight = DWELL[t] * (1 if endpoint == "gate" else 100)
        probes.append(Probe(t, weight, tuple(paths)))
    roots = FS().union(*(tok.roots for tok in tokens))
    return (System((1,) * 4, roots, tuple(tokens), FS(known), tuple(conflicts), tuple(probes)),
            available)


def scenarios():
    return {
        "static": committee(STATIC),
        "two_periods": committee((0, 0, 1, 1)),
        "fresh": committee(),
        "returned_epoch": committee(VERSIONS),
        "derived_from_old": committee(inherited=True),
        "shared_host": committee(shared="host"),
        "shared_admin": committee(shared="operator"),
        "independent_recovery": committee(recovery="separate"),
        "shared_recovery": committee(recovery="correlated"),
        "classical_recovery": committee(recovery="classical"),
        "hybrid_distinct": committee(pq="distinct"),
        "hybrid_shared_verifier": committee(pq="common"),
        "hybrid_both_lost": committee(pq="lost"),
        "external_gate": committee(legacy=range(4), endpoint="gate"),
        "legacy_final": committee(legacy=range(4)),
        "migration": committee(legacy=(0,)),
        "migration_reversal": committee(legacy=(0, 2)),
    }


def heterogeneous(rng):
    roots = FS("abcd")
    keys = "uvwxy"
    caps = tuple(rng.choice((0, 1, 1, 2)) for _ in range(3))

    def subset(universe):
        return FS(x for x in sorted(universe) if rng.randrange(3) == 0)

    tokens = tuple(Token(k, subset(roots), subset(range(3))) for k in keys)
    prior = subset(keys)
    conflicts = tuple(subset(roots) for _ in range(rng.randrange(3)))
    probes = []
    for t in range(3):
        paths = tuple(tuple((k, rng.randrange(t + 1)) for k in
                            rng.choices(keys, k=rng.randrange(1, 5)))
                      for _ in range(rng.randrange(1, 4)))
        probes.append(Probe(t, rng.randrange(8), paths))
    return System(caps, roots, tokens, prior, conflicts, tuple(probes))
