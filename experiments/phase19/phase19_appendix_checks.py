"""Zero-dependency Appendix A bounded checks for Phase 19 (Track A).

Implements every check in Appendix A Table 19 of *Two-Strand Ledger-Wallet
Pairing* (V4.2) using only the Python standard library, and writes
deterministic evidence to ``experiments/phase19/phase19_appendix_evidence.json``.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys


HERE = Path(__file__).resolve().parent
DEFAULT_OUT = HERE / "phase19_appendix_evidence.json"


def _frac_str(value: Fraction) -> str:
    return f"{value.numerator}/{value.denominator}" if value.denominator != 1 else str(value.numerator)


def _canonical_json(obj: object) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n"


def check_interval_cuts(
    weights: list[int],
    releases: list[int],
    deadlines: list[int],
    kappa: list[int],
) -> tuple[bool, list[dict[str, int]]]:
    """Check contiguous interval cut conditions for [a, b] in 1..H."""
    horizon = len(kappa)
    if any(d < r or r < 1 or d > horizon for r, d in zip(releases, deadlines)):
        return False, [{"error": 1}]
    violations: list[dict[str, int]] = []
    for a in range(1, horizon + 1):
        cap_sum = 0
        for b in range(a, horizon + 1):
            cap_sum += kappa[b - 1]
            demand = sum(
                w for w, r, d in zip(weights, releases, deadlines) if a <= r and d <= b
            )
            if demand > cap_sum:
                violations.append({"a": a, "b": b, "demand": demand, "capacity": cap_sum})
    return len(violations) == 0, violations


def divisible_weight_unit_feasible(
    weights: list[int],
    releases: list[int],
    deadlines: list[int],
    kappa: list[int],
) -> bool:
    """Recursive memoized exact integer weight-unit assignment oracle."""
    num_claims = len(weights)
    horizon = len(kappa)
    if any(d < r or r < 1 or d > horizon for r, d in zip(releases, deadlines)):
        return False
    if sum(weights) > sum(kappa):
        return False

    # Check each claim individually has enough slot capacity in [r_i, d_i].
    for w, r, d in zip(weights, releases, deadlines):
        if w > sum(kappa[r - 1 : d]):
            return False

    @lru_cache(maxsize=None)
    def solve(idx: int, rem_units: int, min_slot: int, rem_cap: tuple[int, ...]) -> bool:
        if idx == num_claims:
            return True
        if rem_units == 0:
            next_idx = idx + 1
            if next_idx == num_claims:
                return True
            return solve(next_idx, weights[next_idx], releases[next_idx], rem_cap)
        end_slot = deadlines[idx]
        # Remaining units must fit in [min_slot, end_slot].
        if sum(rem_cap[min_slot - 1 : end_slot]) < rem_units:
            return False
        for t in range(min_slot, end_slot + 1):
            if rem_cap[t - 1] > 0:
                nxt = list(rem_cap)
                nxt[t - 1] -= 1
                if solve(idx, rem_units - 1, t, tuple(nxt)):
                    return True
        return False

    if num_claims == 0:
        return True
    return solve(0, weights[0], releases[0], tuple(kappa))


def enumerate_indivisible_schedules(
    weights: list[int],
    releases: list[int],
    deadlines: list[int],
    kappa: list[int],
) -> list[tuple[int, ...]]:
    """Exhaustively enumerate all feasible complete indivisible schedules."""
    horizon = len(kappa)
    if any(d < r or r < 1 or d > horizon for r, d in zip(releases, deadlines)):
        return []
    ranges = [range(r, d + 1) for r, d in zip(releases, deadlines)]
    feasible: list[tuple[int, ...]] = []
    for sched in itertools.product(*ranges):
        loads = [0] * horizon
        for w, slot in zip(weights, sched):
            loads[slot - 1] += w
        if all(load <= cap for load, cap in zip(loads, kappa)):
            feasible.append(sched)
    return feasible


def max_indivisible_completed(
    weights: list[int],
    releases: list[int],
    deadlines: list[int],
    kappa: list[int],
) -> int:
    """Exact maximum number of individually schedulable claims via DP/search."""
    num_claims = len(weights)
    horizon = len(kappa)
    valid_indices = [
        i for i, (r, d) in enumerate(zip(releases, deadlines)) if 1 <= r <= d <= horizon
    ]

    @lru_cache(maxsize=None)
    def best(pos: int, rem_cap: tuple[int, ...]) -> int:
        if pos == len(valid_indices):
            return 0
        idx = valid_indices[pos]
        res = best(pos + 1, rem_cap)
        w = weights[idx]
        for t in range(releases[idx], deadlines[idx] + 1):
            if rem_cap[t - 1] >= w:
                nxt = list(rem_cap)
                nxt[t - 1] -= w
                cand = 1 + best(pos + 1, tuple(nxt))
                if cand > res:
                    res = cand
        return res

    if num_claims == 0:
        return 0
    return best(0, tuple(kappa))


def run_edf(
    weights: list[int],
    releases: list[int],
    deadlines: list[int],
    kappa: list[int],
    *,
    desc: bool = False,
) -> dict[str, object]:
    """Non-blocking skipped-item slot-by-slot EDF scheduler (asc or desc tie-break)."""
    horizon = len(kappa)
    num_claims = len(weights)
    rem = list(kappa)
    assignments: list[int | None] = [None] * num_claims
    valid_items = [
        i for i in range(num_claims) if 1 <= releases[i] <= deadlines[i] <= horizon
    ]
    ordered = sorted(
        valid_items,
        key=lambda i: (deadlines[i], -weights[i] if desc else weights[i], i),
    )
    for t in range(1, horizon + 1):
        for i in ordered:
            if assignments[i] is None and releases[i] <= t <= deadlines[i]:
                if weights[i] <= rem[t - 1]:
                    rem[t - 1] -= weights[i]
                    assignments[i] = t
    completed = sum(1 for a in assignments if a is not None)
    return {
        "order": "desc" if desc else "asc",
        "complete": completed == num_claims and len(valid_items) == num_claims,
        "completed_count": completed,
        "total_claims": num_claims,
        "assignments": assignments,
        "remaining_capacity": rem,
    }


def check_unit_deadline_profiles_exhaustive() -> dict[str, object]:
    """Check 1: All 3^4 = 81 deadline profiles for M=4, H=3, kappa=(1, 1, 2)."""
    m, h = 4, 3
    kappa = [1, 1, 2]
    weights = [1] * m
    releases = [1] * m
    feasible_count = 0
    infeasible_count = 0
    agreements = 0
    for d_tuple in itertools.product((1, 2, 3), repeat=m):
        deadlines = list(d_tuple)
        prefix_ok = all(
            sum(1 for di in deadlines if di <= t) <= sum(kappa[:t])
            for t in range(1, h + 1)
        )
        exact_ok = len(enumerate_indivisible_schedules(weights, releases, deadlines, kappa)) > 0
        edf_ok = bool(run_edf(weights, releases, deadlines, kappa, desc=False)["complete"])
        if prefix_ok == exact_ok == edf_ok:
            agreements += 1
        if exact_ok:
            feasible_count += 1
        else:
            infeasible_count += 1
    assert agreements == 81
    assert feasible_count == 27
    assert infeasible_count == 54
    return {
        "total_profiles": 81,
        "three_way_agreements": agreements,
        "feasible": feasible_count,
        "infeasible": infeasible_count,
        "M": m,
        "H": h,
        "kappa": kappa,
    }


def check_weighted_and_unit_interval_cuts() -> tuple[dict[str, object], dict[str, object]]:
    """Checks 2 & 3: 500 seeded instances with Random(191216) for weighted cuts and unit windows."""
    rng = random.Random(191216)
    weighted_mismatches = 0
    weighted_feasible = 0
    unit_mismatches = 0
    unit_feasible = 0

    for _ in range(500):
        h = rng.randint(1, 5)
        m = rng.randint(1, 5)
        weights = [rng.randint(1, 3) for _ in range(m)]
        releases = [rng.randint(1, h) for _ in range(m)]
        deadlines = [rng.randint(r, h) for r in releases]
        kappa = [rng.randint(0, 5) for _ in range(h)]

        cuts_w, _ = check_interval_cuts(weights, releases, deadlines, kappa)
        oracle_w = divisible_weight_unit_feasible(weights, releases, deadlines, kappa)
        if cuts_w != oracle_w:
            weighted_mismatches += 1
        if oracle_w:
            weighted_feasible += 1

        unit_weights = [1] * m
        cuts_u, _ = check_interval_cuts(unit_weights, releases, deadlines, kappa)
        oracle_u = divisible_weight_unit_feasible(unit_weights, releases, deadlines, kappa)
        edf_u = bool(run_edf(unit_weights, releases, deadlines, kappa, desc=False)["complete"])
        if not (cuts_u == oracle_u == edf_u):
            unit_mismatches += 1
        if oracle_u:
            unit_feasible += 1

    assert weighted_mismatches == 0
    assert unit_mismatches == 0
    weighted_summary = {
        "seed": 191216,
        "instances": 500,
        "mismatches": weighted_mismatches,
        "feasible": weighted_feasible,
        "infeasible": 500 - weighted_feasible,
    }
    unit_summary = {
        "seed": 191216,
        "instances": 500,
        "three_way_mismatches": unit_mismatches,
        "feasible": unit_feasible,
        "infeasible": 500 - unit_feasible,
    }
    return weighted_summary, unit_summary


def check_weight_slack_sufficiency() -> dict[str, object]:
    """Check 4: 500 seeded candidates with Random(191217) for Theorem A.10 / Eq. A.29."""
    rng = random.Random(191217)
    premise_clipped_count = 0
    premise_unclipped_count = 0
    violations_asc = 0
    violations_desc = 0
    violations_unclipped = 0

    for _ in range(500):
        h = rng.randint(1, 6)
        m = rng.randint(1, 8)
        weights = [rng.randint(1, 5) for _ in range(m)]
        releases = [1] * m
        deadlines = [rng.randint(1, h) for _ in range(m)]
        kappa = [rng.randint(0, 12) for _ in range(h)]

        w_max = max(weights)
        clipped_ok = all(
            sum(w for w, d in zip(weights, deadlines) if d <= t)
            <= sum(max(0, kappa[s - 1] - (w_max - 1)) for s in range(1, t + 1))
            for t in range(1, h + 1)
        )
        unclipped_ok = all(
            sum(w for w, d in zip(weights, deadlines) if d <= t)
            <= sum(kappa[:t]) - t * (w_max - 1)
            for t in range(1, h + 1)
        )

        edf_asc = bool(run_edf(weights, releases, deadlines, kappa, desc=False)["complete"])
        edf_desc = bool(run_edf(weights, releases, deadlines, kappa, desc=True)["complete"])

        if clipped_ok:
            premise_clipped_count += 1
            if not edf_asc:
                violations_asc += 1
            if not edf_desc:
                violations_desc += 1
        if unclipped_ok:
            premise_unclipped_count += 1
            if not (edf_asc and edf_desc):
                violations_unclipped += 1

    assert violations_asc == 0
    assert violations_desc == 0
    assert violations_unclipped == 0
    return {
        "seed": 191217,
        "candidates": 500,
        "premise_satisfying_clipped": premise_clipped_count,
        "premise_satisfying_unclipped": premise_unclipped_count,
        "edf_asc_violations": violations_asc,
        "edf_desc_violations": violations_desc,
        "unclipped_violations": violations_unclipped,
        "completion_rate_on_premise": 1.0,
    }


def check_witnesses_ce1_ce2_empty_window() -> dict[str, object]:
    """Check 5: CE1 integrality gap, CE2 simultaneous EDF failure, empty effective window."""
    # CE1
    ce1_w = [2, 2, 2]
    ce1_r = [1, 1, 1]
    ce1_d = [2, 2, 2]
    ce1_k = [3, 3]
    ce1_cuts, _ = check_interval_cuts(ce1_w, ce1_r, ce1_d, ce1_k)
    ce1_div = divisible_weight_unit_feasible(ce1_w, ce1_r, ce1_d, ce1_k)
    ce1_indiv_max = max_indivisible_completed(ce1_w, ce1_r, ce1_d, ce1_k)
    ce1_indiv_scheds = enumerate_indivisible_schedules(ce1_w, ce1_r, ce1_d, ce1_k)
    assert ce1_cuts is True
    assert ce1_div is True
    assert ce1_indiv_max == 2
    assert len(ce1_indiv_scheds) == 0

    # CE2
    ce2_r = [2, 1, 2, 1, 1, 2]
    ce2_d = [3, 2, 2, 3, 2, 2]
    ce2_w = [4, 2, 2, 4, 2, 2]
    ce2_k = [7, 7, 7]
    ce2_asc = run_edf(ce2_w, ce2_r, ce2_d, ce2_k, desc=False)
    ce2_desc = run_edf(ce2_w, ce2_r, ce2_d, ce2_k, desc=True)
    ce2_feasible = [list(s) for s in enumerate_indivisible_schedules(ce2_w, ce2_r, ce2_d, ce2_k)]
    assert ce2_asc["completed_count"] == 5 and ce2_asc["complete"] is False
    assert ce2_desc["completed_count"] == 5 and ce2_desc["complete"] is False
    assert ce2_feasible == [[3, 1, 2, 1, 2, 2], [3, 2, 2, 1, 1, 2]]

    # Empty effective window
    ew_r = 2
    ew_delta = 2
    ew_c_fin = 1
    ew_d_mig = ew_delta - ew_c_fin
    ew_valid = ew_d_mig >= ew_r
    ew_cuts, _ = check_interval_cuts([1], [ew_r], [ew_d_mig], [5, 5])
    assert ew_d_mig == 1 and not ew_valid and not ew_cuts

    return {
        "CE1_integrality_gap": {
            "weights": ce1_w,
            "releases": ce1_r,
            "deadlines": ce1_d,
            "kappa": ce1_k,
            "interval_cuts_pass": ce1_cuts,
            "divisible_feasible": ce1_div,
            "divisible_weight_routed": "6/6",
            "indivisible_feasible": False,
            "indivisible_max_claims": ce1_indiv_max,
            "total_claims": 3,
        },
        "CE2_simultaneous_edf_failure": {
            "releases": ce2_r,
            "deadlines": ce2_d,
            "weights": ce2_w,
            "kappa": ce2_k,
            "edf_asc_completed": ce2_asc["completed_count"],
            "edf_desc_completed": ce2_desc["completed_count"],
            "total_claims": 6,
            "exhaustive_feasible_count": len(ce2_feasible),
            "exhaustive_feasible_schedules": ce2_feasible,
        },
        "empty_effective_window": {
            "r_i": ew_r,
            "Delta_i": ew_delta,
            "c_fin_i": ew_c_fin,
            "d_mig_i": ew_d_mig,
            "window_valid": ew_valid,
            "rejected_as_infeasible": True,
        },
    }


def check_exact_rational_witnesses() -> dict[str, object]:
    """Check 6: Exact rational ownership, joint-exposure, robustness & mixture witnesses."""
    # Theorem A.5 counterexample 1
    v1 = [Fraction(1, 2), Fraction(1, 2)]
    b1 = [(), (0,), (1,)]
    max_surv1 = max(sum(v1[i] for i in b) for b in b1)
    c_val_wc_1 = Fraction(1) - max_surv1
    assert c_val_wc_1 == Fraction(1, 2)

    # Theorem A.5 counterexample 2
    v2 = [Fraction(7, 10), Fraction(3, 10)]
    u_pers = (0,)
    p_val = sum(v2[i] for i in u_pers)
    c_val_wc_2 = Fraction(1) - p_val
    assert c_val_wc_2 == Fraction(3, 10)

    # Theorem A.7 triangle overlap
    domains = [{"a", "b"}, {"b", "c"}, {"a", "c"}]
    omega = ("a", "b", "c")
    y_transversal = {"a": Fraction(1, 2), "b": Fraction(1, 2), "c": Fraction(1, 2)}
    assert all(sum(y_transversal[w] for w in d) >= 1 for d in domains)
    tau_star = sum(y_transversal.values())
    p_packing = [Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)]
    assert all(
        sum(p_packing[i] for i, d in enumerate(domains) if w in d) <= 1 for w in omega
    )
    nu_star = sum(p_packing)
    assert tau_star == nu_star == Fraction(3, 2)

    r_samples = {}
    for r_val in (Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(1)):
        mu_o = {w: (Fraction(1) - r_val) / 3 for w in omega}
        recoveries = [sum(mu_o[w] for w in d) for d in domains]
        wrongful = [Fraction(1) - r_val - rec for rec in recoveries]
        v_star = min(recoveries)
        expected_v = Fraction(2, 3) * (Fraction(1) - r_val)
        assert v_star == expected_v
        assert all(w == Fraction(1, 3) * (Fraction(1) - r_val) for w in wrongful)
        r_samples[_frac_str(r_val)] = {
            "V_star": _frac_str(v_star),
            "wrongful_recovery_W": [_frac_str(w) for w in wrongful],
        }

    # Deterministic policy (must pick <=1 domain element in Omega when r=0, or 0 when r=1)
    det_values = []
    for det_r in (0, 1):
        if det_r == 1:
            det_values.append(Fraction(0))
        else:
            for choice in omega:
                det_mu = {w: Fraction(1) if w == choice else Fraction(0) for w in omega}
                det_values.append(min(sum(det_mu[w] for w in d) for d in domains))
    det_max = max(det_values)
    assert det_max == Fraction(0)

    # Prop. A.8 partial distinguishability
    p1 = [Fraction(4, 5), Fraction(1, 5)]
    p2 = [Fraction(2, 5), Fraction(3, 5)]
    tv = Fraction(1, 2) * sum(abs(a - b) for a, b in zip(p1, p2))
    tv_bound = (Fraction(1) + tv) / 2
    assert tv == Fraction(2, 5)
    assert tv_bound == Fraction(7, 10)

    z = [[Fraction(5, 6), Fraction(0)], [Fraction(1, 6), Fraction(1)]]
    assert all(z[0][j] + z[1][j] <= 1 for j in range(2))
    primal_1 = sum(p1[j] * z[0][j] for j in range(2))
    primal_2 = sum(p2[j] * z[1][j] for j in range(2))
    minimax_val = min(primal_1, primal_2)
    dual_prior = [Fraction(1, 3), Fraction(2, 3)]
    dual_val = sum(
        max(dual_prior[0] * p1[j], dual_prior[1] * p2[j]) for j in range(2)
    )
    assert minimax_val == dual_val == Fraction(2, 3)

    # Prop. A.11 static vs scenario-wise separation
    scen_1 = [1, 0]
    scen_2 = [0, 1]
    coord_min = [min(a, b) for a, b in zip(scen_1, scen_2)]
    scen_1_ok, _ = check_interval_cuts([1], [1], [2], scen_1)
    scen_2_ok, _ = check_interval_cuts([1], [1], [2], scen_2)
    coord_min_ok, _ = check_interval_cuts([1], [1], [2], coord_min)
    assert scen_1_ok and scen_2_ok and not coord_min_ok

    # Section A.10 exact rational formulas
    p_cvar = Fraction(3, 100)
    s_cvar = Fraction(1, 2)
    beta_cvar = Fraction(19, 20)
    cvar_val = s_cvar * min(Fraction(1), p_cvar / (Fraction(1) - beta_cvar))
    assert cvar_val == Fraction(3, 10)

    tri_mix = Fraction(4, 5) * Fraction(25, 720) + Fraction(1, 5) * Fraction(9, 20)
    assert tri_mix == Fraction(53, 450)

    return {
        "theorem_a5_counterexamples": {
            "case1_uniform_pair": {
                "v_bar": [_frac_str(x) for x in v1],
                "C_val_wc": _frac_str(c_val_wc_1),
                "positive": c_val_wc_1 > 0,
            },
            "case2_gateway_flaw": {
                "v_bar": [_frac_str(x) for x in v2],
                "U_pers": list(u_pers),
                "p_val": _frac_str(p_val),
                "C_val_wc": _frac_str(c_val_wc_2),
                "equals_one_minus_p_val": c_val_wc_2 == Fraction(1) - p_val,
            },
        },
        "theorem_a7_triangle_overlap": {
            "tau_star": _frac_str(tau_star),
            "nu_star": _frac_str(nu_star),
            "V_star_formula": "2/3*(1-r)",
            "deterministic_max": _frac_str(det_max),
            "r_samples": r_samples,
        },
        "prop_a8_partial_distinguishability": {
            "P1": [_frac_str(x) for x in p1],
            "P2": [_frac_str(x) for x in p2],
            "r": "0",
            "TV": _frac_str(tv),
            "TV_bound": _frac_str(tv_bound),
            "exact_minimax": _frac_str(minimax_val),
            "primal_z": [[_frac_str(x) for x in row] for row in z],
            "dual_prior": [_frac_str(x) for x in dual_prior],
            "dual_value": _frac_str(dual_val),
        },
        "prop_a11_static_vs_scenario_wise": {
            "window": [1, 2],
            "scenarios": [scen_1, scen_2],
            "scenario_feasible": [scen_1_ok, scen_2_ok],
            "coordinatewise_min": coord_min,
            "coordinatewise_min_feasible": coord_min_ok,
        },
        "section_a10_exact_rationals": {
            "shared_root_cvar": {
                "p": _frac_str(p_cvar),
                "s": _frac_str(s_cvar),
                "beta": _frac_str(beta_cvar),
                "value": _frac_str(cvar_val),
            },
            "triangular_jitter_mixture": {
                "formula": "0.8*(25/720) + 0.2*(0.45)",
                "value": _frac_str(tri_mix),
            },
        },
    }


def build_evidence() -> dict[str, object]:
    """Run all Track A bounded checks and assemble canonical evidence payload."""
    weighted_cuts, unit_windows = check_weighted_and_unit_interval_cuts()
    payload: dict[str, object] = {
        "schema_version": "1.0.0",
        "phase": "19",
        "track": "Track A — Zero-Dependency Appendix A Bounded Checks (V4.2 Table 19)",
        "classification": "Proposed / Modeled",
        "scope": "Zero-dependency Python stdlib checks for Two-Strand Ledger-Wallet Pairing V4.2 Appendix A Table 19; does not establish Tier E7 Bitcoin Core correspondence or production assurance.",
        "checks": {
            "1_unit_deadline_profiles_exhaustive": check_unit_deadline_profiles_exhaustive(),
            "2_weighted_interval_cuts_theorem_a9": weighted_cuts,
            "3_unit_release_windows": unit_windows,
            "4_weight_slack_sufficiency_theorem_a10": check_weight_slack_sufficiency(),
            "5_indivisibility_edf_and_empty_window": check_witnesses_ce1_ce2_empty_window(),
            "6_exact_rational_witnesses": check_exact_rational_witnesses(),
        },
    }
    digest = hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest()
    payload["canonical_sha256"] = digest
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--verify", action="store_true", help="Verify existing evidence file byte-for-byte.")
    args = parser.parse_args(argv)

    payload = build_evidence()
    rendered = _canonical_json(payload)
    if args.verify:
        existing = args.out.read_text(encoding="utf-8")
        if existing != rendered:
            raise RuntimeError(f"Track A evidence mismatch against {args.out}")
        print(f"Track A verified byte-exact ({payload['canonical_sha256']})")
        return 0

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(rendered, encoding="utf-8")
    print(f"Wrote {args.out} ({payload['canonical_sha256']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
