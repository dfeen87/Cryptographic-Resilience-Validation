"""Offline audit of the randomized 8F.2 digest and the 8F.3 trace count.

Run with Python 3.11+ from any directory. No SDK, archived oracle, network,
or third-party dependencies. Only the published sampler and report format
are shared by design. This applies to the four registered profiles only.
"""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEEDS = list(range(2026121201, 2026121206))
PROFILES = ("static-zero", "static-one", "persistent-one", "mobile-one")


def sample(seed, trial):
    # Reproduce the registered draw order, using integer root labels.
    counter = 0

    def draw(n):
        nonlocal counter
        while True:
            data = f"crv-8f2:{seed}:{trial}:{counter}".encode()
            counter += 1
            x = int(sha256(data).hexdigest()[:16], 16)
            if x < (2**64 // n) * n:
                return x % n

    n = 4 + draw(5)
    math = [i for i in range(n) if draw(3) == 0 and i != n - 1]
    dependencies = []
    for _ in range(4 + draw(3)):
        roots = {draw(n - 1)}
        roots.update(i for i in range(n - 1) if draw(5) == 0)
        dependencies.append(roots)
    # Generated reductions run only from lower to higher indices.
    # Propagate the triggering ancestors forward, once, in index order.
    sources = [{i} for i in range(n)]
    for a in math:
        for b in math:
            if b > a and draw(4) == 0:
                sources[b].update(sources[a])
    hits = [set().union(*(sources[i] for i in roots)) for roots in dependencies]
    values = [1 + draw(1000) for _ in range(2)]
    dwell = [0] + [1 + draw(4) for _ in range(3)]
    return n, math, hits, values, dwell, 1 + draw(3)


def minimal_sets(edges):
    """Construct a transversal antichain component by component."""
    family = {frozenset()}
    for edge in edges:
        extended = {s | {r} for s in family for r in edge}
        family = {s for s in extended if not any(t < s for t in extended)}
    return family


def traces(n, math):
    # -1 denotes no failure. A mathematical initiator is absorbing at budget one.
    for path in product(range(-1, n), repeat=4):
        if len(set(path)) == 1:
            if path[0] == -1:
                yield PROFILES[0], path
            yield PROFILES[1], path
        moves = [a for a, b in zip(path, path[1:]) if a != b]
        if all(a == -1 for a in moves):
            yield PROFILES[2], path
        if not set(moves).intersection(math):
            yield PROFILES[3], path


def row(seed, trial, counts, breakdown):
    n, math, hits, values, dwell, tau = sample(seed, trial)
    paths = list(traces(n, math))
    counts.update(p for p, _ in paths)
    table, gov = {}, []
    for arch in ("base", "shared"):
        extra = set() if arch == "base" else {n - 1}
        governance = minimal_sets([h | extra for h in hits[:-2]])
        gov.append(min(map(len, governance)))
        # Before confirmation each asset has a single settlement component.
        # Afterwards both components are required for settlement compromise.
        policies = [governance | minimal_sets([h]) for h in hits[-2:]]
        policies.append(governance | minimal_sets(hits[-2:]))
        cuts = {f: [min(len(s - {f}) for s in p) for p in policies]
                for f in range(-1, n)}
        for timing, q in (("early", 1), ("late", 3)):
            rewards = {}
            for t, hours in enumerate(dwell):
                for f, (a, b, c) in cuts.items():
                    pair = (a, b) if t < q else (c, c)
                    sats = sum(v for v, k in zip(values, pair) if k < tau)
                    rewards[t, f] = (min(pair), hours * (min(pair) < tau), hours * sats)
            for profile, path in paths:
                pay = [rewards[t, f] for t, f in enumerate(path)]
                key = arch, timing, profile
                j, h, w = table.get(key, (n + 1, 0, 0))
                table[key] = (min(j, *(r[0] for r in pay[1:])),
                              max(h, sum(r[1] for r in pay)),
                              max(w, sum(r[2] for r in pay)))

    changes, comparisons = {}, Counter()

    def compare(kind, left, right):
        a, b = table[left], table[right]
        if a[0] < b[0] or a[1] > b[1] or a[2] > b[2]:
            raise ValueError((seed, trial, left, right, a, b))
        comparisons[kind] += 1
        delta = changes.setdefault(kind, [0, 0, 0])
        for i in range(3):
            delta[i] += int(a[i] != b[i])
            if kind == "nested_adversaries":
                breakdown[left[2], right[2], i] += int(a[i] != b[i])

    for arch, timing, p in table:
        if arch == "base":
            compare("shared_incidence", (arch, timing, p), ("shared", timing, p))
        if timing == "early":
            compare("earlier_confirmation", (arch, timing, p), (arch, "late", p))
        if p != PROFILES[-1]:
            compare("nested_adversaries", (arch, timing, p),
                    (arch, timing, PROFILES[PROFILES.index(p) + 1]))
    return dict(seed=seed, trial=trial, root_count=n, governance_cut=gov,
                settlement_cut=[1, 1], value_sats=sum(values), dwell_hours=dwell,
                target_cut=tau, comparisons=comparisons, strict_coordinate_changes=changes,
                cells=[dict(architecture=a, confirmation=t, profile=p, objectives=z)
                       for (a, t, p), z in sorted(table.items())])


def main():
    qualification = json.loads((ROOT / "reports/phase8f/verified_qualification.json").read_bytes())
    counts, breakdown = Counter(), Counter()
    rows = [row(s, t, counts, breakdown) for s in SEEDS for t in range(8)]
    kinds = list(rows[0]["comparisons"])
    report = dict(
        profile="phase8f2-registered-synthetic-v1", sdk_version="1.2.0",
        seeds=SEEDS, trials_per_seed=8, base_architectures=len(rows),
        assessment_cells=sum(len(r["cells"]) for r in rows),
        comparison_counts={k: sum(r["comparisons"][k] for r in rows) for k in kinds},
        strict_coordinate_changes={k: [sum(r["strict_coordinate_changes"][k][i] for r in rows)
                                       for i in range(3)] for k in kinds},
        strict_governance_cut_decreases=sum(r["governance_cut"][0] > 1 for r in rows),
        rows=rows, limitations=["synthetic_generator_population_only", "paired_not_independent_cells",
                                "conditional_declared_models", "no_operational_assurance",
                                "no_independent_global_optimality_proof"])
    data = json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n"
    digest = sha256(data.encode()).hexdigest()
    if digest != qualification["report_file_sha256"]["randomized"]:
        raise ValueError(f"Randomized report mismatch: {digest}")
    # Every profile/path occurs for both graphs and both confirmation schedules.
    totals = {p: 4 * counts[p] for p in PROFILES}
    if sum(totals.values()) != qualification["reference"]["randomized_admissible_traces"]:
        raise ValueError(totals)
    print("8F.2 SHA-256", digest)
    print("Cells", report["assessment_cells"], "trace occurrences", sum(totals.values()), totals)
    for a, b in zip(PROFILES, PROFILES[1:]):
        print(a, "to", b, [breakdown[a, b, i] for i in range(3)])
    for record in qualification["scaling"]["structural_intervals"]:
        n = record["roots"]
        lower = next((k for k in range(1, n) if sum(comb(n, i) for i in range(1, k+1)) > 2048), n)
        if (lower, n) != (record["lower"], record["upper"]):
            raise ValueError(record)
    print("Structural interval calculation matched all six cases")


if __name__ == "__main__":
    main()
