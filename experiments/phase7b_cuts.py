"""Independent, finite cut references for proposed synthetic experiments."""
from __future__ import annotations

import itertools
import math
import re
import subprocess
import time

STRATA = ("math", "prim", "impl", "infra", "auth")


def family(spec):
    return [target for targets in spec["paths"].values() for target in targets]


def saturated(spec, initial):
    closed = set(initial)
    while True:
        next_set = closed | {b for a in closed for b in spec["edges"].get(a, ())}
        if next_set == closed:
            return closed
        closed = next_set


def outcome(spec, roots, targets=None):
    closure = saturated(spec, roots)
    damaged = {c for c, rs in spec["deps"].items() if closure.intersection(rs)}
    return any(damaged.issuperset(target) for target in (family(spec) if targets is None else targets))


def oracle(spec, targets=None, failed=(), allowed=None, all_witnesses=True):
    """Direct footprint union with exhaustive minimum-cardinality witnesses."""
    targets = family(spec) if targets is None else targets
    failed = set(failed)
    candidates = set(spec["roots"]) if allowed is None else set(allowed)
    if (failed | candidates) - spec["roots"].keys():
        raise ValueError("Cut query references a root outside the declared inventory")
    names = sorted({c for target in targets for c in target})
    bits = {c: 1 << i for i, c in enumerate(names)}
    masks = [sum(bits[c] for c in set(target)) for target in targets]

    def damage(initial):
        cl = saturated(spec, initial)
        return sum(bits[c] for c in names if cl.intersection(spec["deps"][c]))

    covered = damage(failed)
    remaining = [m & ~covered for m in masks]
    if 0 in remaining:
        return 0, [[]]
    impacts = [(r, damage((r,)) & ~covered) for r in sorted(candidates - failed)]
    impacts = [(r, m) for r, m in impacts if m]
    possible = 0
    for _, mask in impacts:
        possible |= mask
    feasible = [m for m in remaining if m & possible == m]
    if not feasible:
        return None, []
    # A feasible k-component target can always be hit using at most k roots.
    for k in range(1, min(m.bit_count() for m in feasible) + 1):
        witnesses = []
        for combo in itertools.combinations(impacts, k):
            union = 0
            for _, impact in combo:
                union |= impact
            if any(m & union == m for m in feasible):
                witnesses.append([root for root, _ in combo])
                if not all_witnesses:
                    return k, witnesses
        if witnesses:
            return k, witnesses
    raise AssertionError("Feasible targets had no enumerated cover")


def literal_or(terms):
    return "(or " + " ".join(terms) + ")" if terms else "false"


def literal_and(terms):
    return "(and " + " ".join(terms) + ")" if terms else "true"


def smt_text(spec, timeout_ms):
    """Build a Boolean initiating-root formula using transitive matrix closure."""
    roots = sorted(spec["roots"])
    index = {r: i for i, r in enumerate(roots)}
    n = len(roots)
    reach = [[i == j for j in range(n)] for i in range(n)]
    for a, bs in spec["edges"].items():
        for b in bs:
            reach[index[a]][index[b]] = True
    for m in range(n):
        for i in range(n):
            if reach[i][m]:
                for j in range(n):
                    reach[i][j] |= reach[m][j]
    variables = [f"x{i}" for i in range(n)]
    components = {}
    for c, dependencies in spec["deps"].items():
        js = [index[r] for r in dependencies]
        components[c] = literal_or([variables[i] for i in range(n) if any(reach[i][j] for j in js)])
    targets = family(spec)
    formula = literal_or([literal_and([components[c] for c in t]) for t in targets])
    prefix = [f"(set-option :timeout {timeout_ms})", "(set-logic QF_LIA)",
              *[f"(declare-const {v} Bool)" for v in variables],
              f"(assert {formula})",
              "(define-fun count () Int (+ 0 " + " ".join(f"(ite {v} 1 0)" for v in variables) + "))"]
    max_needed = min(n, max(map(len, targets), default=0))
    return roots, variables, prefix, max_needed


def smt_cut(spec, timeout_ms, process_limit):
    start = time.perf_counter()
    roots, variables, prefix, upper_cap = smt_text(spec, timeout_ms)
    commands = prefix[:]
    for size in range(upper_cap + 1):
        commands += ["(push 1)", f"(assert (<= count {size}))",
                     f'(echo "bound-{size}")', "(check-sat)", "(pop 1)"]

    def solve(lines):
        run = subprocess.run(["z3", "-in"], input="\n".join(lines) + "\n", capture_output=True,
                             text=True, timeout=process_limit)
        if run.returncode or run.stderr or "(error" in run.stdout:
            raise RuntimeError(run.stderr or run.stdout)
        return run.stdout

    lower = 0
    upper = None
    witness = None
    observed = {}
    status = "resource_limit"
    try:
        lines = solve(commands).splitlines()
        observed = {int(key.removeprefix("bound-")): val for key, val in zip(lines[::2], lines[1::2])}
        lower = max([0] + [k + 1 for k, decision in observed.items() if decision == "unsat"])
        sat = [k for k, decision in observed.items() if decision == "sat"]
        if sat:
            bound = min(sat)
            model = solve(prefix + [f"(assert (<= count {bound}))", "(check-sat)",
                                    "(get-value (" + " ".join(variables) + "))"])
            witness = [roots[int(i)] for i, val in re.findall(r"\(x(\d+) (true|false)\)", model)
                       if val == "true"]
            if not model.startswith("sat") or not outcome(spec, witness) or not lower <= len(witness) <= bound:
                raise AssertionError("SMT witness did not verify against direct saturation")
            upper = len(witness)
            status = "optimal" if lower == upper else "bounded"
        elif observed.get(upper_cap) == "unsat":
            # A feasible target always has a cover of <= its cardinality.
            lower = None
            status = "infinite"
    except subprocess.TimeoutExpired:
        pass
    return {"status": status, "lower": lower, "upper": upper, "witness": witness,
            "bound_checks": observed, "wall_ms": round((time.perf_counter() - start) * 1000, 3)}


def worst_case(kappa, budget):
    return None if kappa is None else max(0, kappa - budget)


def min_finite(cuts):
    return min((x for x in cuts if x is not None), default=None)


def cut_record(spec, budgets, targets=None, allowed=None):
    k, witnesses = oracle(spec, targets, allowed=allowed)
    residual = {}
    for b in budgets:
        selected = witnesses[0][:b] if witnesses else []
        kf, residual_witnesses = oracle(spec, targets, failed=selected, allowed=allowed)
        if kf != worst_case(k, b):
            raise AssertionError((b, k, kf))
        residual[str(b)] = {"cut": kf, "F": selected, "witnesses": residual_witnesses}
    return {"cut": k, "witnesses": witnesses, "worst_case": residual}
