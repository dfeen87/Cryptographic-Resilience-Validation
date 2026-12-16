"""Phase 19A computational qualification suite runner.

Separately implemented supplementary computational campaign (distinct from
Two-Strand Ledger-Wallet Pairing V4.2 Appendix A Table 19 stdlib checks and
distinct from earlier exploratory Gemini experiments).

Generates ``experiments/phase19/phase19a/evidence_phase19.json`` containing:
- Appendix A exact/LP checks, CE1, CE2, empty-window rejection, unrestricted
  Conjecture C.1/C.2 counterexamples, and 5 Theorem A.4 premise-removal pairs
- 600 certified-optimal MILP runs (with returned schedules & invariant checks)
- 2,200 mechanistic Theorem A.4 5-obligation ablation runs with separated
  checkpoint/ownership, authorization, state integrity, deadline, intervention,
  and operational freeze failure modes + exact same-run inclusion-exclusion
- 1,500 stochastic cluster runs with Student-t CIs, 10,000-resample cluster
  bootstrap CIs (seed 19009), CVaR95, Wilson 95% CIs, Welch/permutation tests
  (seed 19008), and Fisher exact + Newcombe-Wilson CIs
- 20 regression assertions and 10 mutation witnesses (M1-M10)
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys
from typing import Any

import numpy as np
from numpy.random import Generator, PCG64

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import phase19_kernel as k  # noqa: E402


DEFAULT_OUT = HERE / "evidence_phase19.json"


def _canonical_json(obj: object) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n"


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def run_appendix_checks() -> dict[str, Any]:
    """Run exhaustive 81-profile, LP, EDF/slack, and counterexample checks."""
    # 1. Exhaustive 81 profiles
    kappa_81 = [1, 1, 2]
    feasible_81 = 0
    agreements_81 = 0
    for d_tuple in itertools.product((1, 2, 3), repeat=4):
        claims = [{"r": 1, "d_mig": d, "w": 1} for d in d_tuple]
        prefix_ok = all(sum(1 for d in d_tuple if d <= t) <= sum(kappa_81[:t]) for t in (1, 2, 3))
        milp_ok = k.solve_indivisible_milp(claims, kappa_81)["complete_feasible"]
        edf_ok = k.run_edf_scheduler(claims, kappa_81, "asc")["complete_feasible"]
        if prefix_ok == milp_ok == edf_ok:
            agreements_81 += 1
        if milp_ok:
            feasible_81 += 1

    # 2. Theorem A.5
    t_a5_1 = k.evaluate_containment_family([0.5, 0.5], [[], [0], [1]])
    t_a5_2 = k.evaluate_containment_family([0.7, 0.3], [[0]])

    # 3. Theorem A.7 triangle overlap
    tri_domains = [{"a", "b"}, {"b", "c"}, {"a", "c"}]
    tri_results = {
        str(r_val): k.solve_ownership_minimax_lp(tri_domains, r=r_val)
        for r_val in (0.0, 0.25, 0.5, 1.0)
    }

    # 4. Prop A.8 partial distinguishability
    part_dist = k.solve_partial_distinguishability_lp([[0.8, 0.2], [0.4, 0.6]], r=0.0)

    # 5. Randomized LP robustness (seed 19005)
    rng_lp = Generator(PCG64(19005))
    lp_max_duality_gap = 0.0
    lp_tv_violations = 0
    for _ in range(100):
        p1 = rng_lp.dirichlet([2.0, 2.0, 2.0])
        p2 = rng_lp.dirichlet([2.0, 2.0, 2.0])
        r_val = round(float(rng_lp.uniform(0.0, 0.5)), 4)
        res = k.solve_partial_distinguishability_lp([p1.tolist(), p2.tolist()], r=r_val)
        gap = abs(res["V_primal"] - res["V_dual"])
        if gap > lp_max_duality_gap:
            lp_max_duality_gap = gap
        if res["V_primal"] > res["TV_bound"] + 1e-8:
            lp_tv_violations += 1

    # 6. Randomized w_max slack sufficiency & EDF vs MILP (seed 19006)
    rng_edf = Generator(PCG64(19006))
    slack_clipped_cnt = 0
    slack_unclipped_cnt = 0
    slack_violations = 0
    cuts_flow_mismatches = 0
    for _ in range(500):
        h = int(rng_edf.integers(2, 7))
        m = int(rng_edf.integers(2, 9))
        w = [int(x) for x in rng_edf.integers(1, 6, size=m)]
        d = [int(x) for x in rng_edf.integers(1, h + 1, size=m)]
        cap = [int(x) for x in rng_edf.integers(0, 13, size=h)]
        claims = [{"r": 1, "d_mig": di, "w": wi} for wi, di in zip(w, d)]
        cuts_ok = k.check_interval_cuts(claims, cap)["feasible"]
        flow_ok = k.solve_divisible_maxflow(claims, cap)["feasible"]
        if cuts_ok != flow_ok:
            cuts_flow_mismatches += 1
        slack = k.check_wmax_slack_sufficient(claims, cap)
        edf_a = k.run_edf_scheduler(claims, cap, "asc")["complete_feasible"]
        edf_d = k.run_edf_scheduler(claims, cap, "desc")["complete_feasible"]
        if slack["sufficient_clipped"]:
            slack_clipped_cnt += 1
            if not (edf_a and edf_d):
                slack_violations += 1
        if slack["sufficient_unclipped"]:
            slack_unclipped_cnt += 1

    # 7. Witnesses CE1, CE2, empty window, Conjecture C.1/C.2, Theorem A.4 premise removals
    ce1_claims = [{"r": 1, "d_mig": 2, "w": 2} for _ in range(3)]
    ce1_kappa = [3, 3]
    ce1 = {
        "claims": ce1_claims,
        "kappa": ce1_kappa,
        "interval_cuts": k.check_interval_cuts(ce1_claims, ce1_kappa),
        "divisible_maxflow": k.solve_divisible_maxflow(ce1_claims, ce1_kappa),
        "indivisible_milp": k.solve_indivisible_milp(ce1_claims, ce1_kappa),
    }

    ce2_claims = [
        {"r": 2, "d_mig": 3, "w": 4},
        {"r": 1, "d_mig": 2, "w": 2},
        {"r": 2, "d_mig": 2, "w": 2},
        {"r": 1, "d_mig": 3, "w": 4},
        {"r": 1, "d_mig": 2, "w": 2},
        {"r": 2, "d_mig": 2, "w": 2},
    ]
    ce2_kappa = [7, 7, 7]
    ce2 = {
        "claims": ce2_claims,
        "kappa": ce2_kappa,
        "edf_asc": k.run_edf_scheduler(ce2_claims, ce2_kappa, "asc"),
        "edf_desc": k.run_edf_scheduler(ce2_claims, ce2_kappa, "desc"),
        "indivisible_milp": k.solve_indivisible_milp(ce2_claims, ce2_kappa),
    }

    ew_claims = [{"r": 2, "Delta": 2, "c_fin": 1, "w": 1}]
    ew = {
        "claims": ew_claims,
        "validation": k.validate_migration_windows(ew_claims, 5),
        "milp": k.solve_indivisible_milp(ew_claims, [5, 5, 5, 5, 5]),
    }

    conjectures = k.generate_unrestricted_conjecture_counterexamples(seed=19007)
    a4_premise_witnesses = k.build_theorem_a4_premise_removal_witnesses()

    return {
        "exhaustive_81_profiles": {
            "total": 81,
            "three_way_agreements": agreements_81,
            "feasible": feasible_81,
            "infeasible": 81 - feasible_81,
        },
        "theorem_a5_counterexamples": {"case1": t_a5_1, "case2": t_a5_2},
        "theorem_a7_triangle_overlap": tri_results,
        "prop_a8_partial_distinguishability": part_dist,
        "randomized_lp_robustness": {
            "seed": 19005,
            "instances": 100,
            "max_duality_gap": k.r12(lp_max_duality_gap),
            "tv_bound_violations": lp_tv_violations,
        },
        "randomized_edf_slack_validation": {
            "seed": 19006,
            "instances": 500,
            "cuts_flow_mismatches": cuts_flow_mismatches,
            "slack_clipped_count": slack_clipped_cnt,
            "slack_unclipped_count": slack_unclipped_cnt,
            "slack_violations": slack_violations,
        },
        "CE1_integrality_gap": ce1,
        "CE2_simultaneous_edf_failure": ce2,
        "empty_effective_window": ew,
        "unrestricted_conjectures": conjectures,
        "theorem_a4_premise_removal_witnesses": a4_premise_witnesses,
    }


def run_milp_campaign(cfg: dict[str, Any]) -> dict[str, Any]:
    """Run all 600 MILP instances across 6 integer capacity levels (seed 17081)."""
    milp_cfg = cfg["milp_campaign"]
    horizon = int(milp_cfg["horizon"])
    m = int(milp_cfg["num_claims"])
    w_lo, w_hi = int(milp_cfg["weight_range"][0]), int(milp_cfg["weight_range"][1])
    r_lo, r_hi = int(milp_cfg["release_range"][0]), int(milp_cfg["release_range"][1])
    nom_runs = int(milp_cfg["nominal_runs_per_capacity"])
    cong_runs = int(milp_cfg["congested_runs_per_capacity"])

    rng = Generator(PCG64(17081))
    raw_runs: list[dict[str, Any]] = []
    summary_by_level: list[dict[str, Any]] = []
    run_id = 0

    for lvl in milp_cfg["levels"]:
        label = lvl["label"]
        k_nom = int(lvl["kappa"])
        k_cong = int(lvl["congestion_kappa"])
        lvl_records: list[dict[str, Any]] = []

        for regime, k_slot, count in (
            ("nominal", k_nom, nom_runs),
            ("congested", k_cong, cong_runs),
        ):
            for _ in range(count):
                weights = [int(x) for x in rng.integers(w_lo, w_hi + 1, size=m)]
                releases = [int(x) for x in rng.integers(r_lo, r_hi + 1, size=m)]
                deadlines = [int(x) for x in rng.integers(releases, horizon + 1)]
                claims = [
                    {"r": r_i, "d_mig": d_i, "w": w_i}
                    for r_i, d_i, w_i in zip(releases, deadlines, weights)
                ]
                kappa_vec = [k_slot] * horizon

                cuts = k.check_interval_cuts(claims, kappa_vec)
                flow = k.solve_divisible_maxflow(claims, kappa_vec)
                milp = k.solve_indivisible_milp(claims, kappa_vec)
                edf_asc = k.run_edf_scheduler(claims, kappa_vec, "asc")
                edf_desc = k.run_edf_scheduler(claims, kappa_vec, "desc")

                rec = {
                    "run_id": run_id,
                    "level": label,
                    "regime": regime,
                    "kappa_slot": k_slot,
                    "kappa": kappa_vec,
                    "claims": claims,
                    "interval_cuts_feasible": cuts["feasible"],
                    "divisible_max_flow": flow["max_flow"],
                    "divisible_total_weight": flow["total_weight"],
                    "divisible_feasible": flow["feasible"],
                    "milp_status": milp["status"],
                    "milp_complete_feasible": milp["complete_feasible"],
                    "milp_partial_only": milp["partial_only"],
                    "milp_opt_completed": milp["opt_completed"],
                    "milp_assignments": milp["assignments"],
                    "witness_migrated_weight": milp["witness_migrated_weight"],
                    "edf_asc_completed": edf_asc["completed"],
                    "edf_asc_complete": edf_asc["complete_feasible"],
                    "edf_desc_completed": edf_desc["completed"],
                    "edf_desc_complete": edf_desc["complete_feasible"],
                }
                raw_runs.append(rec)
                lvl_records.append(rec)
                run_id += 1

        nom_recs = [r for r in lvl_records if r["regime"] == "nominal"]
        cong_recs = [r for r in lvl_records if r["regime"] == "congested"]
        nom_comp = sum(1 for r in nom_recs if r["milp_complete_feasible"])
        cong_comp = sum(1 for r in cong_recs if r["milp_complete_feasible"])
        nom_cert = sum(1 for r in nom_recs if r["milp_status"] == 0)
        cong_cert = sum(1 for r in cong_recs if r["milp_status"] == 0)

        summary_by_level.append(
            {
                "label": label,
                "kappa": k_nom,
                "congestion_kappa": k_cong,
                "actual_headroom_ratio": k.r10(k_nom / int(milp_cfg["base_slot_capacity"])),
                "actual_congestion_retention_ratio": k.r10(k_cong / k_nom),
                "total_runs": len(lvl_records),
                "certified_optimal_runs": nom_cert + cong_cert,
                "nominal": {
                    "runs": len(nom_recs),
                    "complete_feasible": nom_comp,
                    "partial_only": len(nom_recs) - nom_comp,
                    "divisible_feasible": sum(1 for r in nom_recs if r["divisible_feasible"]),
                    "edf_asc_complete": sum(1 for r in nom_recs if r["edf_asc_complete"]),
                    "edf_desc_complete": sum(1 for r in nom_recs if r["edf_desc_complete"]),
                    "mean_opt_completed": k.r10(sum(r["milp_opt_completed"] for r in nom_recs) / len(nom_recs)),
                    "wilson_95": list(k.wilson_ci(nom_comp, len(nom_recs))),
                },
                "congested": {
                    "runs": len(cong_recs),
                    "complete_feasible": cong_comp,
                    "partial_only": len(cong_recs) - cong_comp,
                    "divisible_feasible": sum(1 for r in cong_recs if r["divisible_feasible"]),
                    "edf_asc_complete": sum(1 for r in cong_recs if r["edf_asc_complete"]),
                    "edf_desc_complete": sum(1 for r in cong_recs if r["edf_desc_complete"]),
                    "mean_opt_completed": k.r10(sum(r["milp_opt_completed"] for r in cong_recs) / len(cong_recs)),
                    "wilson_95": list(k.wilson_ci(cong_comp, len(cong_recs))),
                },
                "nominal_vs_congested_comparison": k.fisher_and_newcombe_wilson(
                    nom_comp, len(nom_recs), cong_comp, len(cong_recs)
                ),
            }
        )

    invariant_projection = [
        {
            "run_id": r["run_id"],
            "milp_status": r["milp_status"],
            "milp_opt_completed": r["milp_opt_completed"],
            "milp_complete_feasible": r["milp_complete_feasible"],
            "divisible_max_flow": r["divisible_max_flow"],
            "interval_cuts_feasible": r["interval_cuts_feasible"],
            "edf_asc_completed": r["edf_asc_completed"],
            "edf_desc_completed": r["edf_desc_completed"],
        }
        for r in raw_runs
    ]
    invariant_digest = hashlib.sha256(_canonical_json(invariant_projection).encode("utf-8")).hexdigest()

    certified_optimal_total = sum(1 for r in raw_runs if r["milp_status"] == 0)
    return {
        "seed": 17081,
        "objective": milp_cfg["objective"],
        "witness_tie_break_note": (
            "milp_assignments and witness_migrated_weight reflect the solver witness "
            "for maximize_migrated_claim_count, which can vary across HiGHS versions "
            "on degenerate optima; milp_opt_completed and milp_complete_feasible are solver-invariant."
        ),
        "invariant_milp_sha256": invariant_digest,
        "total_runs": len(raw_runs),
        "certified_optimal_runs": certified_optimal_total,
        "summary_by_level": summary_by_level,
        "raw_runs": raw_runs,
    }


def run_ablation_campaign(cfg: dict[str, Any]) -> dict[str, Any]:
    """Run 2,200 mechanistic Theorem A.4 5-obligation ablation runs (seed 19003)."""
    ab_cfg = cfg["ablation_campaign"]
    runs_per_cfg = int(ab_cfg["runs_per_configuration"])
    rng = Generator(PCG64(19003))

    raw_runs: list[dict[str, Any]] = []
    summary_by_cfg: list[dict[str, Any]] = []
    run_id = 0

    for c_entry in ab_cfg["configurations"]:
        name = c_entry["name"]
        cfg_runs: list[dict[str, Any]] = []

        for _ in range(runs_per_cfg):
            u = rng.random(10)
            chk_ok = bool(u[0] >= c_entry["p_checkpoint_corrupt"])
            own_ok = bool(u[1] >= c_entry["p_ownership_ambig"])
            auth_ok = bool(u[2] >= c_entry["p_auth_viol"])
            # Split state integrity drift across digest, epoch, and satoshis deterministically
            state_ok = bool(u[3] >= c_entry["p_state_drift"])
            digest_ok = state_ok or (u[4] >= 0.45)
            epoch_ok = state_ok or (not digest_ok and u[4] < 0.25) or (digest_ok and u[4] >= 0.25)
            sats_ok = state_ok or (digest_ok and epoch_ok and False)
            if not state_ok and digest_ok and epoch_ok and sats_ok:
                digest_ok = False  # guarantee concrete state witness fails when state_ok is False

            deadline_ok = bool(u[5] >= c_entry["p_slot_capacity_shortfall"])
            delay = 45.0 + 30.0 * float(u[6]) + (85.0 if u[7] < c_entry["p_intervention_spike"] else 0.0)
            signer_ok = bool(u[8] >= c_entry["p_signer_loss"])
            unfrozen = bool(u[9] >= c_entry["p_escrow_freeze"])

            # Split authorization fault subtypes cleanly from u[2]
            pq_valid = True if auth_ok else bool(u[2] >= 0.35 * c_entry["p_auth_viol"])
            revoked_acc = False if auth_ok else bool(0.35 * c_entry["p_auth_viol"] <= u[2] < 0.70 * c_entry["p_auth_viol"])
            dest_bound = "dest-pq-01" if (auth_ok or pq_valid is False or revoked_acc) else "dest-unbound-rogue"

            state: dict[str, Any] = {
                "checkpoint_anchored": chk_ok,
                "checkpoint_root": "chk-root-01" if chk_ok else "chk-corrupt",
                "expected_checkpoint_root": "chk-root-01",
                "resolved_owner": "owner-alpha" if own_ok else "owner-ambiguous",
                "initial_owner": "owner-alpha",
                "ownership_conflict": not own_ok,
                "pq_auth_valid": pq_valid,
                "revoked_cred_accepted": revoked_acc,
                "destination_bound": dest_bound,
                "expected_destination": "dest-pq-01",
                "wallet_digest": "digest-e10" if digest_ok else "digest-stale",
                "ledger_digest": "digest-e10",
                "wallet_epoch": 10 if epoch_ok else 8,
                "ledger_epoch": 10,
                "wallet_sats": 100000 if sats_ok else 95000,
                "ledger_sats": 100000,
                "r": 1,
                "Delta": 4,
                "c_fin": 1,
                "assigned_slot": 2 if deadline_ok else None,
                "slot_load": 3 if deadline_ok else 6,
                "slot_capacity": 5,
                "delay": k.r10(delay),
                "delta_preempt": 120.0,
                "post_mig_signers": 2 if signer_ok else 1,
                "post_mig_quorum": 2,
                "post_mig_escrow_frozen": not unfrozen,
            }
            ev = k.evaluate_theorem_a4_execution(state)
            rec = {
                "run_id": run_id,
                "config": name,
                "state": state,
                "O1": ev["O1"],
                "O2": ev["O2"],
                "O3": ev["O3"],
                "O4": ev["O4"],
                "O5": ev["O5"],
                "all_pass": ev["all_pass"],
                "any_fail": ev["any_fail"],
                "failure_modes": ev["failure_modes"],
            }
            raw_runs.append(rec)
            cfg_runs.append(rec)
            run_id += 1

        n_c = len(cfg_runs)
        all_pass_cnt = sum(1 for r in cfg_runs if r["all_pass"])
        ablation_deltas = {}
        for j in range(1, 6):
            without_j = sum(
                1 for r in cfg_runs if all(r[f"O{m}"] for m in range(1, 6) if m != j)
            )
            ablation_deltas[f"without_O{j}_pass_rate"] = k.r10(without_j / n_c)
            ablation_deltas[f"O{j}_risk_delta"] = k.r10((without_j - all_pass_cnt) / n_c)

        mode_names = list(cfg_runs[0]["failure_modes"].keys())
        summary_by_cfg.append(
            {
                "config": name,
                "runs": n_c,
                "all_5_pass_count": all_pass_cnt,
                "all_5_pass_rate": k.r10(all_pass_cnt / n_c),
                "all_5_wilson_95": list(k.wilson_ci(all_pass_cnt, n_c)),
                "obligation_fail_counts": {
                    f"O{j}": sum(1 for r in cfg_runs if not r[f"O{j}"]) for j in range(1, 6)
                },
                "separated_failure_mode_counts": {
                    mn: sum(1 for r in cfg_runs if r["failure_modes"][mn]) for mn in mode_names
                },
                "ablation_deltas": ablation_deltas,
            }
        )

    # Exact same-run inclusion-exclusion across all 2,200 runs
    fail_flags = [
        [not r["O1"], not r["O2"], not r["O3"], not r["O4"], not r["O5"]]
        for r in raw_runs
    ]
    subset_terms: dict[str, int] = {}
    alternating_sum = 0
    for r_len in range(1, 6):
        sign = 1 if r_len % 2 == 1 else -1
        for combo in itertools.combinations(range(5), r_len):
            cnt = sum(1 for row in fail_flags if all(row[idx] for idx in combo))
            key = ",".join(f"F{idx + 1}" for idx in combo)
            subset_terms[key] = cnt
            alternating_sum += sign * cnt

    union_fail_count = sum(1 for r in raw_runs if r["any_fail"])
    all_pass_total = sum(1 for r in raw_runs if r["all_pass"])
    assert alternating_sum == union_fail_count
    assert union_fail_count + all_pass_total == len(raw_runs)

    mode_totals = {
        mn: sum(1 for r in raw_runs if r["failure_modes"][mn])
        for mn in raw_runs[0]["failure_modes"]
    }

    return {
        "seed": 19003,
        "normative_reference": "Theorem A.4 (Two-Strand Ledger-Wallet Pairing V4.2)",
        "total_runs": len(raw_runs),
        "all_pass_total": all_pass_total,
        "union_fail_count": union_fail_count,
        "separated_failure_mode_totals": mode_totals,
        "inclusion_exclusion": {
            "nonempty_subset_count": len(subset_terms),
            "alternating_sum": alternating_sum,
            "union_fail_count": union_fail_count,
            "matches_exact_identity": alternating_sum == union_fail_count,
            "subset_intersection_counts": subset_terms,
        },
        "summary_by_configuration": summary_by_cfg,
        "raw_runs": raw_runs,
    }


def _cvar(values: np.ndarray, alpha: float) -> float:
    q = float(np.quantile(values, alpha))
    tail = values[values >= q - 1e-15]
    return float(tail.mean())


def run_stochastic_campaign(cfg: dict[str, Any]) -> dict[str, Any]:
    """Run 1,500 stochastic cluster runs with t-CIs, bootstrap CIs, CVaR95, Wilson & tests."""
    st_cfg = cfg["stochastic_campaign"]
    clusters = int(st_cfg["clusters_per_regime"])
    trials_per_cluster = int(st_cfg["runs_per_cluster"])
    alpha = float(st_cfg["cvar_alpha"])
    n_boot = int(st_cfg["bootstrap_resamples"])
    n_perm = int(st_cfg["permutation_resamples"])

    rng = Generator(PCG64(19004))
    raw_runs: list[dict[str, Any]] = []
    summary_by_regime: list[dict[str, Any]] = []
    cluster_breach_by_regime: dict[str, list[float]] = {}
    run_breach_counts: dict[str, tuple[int, int]] = {}
    run_id = 0

    for reg in st_cfg["regimes"]:
        name = reg["name"]
        delta = float(reg["delta_preempt"])
        b_delay = float(reg["base_delay"])
        l_jitter = float(reg["jitter_max"])
        p_spike = float(reg["spike_prob"])
        d_spike = float(reg["spike_delay"])
        p_shared = float(reg["shared_root_prob"])
        l_shared = float(reg["shared_root_loss"])

        cluster_breach_rates: list[float] = []
        cluster_cvar95_vals: list[float] = []
        reg_losses: list[float] = []
        reg_breaches = 0
        reg_total = clusters * trials_per_cluster

        for cid in range(clusters):
            c_breaches = 0
            c_losses: list[float] = []
            for tid in range(trials_per_cluster):
                u1 = float(rng.random())
                u2 = float(rng.random())
                u_spike = float(rng.random())
                u_shared = float(rng.random())

                jitter = 0.5 * (u1 + u2) * l_jitter
                spike = d_spike if u_spike < p_spike else 0.0
                delay = b_delay + jitter + spike
                breach = bool(delay >= delta)
                shared_hit = bool(u_shared < p_shared)

                overshoot = max(0.0, (delay - delta) / delta)
                loss = min(1.0, overshoot + (l_shared if shared_hit else 0.0))

                c_breaches += int(breach)
                reg_breaches += int(breach)
                c_losses.append(loss)
                reg_losses.append(loss)

                raw_runs.append(
                    {
                        "run_id": run_id,
                        "regime": name,
                        "cluster_id": cid,
                        "trial_in_cluster": tid,
                        "delay": k.r10(delay),
                        "breach": breach,
                        "shared_root_hit": shared_hit,
                        "loss": k.r10(loss),
                    }
                )
                run_id += 1

            cluster_breach_rates.append(c_breaches / trials_per_cluster)
            cluster_cvar95_vals.append(_cvar(np.asarray(c_losses, dtype=float), alpha))

        cluster_breach_by_regime[name] = cluster_breach_rates
        run_breach_counts[name] = (reg_breaches, reg_total)

        summary_by_regime.append(
            {
                "regime": name,
                "runs": reg_total,
                "clusters": clusters,
                "runs_per_cluster": trials_per_cluster,
                "breach_count": reg_breaches,
                "breach_rate": k.r10(reg_breaches / reg_total),
                "run_wilson_95": list(k.wilson_ci(reg_breaches, reg_total)),
                "run_loss_mean": k.r10(float(np.mean(reg_losses))),
                "run_loss_cvar95": k.r10(_cvar(np.asarray(reg_losses, dtype=float), alpha)),
                "cluster_breach_student_t_95": k.cluster_student_t_ci(cluster_breach_rates),
                "cluster_breach_bootstrap_95": k.cluster_bootstrap_ci(
                    cluster_breach_rates, seed=19009, resamples=n_boot
                ),
                "cluster_cvar95_student_t_95": k.cluster_student_t_ci(cluster_cvar95_vals),
                "cluster_cvar95_bootstrap_95": k.cluster_bootstrap_ci(
                    cluster_cvar95_vals, seed=19009, resamples=n_boot
                ),
            }
        )

    baseline_clusters = cluster_breach_by_regime["baseline"]
    b_s, b_n = run_breach_counts["baseline"]
    pairwise_vs_baseline: list[dict[str, Any]] = []
    for reg in st_cfg["regimes"]:
        name = reg["name"]
        if name == "baseline":
            continue
        r_s, r_n = run_breach_counts[name]
        pairwise_vs_baseline.append(
            {
                "regime": name,
                "reference": "baseline",
                "cluster_welch_and_permutation": k.welch_and_permutation_test(
                    cluster_breach_by_regime[name],
                    baseline_clusters,
                    seed=19008,
                    resamples=n_perm,
                ),
                "run_fisher_and_newcombe_wilson": k.fisher_and_newcombe_wilson(
                    r_s, r_n, b_s, b_n
                ),
            }
        )

    return {
        "seed": 19004,
        "bootstrap_seed": 19009,
        "permutation_seed": 19008,
        "total_runs": len(raw_runs),
        "summary_by_regime": summary_by_regime,
        "pairwise_vs_baseline": pairwise_vs_baseline,
        "raw_runs": raw_runs,
    }


def build_regressions(
    appendix: dict[str, Any],
    milp: dict[str, Any],
    ablation: dict[str, Any],
    stochastic: dict[str, Any],
) -> list[dict[str, Any]]:
    """Define 20 independently verifiable regression assertions (R01-R20)."""
    a4_w = appendix["theorem_a4_premise_removal_witnesses"]
    modes = ablation["separated_failure_mode_totals"]
    specs = [
        ("R01_exhaustive_81_profiles", appendix["exhaustive_81_profiles"]["three_way_agreements"] == 81 and appendix["exhaustive_81_profiles"]["feasible"] == 27),
        ("R02_ce1_integrality_gap", appendix["CE1_integrality_gap"]["divisible_maxflow"]["feasible"] and not appendix["CE1_integrality_gap"]["indivisible_milp"]["complete_feasible"] and appendix["CE1_integrality_gap"]["indivisible_milp"]["opt_completed"] == 2),
        ("R03_ce2_edf_failure", appendix["CE2_simultaneous_edf_failure"]["edf_asc"]["completed"] == 5 and appendix["CE2_simultaneous_edf_failure"]["edf_desc"]["completed"] == 5 and appendix["CE2_simultaneous_edf_failure"]["indivisible_milp"]["opt_completed"] == 6),
        ("R04_empty_window_rejected", not appendix["empty_effective_window"]["validation"]["valid"] and not appendix["empty_effective_window"]["milp"]["complete_feasible"]),
        ("R05_theorem_a5_case1", abs(appendix["theorem_a5_counterexamples"]["case1"]["C_val_wc"] - 0.5) < 1e-9),
        ("R06_theorem_a5_case2", abs(appendix["theorem_a5_counterexamples"]["case2"]["C_val_wc"] - 0.3) < 1e-9),
        ("R07_triangle_tau_eq_nu", abs(appendix["theorem_a7_triangle_overlap"]["0.0"]["tau_star"] - 1.5) < 1e-9 and abs(appendix["theorem_a7_triangle_overlap"]["0.0"]["nu_star"] - 1.5) < 1e-9),
        ("R08_triangle_v_star_and_det", abs(appendix["theorem_a7_triangle_overlap"]["0.0"]["V_star_primal"] - 2.0 / 3.0) < 1e-9 and appendix["theorem_a7_triangle_overlap"]["0.0"]["deterministic_binary_refusal_best"] == 0.0),
        ("R09_partial_distinguishability", abs(appendix["prop_a8_partial_distinguishability"]["V_primal"] - 2.0 / 3.0) < 1e-9 and abs(appendix["prop_a8_partial_distinguishability"]["TV_bound"] - 0.7) < 1e-9),
        ("R10_lp_duality_gap_zero", appendix["randomized_lp_robustness"]["max_duality_gap"] < 1e-8 and appendix["randomized_lp_robustness"]["tv_bound_violations"] == 0),
        ("R11_wmax_slack_zero_violations", appendix["randomized_edf_slack_validation"]["slack_clipped_count"] > 0 and appendix["randomized_edf_slack_validation"]["slack_violations"] == 0 and appendix["randomized_edf_slack_validation"]["cuts_flow_mismatches"] == 0),
        ("R12_milp_600_certified_optimal", milp["total_runs"] == 600 and milp["certified_optimal_runs"] == 600),
        ("R13_ablation_2200_inclusion_exclusion", ablation["total_runs"] == 2200 and ablation["inclusion_exclusion"]["matches_exact_identity"]),
        ("R14_stochastic_1500_runs", stochastic["total_runs"] == 1500),
        ("R15_conjecture_c1_counterexample", appendix["unrestricted_conjectures"]["conjecture_C1_counterexample"]["CE1_interval_cuts_feasible"] and not appendix["unrestricted_conjectures"]["conjecture_C1_counterexample"]["CE1_indivisible_complete"]),
        ("R16_conjecture_c2_counterexample", appendix["unrestricted_conjectures"]["conjecture_C2_counterexample"]["joint_containment_C_val_wc"] > 0.0 and appendix["unrestricted_conjectures"]["conjecture_C2_counterexample"]["triangle_deterministic_best"] == 0.0),
        ("R17_theorem_a4_five_premise_removal_pairs", len(a4_w) == 5 and all(not w["failure_witness"]["eval"]["all_pass"] and w["benign_execution_witness"]["eval"]["all_pass"] for w in a4_w)),
        ("R18_theorem_a4_separated_failure_modes_nonzero", all(modes[k_m] > 0 for k_m in ("checkpoint_corrupted", "ownership_ambiguity", "authorization_violation", "state_integrity_violation", "deadline_failure", "intervention_failure", "operational_freeze"))),
        ("R19_theorem_a4_wmax_slack_benign_witness", not a4_w[3]["benign_execution_witness"]["wmax_slack_check"]["sufficient_clipped"] and a4_w[3]["benign_execution_witness"]["edf_result"]["complete_feasible"]),
        ("R20_milp_all_600_schedules_present", all(len(r["milp_assignments"]) == 10 for r in milp["raw_runs"])),
    ]
    for name, ok in specs:
        if not ok:
            raise RuntimeError(f"Regression assertion {name} failed")
    return [{"id": name, "passed": bool(ok)} for name, ok in specs]


def build_mutation_witnesses() -> list[dict[str, Any]]:
    """Construct 10 concrete mutation witnesses M1-M10."""
    base_state = k._baseline_a4_state()
    m8_state = {**base_state, "wallet_epoch": 8, "wallet_digest": "digest-stale-08"}
    m9_state = {**base_state, "delay": 135.0}  # schedule holds, intervention fails
    m10_state = {**base_state, "post_mig_signers": 1, "post_mig_escrow_frozen": True}

    mutants = [
        {
            "id": "M1_empty_window_accepted",
            "description": "Mutant accepts claim with d_mig = 1 < r = 2 as feasible.",
            "input": {"claims": [{"r": 2, "Delta": 2, "c_fin": 1, "w": 1}], "kappa": [5, 5]},
            "mutant_claimed_feasible": True,
            "expected_feasible": False,
            "killed": not k.validate_migration_windows([{"r": 2, "Delta": 2, "c_fin": 1, "w": 1}], 2)["valid"],
        },
        {
            "id": "M2_divisible_substituted_for_indivisible",
            "description": "Mutant uses divisible max-flow (6/6) to claim CE1 is completely schedulable indivisibly.",
            "input": {"claims": [{"r": 1, "d_mig": 2, "w": 2}] * 3, "kappa": [3, 3]},
            "mutant_claimed_completed": 3,
            "expected_max_completed": 2,
            "killed": k.solve_indivisible_milp([{"r": 1, "d_mig": 2, "w": 2}] * 3, [3, 3])["opt_completed"] == 2,
        },
        {
            "id": "M3_edf_used_as_exact_oracle",
            "description": "Mutant claims CE2 is infeasible because EDF-asc and EDF-desc both complete 5/6.",
            "input": {
                "claims": [
                    {"r": 2, "d_mig": 3, "w": 4},
                    {"r": 1, "d_mig": 2, "w": 2},
                    {"r": 2, "d_mig": 2, "w": 2},
                    {"r": 1, "d_mig": 3, "w": 4},
                    {"r": 1, "d_mig": 2, "w": 2},
                    {"r": 2, "d_mig": 2, "w": 2},
                ],
                "kappa": [7, 7, 7],
            },
            "mutant_claimed_complete_feasible": False,
            "expected_complete_feasible": True,
            "killed": k.solve_indivisible_milp(
                [
                    {"r": 2, "d_mig": 3, "w": 4},
                    {"r": 1, "d_mig": 2, "w": 2},
                    {"r": 2, "d_mig": 2, "w": 2},
                    {"r": 1, "d_mig": 3, "w": 4},
                    {"r": 1, "d_mig": 2, "w": 2},
                    {"r": 2, "d_mig": 2, "w": 2},
                ],
                [7, 7, 7],
            )["complete_feasible"],
        },
        {
            "id": "M4_per_claim_containment_confused_with_joint",
            "description": "Mutant sets C_val_wc = 0.0 when each singleton claim is individually coverable.",
            "input": {"v_bar": [0.5, 0.5], "admissible_families": [[], [0], [1]]},
            "mutant_claimed_C_val_wc": 0.0,
            "expected_C_val_wc": 0.5,
            "killed": abs(k.evaluate_containment_family([0.5, 0.5], [[], [0], [1]])["C_val_wc"] - 0.5) < 1e-9,
        },
        {
            "id": "M5_deterministic_ownership_claims_randomized_bound",
            "description": "Mutant claims deterministic policy attains 2/3 on triangle overlap.",
            "input": {"domains": [["a", "b"], ["b", "c"], ["a", "c"]], "r": 0.0},
            "mutant_claimed_deterministic": 2.0 / 3.0,
            "expected_deterministic": 0.0,
            "killed": k.solve_ownership_minimax_lp([{"a", "b"}, {"b", "c"}, {"a", "c"}], 0.0)["deterministic_binary_refusal_best"] == 0.0,
        },
        {
            "id": "M6_tv_bound_claimed_tight_for_partial_dist",
            "description": "Mutant claims TV bound 0.7 is attainable minimax value for P1=(0.8,0.2), P2=(0.4,0.6).",
            "input": {"P_rows": [[0.8, 0.2], [0.4, 0.6]], "r": 0.0},
            "mutant_claimed_minimax": 0.7,
            "expected_minimax": 2.0 / 3.0,
            "killed": abs(k.solve_partial_distinguishability_lp([[0.8, 0.2], [0.4, 0.6]], 0.0)["V_primal"] - 2.0 / 3.0) < 1e-9,
        },
        {
            "id": "M7_scenario_wise_merged_into_static_min",
            "description": "Mutant claims coordinatewise min capacity (0,0) is feasible because scenarios (1,0) and (0,1) are.",
            "input": {"claims": [{"r": 1, "d_mig": 2, "w": 1}], "scenarios": [[1, 0], [0, 1]], "coord_min": [0, 0]},
            "mutant_claimed_static_min_feasible": True,
            "expected_static_min_feasible": False,
            "killed": not k.check_interval_cuts([{"r": 1, "d_mig": 2, "w": 1}], [0, 0])["feasible"],
        },
        {
            "id": "M8_obligation3_state_correspondence_omitted",
            "description": "Mutant accepts a Theorem A.4 state with ledger-wallet epoch/digest mismatch as O3=True.",
            "input": {"state": m8_state},
            "mutant_claimed_all_pass": True,
            "expected_all_pass": False,
            "killed": not k.evaluate_theorem_a4_execution(m8_state)["O3"],
        },
        {
            "id": "M9_intervention_failure_masked_by_deadline_success",
            "description": "Mutant marks O4=True when migration slot schedule fits despite delay >= delta_preempt.",
            "input": {"state": m9_state},
            "mutant_claimed_O4": True,
            "expected_O4": False,
            "killed": (not k.evaluate_theorem_a4_execution(m9_state)["O4"]) and k.evaluate_theorem_a4_execution(m9_state)["failure_modes"]["intervention_failure"],
        },
        {
            "id": "M10_post_migration_operational_freeze_ignored",
            "description": "Mutant marks O5=True when migration completes despite post-migration signer freeze.",
            "input": {"state": m10_state},
            "mutant_claimed_O5": True,
            "expected_O5": False,
            "killed": (not k.evaluate_theorem_a4_execution(m10_state)["O5"]) and k.evaluate_theorem_a4_execution(m10_state)["failure_modes"]["operational_freeze"],
        },
    ]
    if not all(m["killed"] for m in mutants):
        raise RuntimeError("Not all mutation witnesses were killed")
    return mutants


def build_evidence() -> dict[str, Any]:
    cfg = _load_json(HERE / "experiment_configurations.json")
    seeds = _load_json(HERE / "seed_manifest.json")

    appendix = run_appendix_checks()
    milp = run_milp_campaign(cfg)
    ablation = run_ablation_campaign(cfg)
    stochastic = run_stochastic_campaign(cfg)
    regressions = build_regressions(appendix, milp, ablation, stochastic)
    mutants = build_mutation_witnesses()

    payload: dict[str, Any] = {
        "schema_version": "1.0.0",
        "phase": "19A",
        "classification": "Proposed / Modeled — Separately Implemented Supplementary Campaign",
        "scope": (
            "Supplementary Phase 19A computational qualification outside frozen Phase 17C/18 "
            "baselines and outside Two-Strand Ledger-Wallet Pairing V4.2 Appendix A Table 19 "
            "stdlib checks. Not an exact reproduction of earlier exploratory Gemini experiments; "
            "does not establish Tier E7 Bitcoin Core correspondence or production assurance."
        ),
        "configurations": cfg,
        "seed_manifest": seeds,
        "appendix_a_exact_and_lp": appendix,
        "milp_campaign": milp,
        "ablation_campaign": ablation,
        "stochastic_campaign": stochastic,
        "regressions": regressions,
        "mutation_witnesses": mutants,
    }
    digest = hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest()
    payload["canonical_sha256"] = digest
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    payload = build_evidence()
    rendered = _canonical_json(payload)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(rendered, encoding="utf-8")
    print(f"Wrote {args.out} ({payload['canonical_sha256']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
