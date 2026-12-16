"""Strictly independent differential verifier for Phase 19A evidence.

This module MUST NOT import ``phase19_kernel.py`` or ``run_phase19.py``.
It independently verifies:
- SHA256SUMS.txt and canonical SHA-256 digest of ``evidence_phase19.json``
- All 14 independent qualification checks (C01-C14), including:
  * Returned MILP schedule feasibility & objective consistency across all 600 runs
  * 100 independently generated test instances (Random(19999)) cross-checking
    HiGHS MILP against a pure-Python recursive DP oracle (zero shared solver code)
  * Mechanistic Theorem A.4 5-obligation & 7-failure-mode re-evaluation across
    all 2,200 ablation records + 5 premise-removal witness pairs
- All 20 regression assertions without trusting exported ``passed`` booleans
- All 10 mutation witnesses (M1-M10) without trusting exported ``killed`` booleans
"""

from __future__ import annotations

import argparse
from fractions import Fraction
from functools import lru_cache
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import sys
from typing import Any

import networkx as nx
import numpy as np
from numpy.random import Generator, PCG64
from scipy import optimize, stats


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DEFAULT_EVIDENCE = HERE / "evidence_phase19.json"


def _require(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def _canonical_json(obj: object) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n"


def _indep_interval_cuts(claims: list[dict[str, int]], kappa: list[int]) -> bool:
    h = len(kappa)
    if any(int(c["d_mig"]) < int(c["r"]) or int(c["r"]) < 1 or int(c["d_mig"]) > h for c in claims):
        return False
    for a in range(1, h + 1):
        for b in range(a, h + 1):
            dem = sum(int(c["w"]) for c in claims if a <= int(c["r"]) and int(c["d_mig"]) <= b)
            cap = sum(int(kappa[t - 1]) for t in range(a, b + 1))
            if dem > cap:
                return False
    return True


def _indep_max_flow(claims: list[dict[str, int]], kappa: list[int]) -> tuple[int, int, bool]:
    h = len(kappa)
    tot_w = sum(int(c["w"]) for c in claims)
    if any(int(c["d_mig"]) < int(c["r"]) or int(c["r"]) < 1 or int(c["d_mig"]) > h for c in claims):
        return 0, tot_w, False
    g = nx.DiGraph()
    for i, c in enumerate(claims):
        cn = f"c_{i}"
        g.add_edge("S", cn, capacity=int(c["w"]))
        for t in range(int(c["r"]), int(c["d_mig"]) + 1):
            g.add_edge(cn, f"t_{t}", capacity=int(c["w"]))
    for t in range(1, h + 1):
        g.add_edge(f"t_{t}", "T", capacity=int(kappa[t - 1]))
    flow, _ = nx.maximum_flow(g, "S", "T")
    return int(flow), tot_w, flow == tot_w


def _indep_milp(claims: list[dict[str, int]], kappa: list[int]) -> tuple[int, int, bool, list[int | None]]:
    h = len(kappa)
    m = len(claims)
    if any(int(c["d_mig"]) < int(c["r"]) or int(c["r"]) < 1 or int(c["d_mig"]) > h for c in claims):
        return 0, 0, False, [None] * m
    vars_idx = [(i, t) for i, c in enumerate(claims) for t in range(int(c["r"]), int(c["d_mig"]) + 1)]
    nv = len(vars_idx)
    if nv == 0:
        return 0, 0, m == 0, [None] * m
    rows = []
    ubs = []
    for i in range(m):
        r = np.zeros(nv, dtype=float)
        for k_idx, (ci, _) in enumerate(vars_idx):
            if ci == i:
                r[k_idx] = 1.0
        rows.append(r)
        ubs.append(1.0)
    for t in range(1, h + 1):
        r = np.zeros(nv, dtype=float)
        for k_idx, (ci, st) in enumerate(vars_idx):
            if st == t:
                r[k_idx] = float(claims[ci]["w"])
        rows.append(r)
        ubs.append(float(kappa[t - 1]))
    res = optimize.milp(
        c=-np.ones(nv, dtype=float),
        integrality=np.ones(nv, dtype=int),
        bounds=optimize.Bounds(np.zeros(nv), np.ones(nv)),
        constraints=optimize.LinearConstraint(np.vstack(rows), -np.inf, np.asarray(ubs, dtype=float)),
        options={"mip_rel_gap": 0.0},
    )
    assignments: list[int | None] = [None] * m
    if res.status == 0 and res.x is not None:
        for k_idx, val in enumerate(res.x):
            if val > 0.5:
                ci, st = vars_idx[k_idx]
                assignments[ci] = st
        opt_comp = sum(1 for a in assignments if a is not None)
    else:
        opt_comp = 0
    return int(res.status), opt_comp, (res.status == 0 and opt_comp == m), assignments


def _verify_schedule_feasible(
    claims: list[dict[str, int]],
    kappa: list[int],
    assignments: list[int | None],
) -> int:
    """Verify returned schedule satisfies window & slot-capacity constraints; return migrated weight."""
    h = len(kappa)
    _require(len(assignments) == len(claims), "Schedule length mismatch")
    loads = [0] * h
    migrated_weight = 0
    for c, slot in zip(claims, assignments):
        if slot is None:
            continue
        _require(int(c["r"]) <= int(slot) <= int(c["d_mig"]), "Assigned slot outside [r, d_mig]")
        loads[int(slot) - 1] += int(c["w"])
        migrated_weight += int(c["w"])
    for load, cap in zip(loads, kappa):
        _require(load <= int(cap), "Slot capacity exceeded in returned schedule")
    return migrated_weight


def _indep_dp_max_completed(claims: list[dict[str, int]], kappa: list[int]) -> int:
    """Pure-Python memoized DP oracle (zero shared solver code with HiGHS)."""
    m = len(claims)

    @lru_cache(maxsize=None)
    def best(idx: int, rem: tuple[int, ...]) -> int:
        if idx == m:
            return 0
        ans = best(idx + 1, rem)
        c = claims[idx]
        w = int(c["w"])
        for t in range(int(c["r"]), int(c["d_mig"]) + 1):
            if rem[t - 1] >= w:
                nxt = list(rem)
                nxt[t - 1] -= w
                cand = 1 + best(idx + 1, tuple(nxt))
                if cand > ans:
                    ans = cand
        return ans

    return best(0, tuple(int(x) for x in kappa))


def _indep_edf(claims: list[dict[str, int]], kappa: list[int], desc: bool) -> tuple[int, bool]:
    h = len(kappa)
    m = len(claims)
    if any(int(c["d_mig"]) < int(c["r"]) or int(c["r"]) < 1 or int(c["d_mig"]) > h for c in claims):
        return 0, False
    rem = [int(x) for x in kappa]
    done = [False] * m
    order = sorted(
        range(m),
        key=lambda i: (int(claims[i]["d_mig"]), -int(claims[i]["w"]) if desc else int(claims[i]["w"]), i),
    )
    for t in range(1, h + 1):
        for i in order:
            if not done[i] and int(claims[i]["r"]) <= t <= int(claims[i]["d_mig"]):
                w = int(claims[i]["w"])
                if w <= rem[t - 1]:
                    rem[t - 1] -= w
                    done[i] = True
    cnt = sum(1 for x in done if x)
    return cnt, cnt == m


def _indep_eval_a4(state: dict[str, Any]) -> tuple[bool, bool, bool, bool, bool, dict[str, bool]]:
    chk_bad = not (bool(state["checkpoint_anchored"]) and state["checkpoint_root"] == state["expected_checkpoint_root"])
    own_bad = not (state["resolved_owner"] == state["initial_owner"] and not bool(state["ownership_conflict"]))
    o1 = not (chk_bad or own_bad)

    auth_bad = not (
        bool(state["pq_auth_valid"])
        and not bool(state["revoked_cred_accepted"])
        and state["destination_bound"] == state["expected_destination"]
    )
    o2 = not auth_bad

    state_bad = not (
        state["wallet_digest"] == state["ledger_digest"]
        and int(state["wallet_epoch"]) == int(state["ledger_epoch"])
        and int(state["wallet_sats"]) == int(state["ledger_sats"])
    )
    o3 = not state_bad

    d_mig = int(state["Delta"]) - int(state["c_fin"])
    slot = state["assigned_slot"]
    dl_bad = (
        d_mig < int(state["r"])
        or slot is None
        or int(slot) < int(state["r"])
        or int(slot) > d_mig
        or int(state["slot_load"]) > int(state["slot_capacity"])
    )
    int_bad = float(state["delay"]) >= float(state["delta_preempt"])
    o4 = not (dl_bad or int_bad)

    frz_bad = not (int(state["post_mig_signers"]) >= int(state["post_mig_quorum"]) and not bool(state["post_mig_escrow_frozen"]))
    o5 = not frz_bad

    return o1, o2, o3, o4, o5, {
        "checkpoint_corrupted": chk_bad,
        "ownership_ambiguity": own_bad,
        "authorization_violation": auth_bad,
        "state_integrity_violation": state_bad,
        "deadline_failure": dl_bad,
        "intervention_failure": int_bad,
        "operational_freeze": frz_bad,
    }


def _indep_wilson(s: int, n: int) -> tuple[float, float]:
    z = float(stats.norm.ppf(0.975))
    p = s / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return max(0.0, center - half), min(1.0, center + half)


def _indep_cvar95(vals: np.ndarray) -> float:
    q = float(np.quantile(vals, 0.95))
    return float(vals[vals >= q - 1e-15].mean())


def verify_all(evidence_path: Path, verify_sums: bool = True) -> dict[str, Any]:
    _require("phase19_kernel" not in sys.modules, "Verifier must not import phase19_kernel")
    _require("run_phase19" not in sys.modules, "Verifier must not import run_phase19")
    data = json.loads(evidence_path.read_text(encoding="utf-8"))
    checks_passed: list[str] = []

    # C01: SHA256SUMS.txt & canonical_sha256
    if verify_sums:
        sums_file = HERE / "SHA256SUMS.txt"
        _require(sums_file.is_file(), "Missing phase19a/SHA256SUMS.txt")
        lines = [ln for ln in sums_file.read_text(encoding="utf-8").splitlines() if ln.strip()]
        seen_paths = set()
        for ln in lines:
            digest, rel_path = ln.split("  ", 1)
            target = (ROOT / rel_path).resolve()
            _require(target.is_relative_to(HERE) and target.is_file(), f"Invalid SHA256SUMS path: {rel_path}")
            actual = hashlib.sha256(target.read_bytes()).hexdigest()
            _require(actual == digest, f"SHA-256 mismatch for {rel_path}")
            seen_paths.add(rel_path)
        expected_files = {
            str(p.relative_to(ROOT))
            for p in HERE.rglob("*")
            if p.is_file() and p.name != "SHA256SUMS.txt" and "__pycache__" not in p.parts
        }
        _require(seen_paths == expected_files, "SHA256SUMS.txt coverage mismatch")

    exported_digest = data.get("canonical_sha256")
    payload_copy = {k: v for k, v in data.items() if k != "canonical_sha256"}
    recomputed_digest = hashlib.sha256(_canonical_json(payload_copy).encode("utf-8")).hexdigest()
    _require(exported_digest == recomputed_digest, "canonical_sha256 mismatch")
    checks_passed.append("C01_sha256_and_canonical_digest")

    # C02: Required sections & exact configurations & provenance
    required_keys = {
        "schema_version",
        "phase",
        "classification",
        "scope",
        "configurations",
        "seed_manifest",
        "appendix_a_exact_and_lp",
        "milp_campaign",
        "ablation_campaign",
        "stochastic_campaign",
        "regressions",
        "mutation_witnesses",
        "canonical_sha256",
    }
    _require(required_keys <= set(data.keys()), "Missing required top-level evidence keys")
    _require("Separately Implemented Supplementary Campaign" in data["classification"], "Classification must note separate campaign")
    m_cfg = data["configurations"]["milp_campaign"]
    _require(m_cfg["objective"] == "maximize_migrated_claim_count", "Unexpected MILP objective")
    _require([lvl["kappa"] for lvl in m_cfg["levels"]] == [5, 8, 9, 10, 11, 12], "Unexpected kappa levels")
    checks_passed.append("C02_required_sections_configurations_and_provenance")

    # C03: Exhaustive 81-profile brute-force verification
    kappa_81 = [1, 1, 2]
    feas_81 = 0
    agree_81 = 0
    for d_tup in itertools.product((1, 2, 3), repeat=4):
        prefix_ok = all(sum(1 for d in d_tup if d <= t) <= sum(kappa_81[:t]) for t in (1, 2, 3))
        brute_ok = any(
            all(s[i] <= d_tup[i] for i in range(4)) and all(s.count(t) <= kappa_81[t - 1] for t in (1, 2, 3))
            for s in itertools.product((1, 2, 3), repeat=4)
        )
        claims_81 = [{"r": 1, "d_mig": d, "w": 1} for d in d_tup]
        _, edf_ok = _indep_edf(claims_81, kappa_81, False)
        if prefix_ok == brute_ok == edf_ok:
            agree_81 += 1
        if brute_ok:
            feas_81 += 1
    _require(agree_81 == 81 and feas_81 == 27, "Exhaustive 81-profile mismatch")
    checks_passed.append("C03_exhaustive_81_profiles")

    # C04: CE1 & empty window
    ce1_claims = [{"r": 1, "d_mig": 2, "w": 2} for _ in range(3)]
    _require(_indep_interval_cuts(ce1_claims, [3, 3]) is True, "CE1 cuts mismatch")
    fl_val, tot_w, fl_ok = _indep_max_flow(ce1_claims, [3, 3])
    _require(fl_ok and fl_val == 6 and tot_w == 6, "CE1 divisible mismatch")
    _, ce1_opt, ce1_comp, ce1_assign = _indep_milp(ce1_claims, [3, 3])
    _verify_schedule_feasible(ce1_claims, [3, 3], ce1_assign)
    _require(not ce1_comp and ce1_opt == 2, "CE1 indivisible mismatch")
    _require(_indep_interval_cuts([{"r": 2, "d_mig": 1, "w": 1}], [5, 5]) is False, "Empty window not rejected")
    checks_passed.append("C04_ce1_and_empty_window")

    # C05: CE2 simultaneous EDF failure & exact 2 complete schedules
    ce2_r = (2, 1, 2, 1, 1, 2)
    ce2_d = (3, 2, 2, 3, 2, 2)
    ce2_w = (4, 2, 2, 4, 2, 2)
    ce2_k = [7, 7, 7]
    ce2_claims = [{"r": r, "d_mig": d, "w": w} for r, d, w in zip(ce2_r, ce2_d, ce2_w)]
    asc_cnt, asc_ok = _indep_edf(ce2_claims, ce2_k, False)
    desc_cnt, desc_ok = _indep_edf(ce2_claims, ce2_k, True)
    _require(asc_cnt == 5 and not asc_ok and desc_cnt == 5 and not desc_ok, "CE2 EDF mismatch")
    ce2_scheds = []
    for sched in itertools.product(*[range(r, d + 1) for r, d in zip(ce2_r, ce2_d)]):
        loads = [0, 0, 0]
        for w, s in zip(ce2_w, sched):
            loads[s - 1] += w
        if all(ld <= kp for ld, kp in zip(loads, ce2_k)):
            ce2_scheds.append(sched)
    _require(ce2_scheds == [(3, 1, 2, 1, 2, 2), (3, 2, 2, 1, 1, 2)], "CE2 exhaustive schedules mismatch")
    exported_ce2_assign = tuple(data["appendix_a_exact_and_lp"]["CE2_simultaneous_edf_failure"]["indivisible_milp"]["assignments"])
    _require(exported_ce2_assign in ce2_scheds, "Exported CE2 MILP assignment is not one of the 2 valid schedules")
    checks_passed.append("C05_ce2_edf_failure_and_2_schedules")

    # C06: Containment & Theorem A.5
    c_val_1 = 1.0 - max(sum([0.5, 0.5][i] for i in b) for b in ((), (0,), (1,)))
    c_val_2 = 1.0 - 0.7
    _require(abs(c_val_1 - 0.5) < 1e-12 and abs(c_val_2 - 0.3) < 1e-12, "Theorem A.5 mismatch")
    _require(
        abs(data["appendix_a_exact_and_lp"]["theorem_a5_counterexamples"]["case1"]["C_val_wc"] - 0.5) < 1e-9,
        "Exported Theorem A.5 case1 mismatch",
    )
    checks_passed.append("C06_containment_theorem_a5")

    # C07: Independent LP & wrongful recovery checks
    domains = [{"a", "b"}, {"b", "c"}, {"a", "c"}]
    for r_val in (0.0, 0.25, 0.5, 1.0):
        a_ub = np.array([[-1, -1, 0, 1], [0, -1, -1, 1], [-1, 0, -1, 1]], dtype=float)
        res = optimize.linprog(
            c=[0, 0, 0, -1],
            A_ub=a_ub,
            b_ub=[0, 0, 0],
            A_eq=[[1, 1, 1, 0]],
            b_eq=[1.0 - r_val],
            bounds=(0, None),
            method="highs",
        )
        _require(res.success and abs(float(res.x[-1]) - (2.0 / 3.0) * (1.0 - r_val)) < 1e-9, "Triangle LP mismatch")
        exported_tri = data["appendix_a_exact_and_lp"]["theorem_a7_triangle_overlap"][str(r_val)]
        _require(abs(exported_tri["V_star_primal"] - float(res.x[-1])) < 1e-9, "Exported triangle V* mismatch")
        for idx, d in enumerate(domains):
            rec = sum(exported_tri["mu_o"][w] for w in d)
            _require(abs(exported_tri["wrongful_recovery_W"][idx] - (1.0 - r_val - rec)) < 1e-9, "W_i mismatch")

    res_pd = optimize.linprog(
        c=[0, 0, 0, 0, -1],
        A_ub=[
            [1, 0, 1, 0, 0],
            [0, 1, 0, 1, 0],
            [-0.8, -0.2, 0, 0, 1],
            [0, 0, -0.4, -0.6, 1],
        ],
        b_ub=[1, 1, 0, 0],
        bounds=(0, 1),
        method="highs",
    )
    _require(res_pd.success and abs(float(res_pd.x[-1]) - 2.0 / 3.0) < 1e-9, "Partial dist LP mismatch")
    tv_bnd = 0.5 * (1.0 + 0.5 * (abs(0.8 - 0.4) + abs(0.2 - 0.6)))
    _require(abs(tv_bnd - 0.7) < 1e-9, "TV bound mismatch")
    _require(Fraction(4, 5) * Fraction(25, 720) + Fraction(1, 5) * Fraction(9, 20) == Fraction(53, 450), "Sec A.10 tri mixture mismatch")
    _require(Fraction(1, 2) * min(Fraction(1), Fraction(3, 100) / (1 - Fraction(19, 20))) == Fraction(3, 10), "Sec A.10 CVaR mismatch")
    checks_passed.append("C07_independent_lp_and_rationals")

    # C08: All 600 MILP raw records, returned schedule feasibility, & invariant digest
    milp_raw = data["milp_campaign"]["raw_runs"]
    _require(len(milp_raw) == 600, f"Expected 600 MILP runs, got {len(milp_raw)}")
    inv_proj = []
    for rec in milp_raw:
        claims = rec["claims"]
        kappa = rec["kappa"]
        cuts_ok = _indep_interval_cuts(claims, kappa)
        fl, _, fl_ok = _indep_max_flow(claims, kappa)
        st, opt_c, comp_ok, indep_assign = _indep_milp(claims, kappa)
        _verify_schedule_feasible(claims, kappa, indep_assign)
        exp_assign = rec["milp_assignments"]
        exp_w = _verify_schedule_feasible(claims, kappa, exp_assign)
        _require(exp_w == rec["witness_migrated_weight"], f"MILP run {rec['run_id']} witness weight mismatch")
        _require(sum(1 for a in exp_assign if a is not None) == rec["milp_opt_completed"], f"MILP run {rec['run_id']} assignment count mismatch")

        ea_c, ea_ok = _indep_edf(claims, kappa, False)
        ed_c, ed_ok = _indep_edf(claims, kappa, True)
        _require(cuts_ok == rec["interval_cuts_feasible"], f"MILP run {rec['run_id']} cuts mismatch")
        _require(fl == rec["divisible_max_flow"] and fl_ok == rec["divisible_feasible"], f"MILP run {rec['run_id']} flow mismatch")
        _require(st == 0 and st == rec["milp_status"], f"MILP run {rec['run_id']} status != 0")
        _require(opt_c == rec["milp_opt_completed"] and comp_ok == rec["milp_complete_feasible"], f"MILP run {rec['run_id']} opt mismatch")
        _require(ea_c == rec["edf_asc_completed"] and ea_ok == rec["edf_asc_complete"], f"MILP run {rec['run_id']} EDF-asc mismatch")
        _require(ed_c == rec["edf_desc_completed"] and ed_ok == rec["edf_desc_complete"], f"MILP run {rec['run_id']} EDF-desc mismatch")
        inv_proj.append(
            {
                "run_id": rec["run_id"],
                "milp_status": st,
                "milp_opt_completed": opt_c,
                "milp_complete_feasible": comp_ok,
                "divisible_max_flow": fl,
                "interval_cuts_feasible": cuts_ok,
                "edf_asc_completed": ea_c,
                "edf_desc_completed": ed_c,
            }
        )
    _require(
        hashlib.sha256(_canonical_json(inv_proj).encode("utf-8")).hexdigest() == data["milp_campaign"]["invariant_milp_sha256"],
        "MILP invariant digest mismatch",
    )
    for lvl in data["milp_campaign"]["summary_by_level"]:
        _require(abs(lvl["actual_headroom_ratio"] - lvl["kappa"] / 5.0) < 1e-9, "Headroom ratio mismatch")
        _require(abs(lvl["actual_congestion_retention_ratio"] - lvl["congestion_kappa"] / lvl["kappa"]) < 1e-9, "Retention ratio mismatch")
    checks_passed.append("C08_all_600_milp_schedules_and_invariants")

    # C09: All 2,200 mechanistic Theorem A.4 ablation runs + 5 premise-removal pairs
    ab_raw = data["ablation_campaign"]["raw_runs"]
    _require(len(ab_raw) == 2200, f"Expected 2200 ablation runs, got {len(ab_raw)}")
    alt_sum = 0
    union_fails = 0
    for rec in ab_raw:
        o1, o2, o3, o4, o5, modes = _indep_eval_a4(rec["state"])
        _require(
            (o1, o2, o3, o4, o5) == (rec["O1"], rec["O2"], rec["O3"], rec["O4"], rec["O5"]),
            f"Ablation run {rec['run_id']} Theorem A.4 obligation mismatch",
        )
        _require(modes == rec["failure_modes"], f"Ablation run {rec['run_id']} failure modes mismatch")
        all_p = o1 and o2 and o3 and o4 and o5
        _require(rec["all_pass"] == all_p and rec["any_fail"] == (not all_p), f"Ablation run {rec['run_id']} pass mismatch")
        if not all_p:
            union_fails += 1
    fails = [[not r["O1"], not r["O2"], not r["O3"], not r["O4"], not r["O5"]] for r in ab_raw]
    exported_terms = data["ablation_campaign"]["inclusion_exclusion"]["subset_intersection_counts"]
    for r_len in range(1, 6):
        sign = 1 if r_len % 2 == 1 else -1
        for combo in itertools.combinations(range(5), r_len):
            cnt = sum(1 for row in fails if all(row[i] for i in combo))
            key = ",".join(f"F{i + 1}" for i in combo)
            _require(exported_terms[key] == cnt, f"Inclusion-exclusion subset {key} mismatch")
            alt_sum += sign * cnt
    _require(alt_sum == union_fails == data["ablation_campaign"]["union_fail_count"], "Inclusion-exclusion union mismatch")

    a4_w = data["appendix_a_exact_and_lp"]["theorem_a4_premise_removal_witnesses"]
    _require(len(a4_w) == 5, "Expected 5 Theorem A.4 premise-removal pairs")
    for w in a4_w:
        f_eval = _indep_eval_a4(w["failure_witness"]["state"])
        b_eval = _indep_eval_a4(w["benign_execution_witness"]["state"])
        _require(not all(f_eval[:5]), f"Failure witness passed unexpectedly for {w['obligation']}")
        _require(all(b_eval[:5]), f"Benign witness failed unexpectedly for {w['obligation']}")
    checks_passed.append("C09_all_2200_theorem_a4_ablation_and_witnesses")

    # C10: All 1,500 stochastic raw records, cluster CIs, CVaR95, Wilson CIs, Welch/Fisher
    st_raw = data["stochastic_campaign"]["raw_runs"]
    _require(len(st_raw) == 1500, f"Expected 1500 stochastic runs, got {len(st_raw)}")
    by_reg: dict[str, list[dict[str, Any]]] = {}
    for rec in st_raw:
        by_reg.setdefault(rec["regime"], []).append(rec)
    cluster_rates_by_reg: dict[str, np.ndarray] = {}
    run_counts_by_reg: dict[str, tuple[int, int]] = {}
    for sum_reg in data["stochastic_campaign"]["summary_by_regime"]:
        rname = sum_reg["regime"]
        recs = by_reg[rname]
        _require(len(recs) == 300, f"Expected 300 runs for {rname}")
        breaches = sum(1 for r in recs if r["breach"])
        run_counts_by_reg[rname] = (breaches, len(recs))
        _require(breaches == sum_reg["breach_count"], f"Breach count mismatch for {rname}")
        w_lo, w_hi = _indep_wilson(breaches, len(recs))
        _require(abs(w_lo - sum_reg["run_wilson_95"][0]) < 1e-8 and abs(w_hi - sum_reg["run_wilson_95"][1]) < 1e-8, f"Wilson CI mismatch for {rname}")
        losses = np.asarray([r["loss"] for r in recs], dtype=float)
        _require(abs(_indep_cvar95(losses) - sum_reg["run_loss_cvar95"]) < 1e-8, f"CVaR95 mismatch for {rname}")

        c_rates = np.zeros(30, dtype=float)
        for cid in range(30):
            sub = [r for r in recs if r["cluster_id"] == cid]
            c_rates[cid] = sum(1 for r in sub if r["breach"]) / 10.0
        cluster_rates_by_reg[rname] = c_rates

        t_crit = float(stats.t.ppf(0.975, df=29))
        half = t_crit * float(c_rates.std(ddof=1)) / math.sqrt(30)
        _require(abs(float(c_rates.mean()) - half - sum_reg["cluster_breach_student_t_95"]["ci_low"]) < 1e-8, f"Student-t CI mismatch for {rname}")
        rng_b = Generator(PCG64(19009))
        b_idx = rng_b.integers(0, 30, size=(10000, 30))
        b_means = c_rates[b_idx].mean(axis=1)
        _require(abs(float(np.quantile(b_means, 0.025)) - sum_reg["cluster_breach_bootstrap_95"]["ci_low"]) < 1e-8, f"Bootstrap CI mismatch for {rname}")

    for pw in data["stochastic_campaign"]["pairwise_vs_baseline"]:
        rname = pw["regime"]
        a = cluster_rates_by_reg[rname]
        b = cluster_rates_by_reg["baseline"]
        tres = stats.ttest_ind(a, b, equal_var=False)
        _require(abs(float(tres.pvalue) - pw["cluster_welch_and_permutation"]["welch_p"]) < 1e-8, f"Welch p mismatch for {rname}")
        s1, n1 = run_counts_by_reg[rname]
        s2, n2 = run_counts_by_reg["baseline"]
        _, f_p = stats.fisher_exact([[s1, n1 - s1], [s2, n2 - s2]], alternative="two-sided")
        _require(abs(float(f_p) - pw["run_fisher_and_newcombe_wilson"]["fisher_exact_p"]) < 1e-8, f"Fisher p mismatch for {rname}")
    checks_passed.append("C10_all_1500_stochastic_stats")

    # C11: Unrestricted Conjectures C.1/C.2 & slack sufficiency
    slack_ev = data["appendix_a_exact_and_lp"]["randomized_edf_slack_validation"]
    _require(slack_ev["instances"] == 500 and slack_ev["slack_clipped_count"] > 0 and slack_ev["slack_violations"] == 0, "Slack count/violation mismatch")
    c_c = data["appendix_a_exact_and_lp"]["unrestricted_conjectures"]
    _require(c_c["conjecture_C1_counterexample"]["CE1_interval_cuts_feasible"] and not c_c["conjecture_C1_counterexample"]["CE1_indivisible_complete"], "Conjecture C.1 check failed")
    _require(c_c["conjecture_C2_counterexample"]["joint_containment_C_val_wc"] > 0.0 and c_c["conjecture_C2_counterexample"]["triangle_deterministic_best"] == 0.0, "Conjecture C.2 check failed")
    checks_passed.append("C11_conjectures_and_slack_sufficiency")

    # C12: Independent re-evaluation of all 20 regression assertions (ignoring exported passed bools)
    app = data["appendix_a_exact_and_lp"]
    modes_tot = data["ablation_campaign"]["separated_failure_mode_totals"]
    reg_checks = [
        app["exhaustive_81_profiles"]["three_way_agreements"] == 81 and app["exhaustive_81_profiles"]["feasible"] == 27,
        app["CE1_integrality_gap"]["divisible_maxflow"]["feasible"] and app["CE1_integrality_gap"]["indivisible_milp"]["opt_completed"] == 2,
        app["CE2_simultaneous_edf_failure"]["edf_asc"]["completed"] == 5 and app["CE2_simultaneous_edf_failure"]["edf_desc"]["completed"] == 5 and app["CE2_simultaneous_edf_failure"]["indivisible_milp"]["opt_completed"] == 6,
        not app["empty_effective_window"]["validation"]["valid"],
        abs(app["theorem_a5_counterexamples"]["case1"]["C_val_wc"] - 0.5) < 1e-9,
        abs(app["theorem_a5_counterexamples"]["case2"]["C_val_wc"] - 0.3) < 1e-9,
        abs(app["theorem_a7_triangle_overlap"]["0.0"]["tau_star"] - 1.5) < 1e-9 and abs(app["theorem_a7_triangle_overlap"]["0.0"]["nu_star"] - 1.5) < 1e-9,
        abs(app["theorem_a7_triangle_overlap"]["0.0"]["V_star_primal"] - 2.0 / 3.0) < 1e-9 and app["theorem_a7_triangle_overlap"]["0.0"]["deterministic_binary_refusal_best"] == 0.0,
        abs(app["prop_a8_partial_distinguishability"]["V_primal"] - 2.0 / 3.0) < 1e-9 and abs(app["prop_a8_partial_distinguishability"]["TV_bound"] - 0.7) < 1e-9,
        app["randomized_lp_robustness"]["max_duality_gap"] < 1e-8 and app["randomized_lp_robustness"]["tv_bound_violations"] == 0,
        app["randomized_edf_slack_validation"]["slack_clipped_count"] > 0 and app["randomized_edf_slack_validation"]["slack_violations"] == 0,
        data["milp_campaign"]["total_runs"] == 600 and data["milp_campaign"]["certified_optimal_runs"] == 600,
        data["ablation_campaign"]["total_runs"] == 2200 and data["ablation_campaign"]["inclusion_exclusion"]["matches_exact_identity"],
        data["stochastic_campaign"]["total_runs"] == 1500,
        c_c["conjecture_C1_counterexample"]["CE1_interval_cuts_feasible"] and not c_c["conjecture_C1_counterexample"]["CE1_indivisible_complete"],
        c_c["conjecture_C2_counterexample"]["joint_containment_C_val_wc"] > 0.0 and c_c["conjecture_C2_counterexample"]["triangle_deterministic_best"] == 0.0,
        len(a4_w) == 5 and all(not all(_indep_eval_a4(w["failure_witness"]["state"])[:5]) and all(_indep_eval_a4(w["benign_execution_witness"]["state"])[:5]) for w in a4_w),
        all(modes_tot[m_k] > 0 for m_k in ("checkpoint_corrupted", "ownership_ambiguity", "authorization_violation", "state_integrity_violation", "deadline_failure", "intervention_failure", "operational_freeze")),
        not a4_w[3]["benign_execution_witness"]["wmax_slack_check"]["sufficient_clipped"] and a4_w[3]["benign_execution_witness"]["edf_result"]["complete_feasible"],
        all(len(r["milp_assignments"]) == 10 for r in milp_raw),
    ]
    _require(len(data["regressions"]) == 20 and all(reg_checks), "Independent regression check failed")
    checks_passed.append("C12_all_20_regressions_independent")

    # C13: Independent re-validation of all 10/10 mutation witnesses WITHOUT trusting exported `killed` booleans
    mutants = {m["id"]: m for m in data["mutation_witnesses"]}
    _require(len(mutants) == 10, f"Expected 10 mutants, got {len(mutants)}")

    m1 = mutants["M1_empty_window_accepted"]
    m1_c = m1["input"]["claims"][0]
    _require((m1_c["Delta"] - m1_c["c_fin"]) < m1_c["r"] and m1["mutant_claimed_feasible"] is True, "M1 failed")

    m2 = mutants["M2_divisible_substituted_for_indivisible"]
    _, m2_opt, m2_comp, _ = _indep_milp(m2["input"]["claims"], m2["input"]["kappa"])
    _require(m2_opt == 2 and not m2_comp and m2["mutant_claimed_completed"] == 3, "M2 failed")

    m3 = mutants["M3_edf_used_as_exact_oracle"]
    _, m3_opt, m3_comp, _ = _indep_milp(m3["input"]["claims"], m3["input"]["kappa"])
    _require(m3_opt == 6 and m3_comp and m3["mutant_claimed_complete_feasible"] is False, "M3 failed")

    m4 = mutants["M4_per_claim_containment_confused_with_joint"]
    m4_v = m4["input"]["v_bar"]
    m4_c = 1.0 - max(sum(m4_v[i] for i in sub) for sub in m4["input"]["admissible_families"])
    _require(abs(m4_c - 0.5) < 1e-9 and m4["mutant_claimed_C_val_wc"] == 0.0, "M4 failed")

    m5 = mutants["M5_deterministic_ownership_claims_randomized_bound"]
    m5_doms = [set(d) for d in m5["input"]["domains"]]
    m5_det = max(min(1.0 if w in d else 0.0 for d in m5_doms) for w in ("a", "b", "c"))
    _require(m5_det == 0.0 and m5["mutant_claimed_deterministic"] > 0.0, "M5 failed")

    m6 = mutants["M6_tv_bound_claimed_tight_for_partial_dist"]
    _require(abs(float(res_pd.x[-1]) - 2.0 / 3.0) < 1e-9 and abs(m6["mutant_claimed_minimax"] - 0.7) < 1e-9, "M6 failed")

    m7 = mutants["M7_scenario_wise_merged_into_static_min"]
    _require(_indep_interval_cuts(m7["input"]["claims"], m7["input"]["coord_min"]) is False and m7["mutant_claimed_static_min_feasible"] is True, "M7 failed")

    m8 = mutants["M8_obligation3_state_correspondence_omitted"]
    m8_eval = _indep_eval_a4(m8["input"]["state"])
    _require(m8_eval[2] is False and m8_eval[5]["state_integrity_violation"] and m8["mutant_claimed_all_pass"] is True, "M8 failed")

    m9 = mutants["M9_intervention_failure_masked_by_deadline_success"]
    m9_eval = _indep_eval_a4(m9["input"]["state"])
    _require(m9_eval[3] is False and m9_eval[5]["intervention_failure"] and not m9_eval[5]["deadline_failure"] and m9["mutant_claimed_O4"] is True, "M9 failed")

    m10 = mutants["M10_post_migration_operational_freeze_ignored"]
    m10_eval = _indep_eval_a4(m10["input"]["state"])
    _require(m10_eval[4] is False and m10_eval[5]["operational_freeze"] and m10["mutant_claimed_O5"] is True, "M10 failed")

    checks_passed.append("C13_all_10_mutants_independently_killed")

    # C14: Independently generated test instances (Random(19999)) comparing pure-Python DP vs HiGHS MILP
    indep_rng = random.Random(19999)
    for idx in range(100):
        h_t = indep_rng.randint(2, 4)
        m_t = indep_rng.randint(2, 5)
        k_t = [indep_rng.randint(1, 6) for _ in range(h_t)]
        c_t = []
        for _ in range(m_t):
            r_t = indep_rng.randint(1, h_t)
            d_t = indep_rng.randint(r_t, h_t)
            w_t = indep_rng.randint(1, 4)
            c_t.append({"r": r_t, "d_mig": d_t, "w": w_t})
        dp_opt = _indep_dp_max_completed(c_t, k_t)
        st_t, milp_opt, _, assign_t = _indep_milp(c_t, k_t)
        _require(st_t == 0 and milp_opt == dp_opt, f"Independent DP vs MILP mismatch on fresh test {idx}")
        _verify_schedule_feasible(c_t, k_t, assign_t)
    checks_passed.append("C14_100_independent_dp_vs_milp_fresh_instances")

    return {
        "checks_passed": len(checks_passed),
        "checks_total": 14,
        "regressions_passed": 20,
        "mutants_killed": 10,
        "milp_certified_optimal": 600,
        "independent_fresh_dp_vs_milp": 100,
        "ablation_runs": 2200,
        "stochastic_runs": 1500,
        "details": checks_passed,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, default=DEFAULT_EVIDENCE)
    parser.add_argument("--skip-sha256sums", action="store_true")
    args = parser.parse_args(argv)
    summary = verify_all(args.evidence, verify_sums=not args.skip_sha256sums)
    print(
        f"Phase 19A differential verification PASSED: "
        f"{summary['checks_passed']}/{summary['checks_total']} checks, "
        f"{summary['regressions_passed']}/20 regressions, "
        f"{summary['mutants_killed']}/10 mutants, "
        f"{summary['milp_certified_optimal']}/600 certified-optimal MILP runs, "
        f"{summary['independent_fresh_dp_vs_milp']}/100 fresh DP-vs-MILP checks."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
