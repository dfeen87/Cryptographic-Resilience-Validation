#!/usr/bin/env python3
"""Reproduce counterexamples against an unmodified pinned baseline checkout."""
import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path


def observe(eng):
    def capture(operation):
        try:
            return operation()
        except ValueError as error:
            return {"ValueError": str(error)}

    empty = eng.HypergraphSpec("empty", {"a": "math"}, {"x": frozenset("a")}, ())
    math_collision = eng.HypergraphSpec(
        "collision", {"d_unk": "math"}, {"x": frozenset({"d_unk"})},
        (frozenset("x"),), {"d_unk": frozenset({"d_unk"})},
    )
    stages = [eng.MigrationStageSpec(t, 1, empty, ()) for t in range(2)]
    infinite = eng.solve_exact_adaptive_migration("infinite", stages, budget_b=0, k_target=1_000_000)
    rotating = [
        eng.MigrationStageSpec(t, 1, eng.HypergraphSpec(
            str(t), {"a": "infra", "b": "auth"}, {"x": frozenset(r)}, (frozenset("x"),),
        ), ()) for t, r in enumerate(("a", "b"))
    ]
    arch = eng.build_historical_d0_d6_and_d7()["D7"]
    d0 = eng.build_historical_d0_d6_and_d7()["D0"]
    d1 = eng.build_historical_d0_d6_and_d7()["D1"]
    gov = arch.unified_hypergraph(eng.AUTH_PATHS[:-1])
    sm = eng.ContainmentStateMachine(gov)
    sm.inject_compromise("cred_v1", is_l1_key=True)
    sm.latch_containment()
    released, _ = sm.attempt_release(new_epoch=2, new_cred="fresh", trusted_recovery=True,
                                     revocation_complete=True, replacement_valid=True, continuity_valid=True)
    sm.tick_exposure(3)
    cuts = eng.evaluate_architecture_cuts(arch)
    evidence = eng.OperationalEvidenceBundle(True, True, frozenset(), True, True, 0, 0)
    duplicate = replace(arch, hsm_specs=(arch.hsm_specs[0],) * 4)
    c10a = eng.evaluate_eq_D12_envelope(
        d0, eng.evaluate_architecture_cuts(d0),
        replace(evidence, c_unk_components=frozenset({"l1_classic_script"}), k_min=1, budget_b=0),
    )
    weak_gov = eng.HypergraphSpec("takeover-only", {"g": "auth", "a": "math", "b": "math"},
                                  {"x": frozenset("g")}, (frozenset("x"),))
    asset = eng.StageUTXO("u", 7, 1, ("x", "y"), "abstract", "abstract", frozenset("ab"), (), None, None)
    utxo_stages = [eng.MigrationStageSpec(t, 1, weak_gov, (asset,)) for t in range(2)]
    cp1, cp2 = (eng._make_cp(w, 12, nonce, 2) for w, nonce in (("W1", 3), ("W2", 4)))
    legacy_verified = [cp for cp in (cp1, cp2) if eng.verify_checkpoint_context(cp, "wallet_alpha", 5, "pol_hash_v5")]
    report = eng.run_full_validation_suite()
    return {
        "source_sha256": eng.compute_self_sha256(),
        "unknown_roots_results": [capture(lambda: solver(empty, frozenset({"unknown"})).kappa)
                                   for solver in (eng.solve_min_cut_id_mhs, eng.solve_min_cut_bnb_dual)],
        "open_world_collision": capture(lambda: eng.evaluate_open_world_uncertainty(math_collision, frozenset("x"))),
        "infinite_J1_and_J2": [infinite["J1_adapt_augmented"], infinite["J2_adapt_hours"]],
        "no_post_initial_stage": capture(lambda: eng.solve_exact_adaptive_migration(
            "one", stages[:1], budget_b=0, k_target=1)["J1_adapt_augmented"]),
        "zero_dwell_schedule": capture(lambda: eng.solve_exact_adaptive_migration(
            "zero", [replace(st, dwell_hours=0) for st in stages], budget_b=0, k_target=1)["J2_adapt_hours"]),
        "unverified_remediation_J2": eng.solve_exact_adaptive_migration(
            "rotating", rotating, budget_b=1, k_target=1)["J2_adapt_hours"],
        "mathematical_failure_is_outage": d1.availability_hypergraph("spend_live").is_compromised({"a_ECC"}),
        "l1_release_and_exposure_ticks_after_3": [released, sm.state.exposure_ticks["cred_v1"]],
        "governance_only_takeover_J3": eng.solve_exact_adaptive_migration(
            "scope", utxo_stages, budget_b=0, k_target=2)["J3_adapt_sats_hours"],
        "checkpoint_tie_selects_by_order": [
            max(xs, key=lambda cp: cp.seq_id).nonce for xs in (legacy_verified, legacy_verified[::-1])
        ],
        "all_caller_assertions_true": eng.evaluate_eq_D12_envelope(arch, cuts, evidence)["envelope_verdict"],
        "duplicate_hsm_envelope_predicate": eng.evaluate_eq_D12_envelope(
            duplicate, eng.evaluate_architecture_cuts(duplicate), evidence)["predicates"]["HardwareValid"],
        "negative_J3_envelope_predicate": eng.evaluate_eq_D12_envelope(
            arch, cuts, replace(evidence, j3_measured_sats_hours=-1))["predicates"]["ExposureBounded"],
        "C10a_floor_one": [c10a["uncertainty_detail"]["eq_C10a_holds"], c10a["predicates"]["UncertaintyBounded"]],
        "reconstructed_topology_cuts": {key: value["kappa_total"]
                                        for key, value in report["ablation_and_sensitivity"]["baseline_D0_D7"].items()},
        "null_hypotheses": {k: row["verdict"] for k, row in report["null_hypotheses_H01_H06"].items()},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.baseline.resolve()))
    import appendix_bcd_validation_engine as baseline
    print(json.dumps(observe(baseline), indent=2, sort_keys=True, allow_nan=False))
