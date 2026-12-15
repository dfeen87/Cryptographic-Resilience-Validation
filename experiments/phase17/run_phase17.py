"""Deterministic Phase 17 runner generating canonical JSON evidence ledgers."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.phase17.exhaustive_audit import (
    cross_check_exposure_cohorts,
    enumerate_bounded_state_histories,
    enumerate_quorum_regimes,
    enumerate_root_dependency_closures,
)
from experiments.phase17.scenarios import run_all_scenarios


def canonical_dumps(obj: Any) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=True) + "\n"


def build_counterexamples(
    scenarios: List[Dict[str, Any]],
    root_enum: Dict[str, Any],
    quorum_enum: Dict[str, Any],
    state_enum: Dict[str, Any],
) -> List[Dict[str, Any]]:
    return [
        {
            "id": "CE-01_TYPE2_CLASSICAL_BYPASS",
            "target_claim": "V2(T, s) = 1 => V1(x_T, t, s) = 1 for off-chain Type 1 complementary governance",
            "status": "FALSIFIED_BY_COUNTEREXAMPLE",
            "witness": scenarios[0]["outcomes"]["B"],
            "exhaustive_count": state_enum["B"]["init_correspondence_violations"],
            "explanation": "Under Q (broken secp256k1), unmodified Bitcoin Type 2 accepts classical-only spends with V1=0.",
        },
        {
            "id": "CE-02_UNILATERAL_STRAND_B_DECOUPLING",
            "target_claim": "Neither strand alone can produce unauthorized settlement when Strand A is off-chain",
            "status": "FALSIFIED_BY_COUNTEREXAMPLE",
            "witness": scenarios[2]["outcomes"]["B"],
            "explanation": "If Type 2 checks only Strand B (or classical threshold) without Strand A PQ witness, rogue Strand B settles without L_A.",
        },
        {
            "id": "CE-03_TRANSITIVE_ROOT_COLLAPSE",
            "target_claim": "Nominal disjointness R_A ∩ R_B = empty implies additive/independent compromise resistance",
            "status": "FALSIFIED_BY_COUNTEREXAMPLE",
            "witness": root_enum["sample_collapse_witness_2of2"],
            "scenario_witness": scenarios[3]["outcomes"]["C1"],
            "explanation": "Shared transitive infrastructure (HSM vendor firmware, recovery admin, CA) collapses cut from min_a + min_b down to 1.",
        },
        {
            "id": "CE-04_WITHHOLDING_LIVENESS_FAILURE",
            "target_claim": "g(b) + P < q <= n - f suffices for safety and availability under Byzantine lanes",
            "status": "FALSIFIED_BY_COUNTEREXAMPLE",
            "witness": quorum_enum["minimal_withholding_counterexample"],
            "scenario_witness": scenarios[11]["outcomes"]["n5_q3_gP2_f1"],
            "explanation": "When g(b)+P compromised lanes also withhold alongside f benign outages, n=5, q=3 deadlocks; 2(g+P)+f < n is required.",
        },
        {
            "id": "CE-05_HONEST_INTERSECTION_FAILURE",
            "target_claim": "g(b) + P < q <= n - f guarantees honest intersection between two quorums",
            "status": "FALSIFIED_BY_COUNTEREXAMPLE",
            "witness": quorum_enum["minimal_intersection_counterexample"],
            "explanation": "Honest intersection under Byzantine withholding requires 3(g+P)+2f < n (and 2q > n+g+P).",
        },
        {
            "id": "CE-06_POST_AUTH_STATELESS_REVOCATION_BYPASS",
            "target_claim": "Transaction-time revocation ~R(x,t,s) prevents settlement of pre-authorized transactions",
            "status": "FALSIFIED_BY_COUNTEREXAMPLE",
            "witness": scenarios[7]["outcomes"]["C1_stateless"],
            "exhaustive_count": state_enum["C1"]["settle_correspondence_violations"],
            "explanation": "Even with conjunctive PQ signatures (C1), stateless Type 2 accepts pre-signed transactions after institutional revocation.",
        },
        {
            "id": "CE-07_STRICT_WATERMARK_CONCURRENCY_DEADLOCK",
            "target_claim": "Watermark monotonicity w_{t+1} > w_t tied to external block height allows normal execution",
            "status": "FALSIFIED_BY_COUNTEREXAMPLE",
            "witness": scenarios[10]["outcomes"]["strict_external"],
            "explanation": "Strict w_{t+1} > w_t blocks a second legitimate transaction within the same block; requires lexicographic (w_ext, nu).",
        },
        {
            "id": "CE-08_CONSERVATION_WITHOUT_AUTHORIZATION",
            "target_claim": "Asset conservation Y_t + Z_t + e_t = Y_0 + G_t certifies authorization integrity",
            "status": "FALSIFIED_BY_COUNTEREXAMPLE",
            "witness": scenarios[0]["outcomes"]["B"],
            "explanation": "An unauthorized classical-break exit Z_t satisfies conservation identically; reconciliation against L_A is required to detect theft.",
        },
        {
            "id": "CE-09_REORG_SIBLING_SUM_OVERSTATEMENT",
            "target_claim": "Cumulative exits/fees remain valid across reorgs without LCA rewind",
            "status": "FALSIFIED_BY_COUNTEREXAMPLE",
            "witness": scenarios[9]["outcomes"]["naive_no_rewind"],
            "explanation": "Retaining sibling exits across a chain reorganization violates Y_t + Z_t + e_t = Y_0 + G_t.",
        },
        {
            "id": "CE-10_CROSS_EPOCH_ACCUMULATION",
            "target_claim": "Threshold q per committee suffices across rotating epochs without epoch binding",
            "status": "FALSIFIED_BY_COUNTEREXAMPLE",
            "witness": scenarios[12]["outcomes"],
            "explanation": "Without epoch-bound verification, shares from epoch 1 and epoch 2 combine to reach threshold q.",
        },
        {
            "id": "CE-11_PARTIAL_SIGHASH_INTENT_SUBSTITUTION",
            "target_claim": "Partial intent commitments / ANYONECANPAY bind transaction semantics",
            "status": "FALSIFIED_BY_COUNTEREXAMPLE",
            "witness": scenarios[5]["outcomes"]["B"],
            "explanation": "Permits appending unauthorized outputs/fees unless total canonical SIGHASH_ALL intent is enforced.",
        },
        {
            "id": "CE-12_P2TR_NUMS_KEYPATH_Q_BYPASS",
            "target_claim": "Taproot script-tree PQ/hash conditions are unavoidable under Q via NUMS internal key",
            "status": "FALSIFIED_BY_COUNTEREXAMPLE",
            "witness": scenarios[14]["outcomes"]["B_taproot_bypass"],
            "explanation": "Under Q, Shor recovers discrete log of any Taproot internal key (including NUMS), bypassing script leaves via key-path (motivating BIP-360 P2MR).",
        },
    ]


def build_phase17b_corrective_defects(scenarios: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    by_id = {s["scenario_id"]: s["outcomes"] for s in scenarios}
    return [
        {
            "id": "CE-B01_MULTI_INPUT_PRIMARY_ONLY",
            "finding": "Finding 1: Primary-UTXO-only verification in Type 2 verifier",
            "adjudication": "CONFIRMED_AND_CORRECTED",
            "pre_fix_counterexample": "(True, 'accepted_c1_conjunctive_pq') on 2-input tx without input 1 witness",
            "post_fix_witness": by_id["S16_multi_input_enforcement"],
            "smt_checks": ["multi_input_primary_only_bypass", "multi_input_all_checked_blocks"],
        },
        {
            "id": "CE-B02_UNAUTHENTICATED_CLAIMED_WATERMARK",
            "finding": "Finding 2: Unauthenticated tx.claimed_watermark trusted over signed intent watermark",
            "adjudication": "CONFIRMED_AND_CORRECTED",
            "pre_fix_counterexample": "(True, 'accepted_c2_stateful_pq') with stale signed intent + spoofed wrapper",
            "post_fix_witness": by_id["S17_authenticated_stateful_watermark_and_recovery"],
            "smt_checks": ["unauthenticated_watermark_bypass", "authenticated_watermark_blocks"],
        },
        {
            "id": "CE-B03_CALLER_CONTROLLED_TRIGGER_BLOCK",
            "finding": "Finding 3: Caller-controlled tx.trigger_block bypassing two-stage vault state",
            "adjudication": "CONFIRMED_AND_CORRECTED",
            "pre_fix_counterexample": "(True, 'accepted_c2_vault_finalized') on armed vault with caller trigger_block=0",
            "post_fix_witness": by_id["S18_stateful_two_stage_vault_lifecycle"],
            "smt_checks": ["caller_trigger_bypass", "stateful_trigger_blocks"],
        },
        {
            "id": "CE-B04_WOTS_KEY_REUSE_UNENFORCED",
            "finding": "Finding 4: Unenforced WOTS single-use consumption across multiple digests",
            "adjudication": "CONFIRMED_AND_CORRECTED",
            "pre_fix_counterexample": "Same WotsKeypair signed two+ digests (true); forged valid sig without secret_seed",
            "post_fix_witness": by_id["S19_wots_ots_consumption_and_two_sig_forgery"],
            "smt_checks": [],
        },
        {
            "id": "CE-B05_VACUOUS_VAULT_CLAWBACK_HYPOTHESES",
            "finding": "Finding 5: Unconditional noClawbackBefore in vault_clawback_restores_settlement_correspondence",
            "adjudication": "CONFIRMED_AND_CORRECTED",
            "pre_fix_counterexample": "noClawbackBefore at t_c=0 derived False whenever t_trig + delta > 0",
            "post_fix_witness": {
                "lean": [
                    "Phase17.vault_clawback_restores_settlement_correspondence",
                    "Phase17.vault_clawback_hypotheses_satisfiable",
                    "Phase17.vault_late_revocation_unprotected",
                ],
                "smt": ["vault_clawback_hypotheses_satisfiable", "vault_late_revocation_sat"],
            },
            "smt_checks": ["vault_clawback_hypotheses_satisfiable", "vault_late_revocation_sat"],
        },
        {
            "id": "CE-B06_CIRCULAR_INITIATION_PROVENANCE",
            "finding": "Finding 6: Combined pqUnforgeable directly assumed V1Pred without per-strand/slot derivation",
            "adjudication": "CONFIRMED_AND_CORRECTED",
            "pre_fix_counterexample": "Combined pqUnforgeable directly yielded V1Pred without proving t_a=t_b alignment",
            "post_fix_witness": {
                "lean": [
                    "Phase17.complementary_initiation_soundness",
                    "Phase17.complementary_initiation_soundness_satisfiable",
                    "Phase17.strand_desync_without_common_context_refutation",
                ],
                "smt": ["strand_desync_without_alignment"],
            },
            "smt_checks": ["strand_desync_without_alignment"],
        },
        {
            "id": "CE-B07_OMITTED_CLASSICAL_HYBRID_CHECK",
            "finding": "Finding 7: C1/C2 docstring claimed Classical AND PQ while skipping classical Schnorr check",
            "adjudication": "CONFIRMED_AND_CORRECTED",
            "pre_fix_counterexample": "(True, 'accepted_c1_conjunctive_pq') with classical_sigs=()",
            "post_fix_witness": by_id["S20_hybrid_classical_enforced_and_canonical_fields"]["omitted_classical_hybrid"],
            "smt_checks": [],
        },
        {
            "id": "CE-B08_INCOMPLETE_TX_FIELDS_AND_CR_WORDING",
            "finding": "Finding 8: tx_body_digest32 omitted tx_version/nSequence/prevouts and docs conflated injection with SHA-256 CR",
            "adjudication": "CONFIRMED_AND_CORRECTED",
            "pre_fix_counterexample": "Mutated tx_version accepted when outputs/inputs matched; prose conflated SHA-256 digest with bijection",
            "post_fix_witness": by_id["S20_hybrid_classical_enforced_and_canonical_fields"]["mutated_tx_version"],
            "smt_checks": [],
        },
        {
            "id": "CE-B09_RECOVERY_DEST_ROTATION_AND_INFLOW",
            "finding": "Finding 9: Unconstrained recovery_dest, single-lane epoch bump deadlock, and missing mixed-input G_t",
            "adjudication": "CONFIRMED_AND_CORRECTED",
            "pre_fix_counterexample": "(True, 'accepted_c2_vault_recovery') to arbitrary dest; bump_epoch=True left n-1 lanes on old epoch",
            "post_fix_witness": {
                "recovery_dest": by_id["S17_authenticated_stateful_watermark_and_recovery"]["unpinned_recovery_dest"],
                "epoch_rotation_liveness": by_id["S07_stale_authorization_and_replay"]["epoch2_liveness_preserved"],
                "reorg_vault": by_id["S18_stateful_two_stage_vault_lifecycle"]["orphaned_by_reorg"],
                "mixed_input_conservation": by_id["S20_hybrid_classical_enforced_and_canonical_fields"]["mixed_input_conservation"],
            },
            "smt_checks": ["unconstrained_recovery_dest_bypass", "pinned_recovery_dest_blocks"],
        },
        {
            "id": "CE-B10_DOCUMENTATION_SCOPE_QUALIFICATION",
            "finding": "Finding 10: Consolidated qualification separating arithmetic lemmas, conditional composition, reference verifier, and Bitcoin consensus",
            "adjudication": "CONFIRMED_AND_CORRECTED",
            "pre_fix_counterexample": "Documentation prose omitted non-vacuity caveats, SHA-256 CR assumption, and hybrid classical gap",
            "post_fix_witness": "PHASE17B_CORRECTIVE_AUDIT.md and updated Phase 17 manuscripts",
            "smt_checks": [],
        },
    ]


def build_claim_manifest() -> List[Dict[str, Any]]:
    return [
        {
            "claim_id": "P17-THM-01",
            "title": "Conditional Complementary Initiation-Time Correspondence (Per-Strand Provenance + Slot Alignment)",
            "classification": "Formally machine-verified",
            "lean_declarations": [
                "Phase17.complementary_initiation_soundness",
                "Phase17.complementary_initiation_soundness_satisfiable",
                "Phase17.strand_desync_without_common_context_refutation",
            ],
            "smt_checks": [
                "conjunctive_soundness_blocked",
                "strand_desync_without_alignment",
            ],
            "scope": "Conditional composition: unavoidable conjunctive Type 2 + separate Strand A/B PQ unforgeability + independent slot/epoch alignment => prior V1(t_a).",
        },
        {
            "claim_id": "P17-THM-02",
            "title": "Classical-Route Bypass Impossibility under Q",
            "classification": "Formally machine-verified",
            "lean_declarations": ["Phase17.classical_route_bypass_refutes_correspondence"],
            "smt_checks": ["classical_bypass_counterexample"],
            "scope": "Any governed UTXO retaining a classical-only spending path (P2PK, P2PKH, P2WPKH, P2TR key-path) fails V2 => V1 under Q.",
        },
        {
            "claim_id": "P17-THM-03",
            "title": "Symmetric Non-Unilateralism & Unilateral Decoupling Refutation",
            "classification": "Formally machine-verified",
            "lean_declarations": [
                "Phase17.symmetric_non_unilateralism",
                "Phase17.unilateral_strand_decoupling_refutation",
                "Phase17.domain_separation_prevents_cross_strand_replay",
            ],
            "smt_checks": [],
            "scope": "Both strands must supply domain-separated unavoidable witnesses at Type 2; off-chain Strand A fails against Strand-B-only Type 2.",
        },
        {
            "claim_id": "P17-THM-04",
            "title": "Stateless Revocation Separation & Delayed Vault Clawback Restoration (Non-Vacuous)",
            "classification": "Formally machine-verified",
            "lean_declarations": [
                "Phase17.stateless_post_revocation_separation",
                "Phase17.vault_clawback_restores_settlement_correspondence",
                "Phase17.vault_clawback_hypotheses_satisfiable",
                "Phase17.vault_late_revocation_unprotected",
            ],
            "smt_checks": [
                "stateless_post_revocation_bypass",
                "vault_clawback_prevents_revoked_settlement",
                "vault_clawback_hypotheses_satisfiable",
                "vault_late_revocation_sat",
            ],
            "scope": "Stateless Type 2 cannot enforce post-authorization revocation; CSV delay + responsive PQ clawback restores pre-delay non-revocation only.",
        },
        {
            "claim_id": "P17-THM-05",
            "title": "Canonical Intent Bijection Requirement",
            "classification": "Formally machine-verified",
            "lean_declarations": ["Phase17.canonical_intent_ambiguity_refutation"],
            "smt_checks": [],
            "scope": "Non-injective intent projection (e.g., ANYONECANPAY/partial outputs) enables unauthorized transaction substitution.",
        },
        {
            "claim_id": "P17-THM-06",
            "title": "Nominal Root Disjointness Insufficiency & Closure-Disjoint Additivity",
            "classification": "Formally machine-verified",
            "lean_declarations": [
                "Phase17.nominal_disjointness_insufficient_on_closure",
                "Phase17.filter_partition_eq",
                "Phase17.disjoint_closure_additive_cut",
            ],
            "smt_checks": [
                "transitive_shared_root_collapse",
                "disjoint_closure_blocks_single_root",
            ],
            "scope": "R_A ∩ R_B = empty on declared labels collapses to cost 1 under shared transitive roots; closure disjointness preserves additive hitting cuts.",
        },
        {
            "claim_id": "P17-THM-07",
            "title": "Exact Threshold Feasibility Across Benign, Withholding, Intersection & Epoch Regimes",
            "classification": "Formally machine-verified",
            "lean_declarations": [
                "Phase17.quorum_nominal_feasibility_iff",
                "Phase17.quorum_withholding_feasibility_iff",
                "Phase17.quorum_withholding_counterexample",
                "Phase17.quorum_honest_intersection_benign_iff",
                "Phase17.quorum_honest_intersection_byzantine_iff",
                "Phase17.cross_epoch_accumulation_split_horizon",
                "Phase17.epoch_separation_prevents_accumulation",
            ],
            "smt_checks": [
                "quorum_nominal_passes_withholding_fails",
                "quorum_byzantine_intersection_exact",
                "cross_epoch_accumulation_unseparated",
                "epoch_separation_blocks_accumulation",
            ],
            "scope": "Complete iff bounds for static/single-epoch regimes; multi-epoch maintenance bounds (4d+8, 6d+8) referenced from Phase 16B.",
        },
        {
            "claim_id": "P17-THM-08",
            "title": "Branch-Local Asset Conservation & Accounting-Authorization Orthogonality",
            "classification": "Formally machine-verified",
            "lean_declarations": [
                "Phase17.branch_conservation_step",
                "Phase17.reorg_sibling_sum_overstatement",
                "Phase17.conservation_without_authorization",
            ],
            "smt_checks": ["conservation_without_authorization_sat"],
            "scope": "Y_t + Z_t + e_t = Y_0 + G_t holds along each branch prefix via LCA rewind, even for unauthorized classical-theft spends.",
        },
        {
            "claim_id": "P17-THM-09",
            "title": "Residual Containment Boundary & Vacuous Consistency Guard",
            "classification": "Formally machine-verified",
            "lean_declarations": [
                "Phase17.residual_containment_iff",
                "Phase17.vacuous_empty_history_trap",
            ],
            "smt_checks": [],
            "scope": "Singleton containment min_j rho_Q({j}) > b holds iff rhoEmpty <= b and all unauthorized probes exceed b.",
        },
        {
            "claim_id": "P17-THM-10",
            "title": "Strict Watermark Deadlock vs Lexicographic Watermark Pair",
            "classification": "Formally machine-verified",
            "lean_declarations": [
                "Phase17.strict_same_block_watermark_deadlock",
                "Phase17.lexicographic_watermark_allows_concurrency",
                "Phase17.lexicographic_watermark_rejects_replay",
                "Phase17.lexicographic_watermark_strict_transitive",
            ],
            "smt_checks": [
                "strict_same_block_watermark_deadlock",
                "lexicographic_same_block_concurrency",
            ],
            "scope": "Replaces naive w_{t+1} > w_t with composite lexicographic (w_ext, nu) preserving concurrency and replay rejection.",
        },
        {
            "claim_id": "P17-EXP-REGTEST",
            "title": "Bitcoin Core 30.2.0 Consensus Bypass, Taproot Key-Path, Static Hash-Lock, CSV Reorg & Multi-Input All-Inputs Verification",
            "classification": "Experimentally demonstrated",
            "lean_declarations": [],
            "smt_checks": [],
            "scope": "Isolated Regtest node observations (R1-R5) with synthetic keys; demonstrates current Bitcoin consensus enforcement boundaries.",
        },
        {
            "claim_id": "P17B-CORR",
            "title": "Phase 17B Reference Verifier & Formal Audit Corrections (All-Input, Authenticated Watermark, Two-Stage Vault, OTS, Hybrid)",
            "classification": "Formally machine-verified",
            "lean_declarations": [
                "Phase17.complementary_initiation_soundness_satisfiable",
                "Phase17.strand_desync_without_common_context_refutation",
                "Phase17.vault_clawback_hypotheses_satisfiable",
                "Phase17.vault_late_revocation_unprotected",
            ],
            "smt_checks": [
                "multi_input_primary_only_bypass",
                "multi_input_all_checked_blocks",
                "unauthenticated_watermark_bypass",
                "authenticated_watermark_blocks",
                "caller_trigger_bypass",
                "stateful_trigger_blocks",
                "unconstrained_recovery_dest_bypass",
                "pinned_recovery_dest_blocks",
            ],
            "scope": "Reference Python verifier (not deployed Bitcoin consensus) + Z3 QF_LIA + Lean 4.19.0 non-vacuity and alignment proofs.",
        },
        {
            "claim_id": "P17B-HARDEN",
            "title": "Phase 17B Release Candidate Hardening (Malformation Guards, Policy Transitions, Anchored Watermarks, WOTS WAL, Governed Recovery)",
            "classification": "Formally machine-verified",
            "lean_declarations": [
                "Phase17.complete_history_governance_with_recovery",
                "Phase17.recovery_single_admin_cut_collapse",
                "Phase17.policy_collapse_without_heterogeneous_check",
            ],
            "smt_checks": [
                "recovery_governed_history_sound",
                "recovery_single_admin_cut_collapse",
                "heterogeneous_policy_collapse_bypass",
                "authenticated_policy_transition_blocks",
                "future_unanchored_watermark_bypass",
                "anchored_watermark_blocks",
            ],
            "scope": (
                "Malformed tx/policy rejection, non-downgrade multi-input policy transitions, external chain watermark "
                "anchoring, software-level WOTS WAL commit-before-sign & forward-sync handling, and V1_normal or V1_recovery "
                "complete-history union; hardware NV-counter persistence and Bitcoin consensus enforcement remain outside."
            ),
        },
        {
            "claim_id": "P17-OPEN-OP",
            "title": "Physical Root Independence, Hardware Attestation & Bitcoin Mainnet Soft-Fork Consensus",
            "classification": "Unresolved research obligation",
            "lean_declarations": [],
            "smt_checks": [],
            "scope": "CSTDAF E/P/I/O real-world deployment evidence, hardware WOTS NV-counter persistence against physical rollback, and mainnet BIP-360/SHRINCS/BIP-361 activation remain unestablished.",
        },
    ]


def run_all(out_dir: Path) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    scenario_objs = run_all_scenarios()
    scenarios = [s.to_dict() for s in scenario_objs]
    root_enum = enumerate_root_dependency_closures()
    quorum_enum = enumerate_quorum_regimes(max_n=10)
    state_enum = enumerate_bounded_state_histories()
    cohort_check = cross_check_exposure_cohorts()
    counterexamples = build_counterexamples(scenarios, root_enum, quorum_enum, state_enum)
    p17b_defects = build_phase17b_corrective_defects(scenarios)
    manifest = build_claim_manifest()

    results_payload = {
        "phase": "17B",
        "disclaimer": (
            "Conditional mathematical, formal, and synthetic experimental results under "
            "explicit adversarial models; neither quantum-timeline estimate nor production assurance. "
            "Reference C1/C2 verifiers are executable research models, not deployed Bitcoin consensus rules."
        ),
        "scenario_count": len(scenarios),
        "scenarios": scenarios,
        "cohort_exposure_and_conservation": cohort_check,
    }
    enum_payload = {
        "phase": "17B",
        "root_dependency_closures": root_enum,
        "quorum_regimes": quorum_enum,
        "bounded_4step_state_histories": state_enum,
    }
    ce_payload = {
        "phase": "17B",
        "count": len(counterexamples),
        "counterexamples": counterexamples,
        "phase17b_corrective_defects_count": len(p17b_defects),
        "phase17b_corrective_defects": p17b_defects,
    }
    manifest_payload = {
        "phase": "17B",
        "lean_declaration_count": 34,
        "smt_check_count": 30,
        "claims": manifest,
    }

    (out_dir / "RESULTS.json").write_text(canonical_dumps(results_payload), encoding="utf-8")
    (out_dir / "EXHAUSTIVE_ENUMERATION.json").write_text(canonical_dumps(enum_payload), encoding="utf-8")
    (out_dir / "COUNTEREXAMPLES.json").write_text(canonical_dumps(ce_payload), encoding="utf-8")
    (out_dir / "CLAIM_MANIFEST.json").write_text(canonical_dumps(manifest_payload), encoding="utf-8")

    digests = {
        name: hashlib.sha256((out_dir / name).read_bytes()).hexdigest()
        for name in ("RESULTS.json", "EXHAUSTIVE_ENUMERATION.json", "COUNTEREXAMPLES.json", "CLAIM_MANIFEST.json")
    }
    print(f"Generated Phase 17 ledgers in {out_dir}: {digests}")
    return digests


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    run_all(args.out)
