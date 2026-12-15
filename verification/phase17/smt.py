"""Phase 17C scoped static QF_LIA checks and reproducible execution receipts."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

EXPECTED: dict[str, str] = {
    "conjunctive_soundness_blocked": "unsat",
    "classical_bypass_counterexample": "sat",
    "transitive_shared_root_collapse": "sat",
    "disjoint_closure_blocks_single_root": "unsat",
    "quorum_nominal_passes_withholding_fails": "sat",
    "quorum_byzantine_intersection_exact": "unsat",
    "cross_epoch_accumulation_unseparated": "sat",
    "epoch_separation_blocks_accumulation": "unsat",
    "strict_same_block_watermark_deadlock": "unsat",
    "lexicographic_same_block_concurrency": "sat",
    "stateless_post_revocation_bypass": "sat",
    "vault_clawback_prevents_revoked_settlement": "unsat",
    "conservation_without_authorization_sat": "sat",
    "vault_clawback_hypotheses_satisfiable": "sat",
    "vault_late_revocation_sat": "sat",
    "multi_input_primary_only_bypass": "sat",
    "multi_input_all_checked_blocks": "unsat",
    "unauthenticated_watermark_bypass": "sat",
    "authenticated_watermark_blocks": "unsat",
    "caller_trigger_bypass": "sat",
    "stateful_trigger_blocks": "unsat",
    "unconstrained_recovery_dest_bypass": "sat",
    "pinned_recovery_dest_blocks": "unsat",
    "strand_desync_without_alignment": "sat",
    "recovery_governed_history_sound": "unsat",
    "recovery_single_admin_cut_collapse": "sat",
    "heterogeneous_policy_collapse_bypass": "sat",
    "authenticated_policy_transition_blocks": "unsat",
    "future_unanchored_watermark_bypass": "sat",
    "anchored_watermark_blocks": "unsat",
    "quorum_byzantine_constructive_sufficiency": "unsat",
    "quorum_byzantine_regime_nonvacuous": "sat",
    "strand_common_slot_blocks_desync": "unsat",
    "strand_common_slot_nonvacuous": "sat",
    "recovery_combined_cut_lower_bound": "unsat",
    "normal_route_four_root_lower_bound": "unsat",
    "normal_route_four_root_witness": "sat",
    "anchored_watermark_nonvacuous": "sat",
    "conjunctive_soundness_nonvacuous": "sat",
    "disjoint_closure_two_root_witness": "sat",
    "epoch_separation_nonvacuous": "sat",
    "strict_watermark_progress_nonvacuous": "sat",
    "all_inputs_nonvacuous": "sat",
    "authenticated_watermark_nonvacuous": "sat",
    "stateful_trigger_nonvacuous": "sat",
    "pinned_recovery_nonvacuous": "sat",
    "governed_recovery_nonvacuous": "sat",
    "policy_transition_nonvacuous": "sat"
}

# Each obligation is independently scoped; baseline identifiers/order are retained.
OBLIGATIONS = {
    "conjunctive_soundness_blocked": [
        [
            "(declare-const V1_init Bool)",
            "(declare-const V2_accept Bool)",
            "(declare-const conj_enforced Bool)",
            "(declare-const sigA_valid Bool)",
            "(declare-const sigB_valid Bool)"
        ],
        [
            "conj_enforced",
            "(=> (and conj_enforced V2_accept) (and sigA_valid sigB_valid))",
            "(=> (and sigA_valid sigB_valid) V1_init)",
            "V2_accept",
            "(not V1_init)"
        ]
    ],
    "classical_bypass_counterexample": [
        [
            "(declare-const V1_init Bool)",
            "(declare-const V2_accept Bool)",
            "(declare-const classical_route_open Bool)",
            "(declare-const Q_broken Bool)"
        ],
        [
            "classical_route_open",
            "Q_broken",
            "(=> (and classical_route_open Q_broken) V2_accept)",
            "V2_accept",
            "(not V1_init)"
        ]
    ],
    "transitive_shared_root_collapse": [
        [
            "(declare-const nominal_disjoint Bool)",
            "(declare-const hit_A Bool)",
            "(declare-const hit_B Bool)",
            "(declare-const comp_rA Bool)",
            "(declare-const comp_rB Bool)",
            "(declare-const comp_shared_infra Bool)",
            "(declare-const cost Int)",
            "(declare-const budget Int)",
            "(declare-const A_direct_rA Bool)",
            "(declare-const A_direct_rB Bool)",
            "(declare-const B_direct_rA Bool)",
            "(declare-const B_direct_rB Bool)",
            "(declare-const A_shared Bool)",
            "(declare-const B_shared Bool)"
        ],
        [
            "A_direct_rA",
            "(not A_direct_rB)",
            "(not B_direct_rA)",
            "B_direct_rB",
            "A_shared",
            "B_shared",
            "(= nominal_disjoint (not (or (and A_direct_rA B_direct_rA) (and A_direct_rB B_direct_rB))))",
            "nominal_disjoint",
            "(= hit_A (or (and A_direct_rA comp_rA) (and A_direct_rB comp_rB) (and A_shared comp_shared_infra)))",
            "(= hit_B (or (and B_direct_rA comp_rA) (and B_direct_rB comp_rB) (and B_shared comp_shared_infra)))",
            "(= cost (+ (ite comp_rA 1 0) (ite comp_rB 1 0) (ite comp_shared_infra 1 0)))",
            "(= budget 1)",
            "hit_A",
            "hit_B",
            "(<= cost budget)"
        ]
    ],
    "disjoint_closure_blocks_single_root": [
        [
            "(declare-const hit_A Bool)",
            "(declare-const hit_B Bool)",
            "(declare-const comp_rA Bool)",
            "(declare-const comp_rB Bool)",
            "(declare-const cost Int)",
            "(declare-const budget Int)"
        ],
        [
            "(= hit_A comp_rA)",
            "(= hit_B comp_rB)",
            "(= cost (+ (ite comp_rA 1 0) (ite comp_rB 1 0)))",
            "(= budget 1)",
            "hit_A",
            "hit_B",
            "(<= cost budget)"
        ]
    ],
    "quorum_nominal_passes_withholding_fails": [
        [
            "(declare-const n Int)",
            "(declare-const q Int)",
            "(declare-const g Int)",
            "(declare-const P Int)",
            "(declare-const f Int)"
        ],
        [
            "(>= n 1)",
            "(>= g 0)",
            "(>= P 0)",
            "(>= f 0)",
            "(< (+ g P) q)",
            "(<= (+ q f) n)",
            "(> (+ q g P f) n)"
        ]
    ],
    "quorum_byzantine_intersection_exact": [
        [
            "(declare-const n Int)",
            "(declare-const q Int)",
            "(declare-const g Int)",
            "(declare-const P Int)",
            "(declare-const f Int)"
        ],
        [
            "(>= n 1)",
            "(>= g 0)",
            "(>= P 0)",
            "(>= f 0)",
            "(< (+ g P) q)",
            "(<= (+ q g P f) n)",
            "(< (+ n g P) (* 2 q))",
            "(>= (+ (* 3 (+ g P)) (* 2 f)) n)"
        ]
    ],
    "cross_epoch_accumulation_unseparated": [
        [
            "(declare-const qe Int)",
            "(declare-const s1 Int)",
            "(declare-const s2 Int)"
        ],
        [
            "(>= qe 2)",
            "(>= s1 0)",
            "(>= s2 0)",
            "(< s1 qe)",
            "(< s2 qe)",
            "(>= (+ s1 s2) qe)"
        ]
    ],
    "epoch_separation_blocks_accumulation": [
        [
            "(declare-const qe Int)",
            "(declare-const s1 Int)",
            "(declare-const s2 Int)"
        ],
        [
            "(>= qe 2)",
            "(>= s1 0)",
            "(>= s2 0)",
            "(< s1 qe)",
            "(< s2 qe)",
            "(or (>= s1 qe) (>= s2 qe))"
        ]
    ],
    "strict_same_block_watermark_deadlock": [
        [
            "(declare-const w1 Int)",
            "(declare-const w2 Int)"
        ],
        [
            "(= w1 w2)",
            "(> w2 w1)"
        ]
    ],
    "lexicographic_same_block_concurrency": [
        [
            "(declare-const w1 Int)",
            "(declare-const w2 Int)",
            "(declare-const nu1 Int)",
            "(declare-const nu2 Int)"
        ],
        [
            "(= w1 w2)",
            "(or (> w2 w1) (and (= w1 w2) (> nu2 nu1)))"
        ]
    ],
    "stateless_post_revocation_bypass": [
        [
            "(declare-const t_a Int)",
            "(declare-const t_r Int)",
            "(declare-const t_s Int)",
            "(declare-const v1_auth_at_ta Bool)",
            "(declare-const revoked_at_ts Bool)",
            "(declare-const stateless_v2_accept Bool)"
        ],
        [
            "(<= 0 t_a)",
            "(< t_a t_r)",
            "(<= t_r t_s)",
            "v1_auth_at_ta",
            "(= revoked_at_ts (<= t_r t_s))",
            "(= stateless_v2_accept v1_auth_at_ta)",
            "stateless_v2_accept",
            "revoked_at_ts"
        ]
    ],
    "vault_clawback_prevents_revoked_settlement": [
        [
            "(declare-const t_r Int)",
            "(declare-const t_s Int)",
            "(declare-const t_trig Int)",
            "(declare-const delta Int)",
            "(declare-const t_claw Int)",
            "(declare-const revoked_at_ts Bool)",
            "(declare-const vault_accept Bool)",
            "(declare-const clawback_occurred Bool)",
            "(declare-const revoked_before_delay Bool)",
            "(declare-const revocation_occurs Bool)",
            "(declare-const triggered Bool)",
            "(declare-const normal_witness Bool)"
        ],
        [
            "(>= t_trig 0)",
            "(>= delta 1)",
            "(>= t_s t_trig)",
            "(=> revocation_occurs (>= t_r t_trig))",
            "(= revoked_at_ts (and revocation_occurs (<= t_r t_s)))",
            "(= revoked_before_delay (and revocation_occurs (< t_r (+ t_trig delta))))",
            "(=> clawback_occurred (>= t_claw t_trig))",
            "(=> revoked_before_delay (and clawback_occurred (<= t_r t_claw) (< t_claw (+ t_trig delta))))",
            "(= vault_accept (and triggered normal_witness (<= (+ t_trig delta) t_s) (or (not clawback_occurred) (> t_claw t_s))))",
            "vault_accept",
            "revoked_before_delay"
        ]
    ],
    "conservation_without_authorization_sat": [
        [
            "(declare-const Y0 Int)",
            "(declare-const G_t Int)",
            "(declare-const Y_t Int)",
            "(declare-const Z_t Int)",
            "(declare-const e_t Int)",
            "(declare-const authorized Bool)"
        ],
        [
            "(= Y0 100)",
            "(= G_t 0)",
            "(>= Y_t 0)",
            "(>= Z_t 0)",
            "(>= e_t 0)",
            "(= (+ Y_t Z_t e_t) (+ Y0 G_t))",
            "(> Z_t 0)",
            "(not authorized)"
        ]
    ],
    "vault_clawback_hypotheses_satisfiable": [
        [
            "(declare-const t_r Int)",
            "(declare-const t_s Int)",
            "(declare-const t_trig Int)",
            "(declare-const delta Int)",
            "(declare-const t_claw Int)",
            "(declare-const revoked_at_ts Bool)",
            "(declare-const vault_accept Bool)",
            "(declare-const clawback_occurred Bool)",
            "(declare-const revoked_before_delay Bool)",
            "(declare-const revocation_occurs Bool)",
            "(declare-const triggered Bool)",
            "(declare-const normal_witness Bool)"
        ],
        [
            "(>= t_trig 0)",
            "(>= delta 1)",
            "(>= t_s t_trig)",
            "(=> revocation_occurs (>= t_r t_trig))",
            "(= revoked_at_ts (and revocation_occurs (<= t_r t_s)))",
            "(= revoked_before_delay (and revocation_occurs (< t_r (+ t_trig delta))))",
            "(=> clawback_occurred (>= t_claw t_trig))",
            "(=> revoked_before_delay (and clawback_occurred (<= t_r t_claw) (< t_claw (+ t_trig delta))))",
            "(= vault_accept (and triggered normal_witness (<= (+ t_trig delta) t_s) (or (not clawback_occurred) (> t_claw t_s))))",
            "triggered",
            "normal_witness",
            "(not revocation_occurs)",
            "(not clawback_occurred)",
            "vault_accept"
        ]
    ],
    "vault_late_revocation_sat": [
        [
            "(declare-const t_r Int)",
            "(declare-const t_s Int)",
            "(declare-const t_trig Int)",
            "(declare-const delta Int)",
            "(declare-const t_claw Int)",
            "(declare-const revoked_at_ts Bool)",
            "(declare-const vault_accept Bool)",
            "(declare-const clawback_occurred Bool)",
            "(declare-const revoked_before_delay Bool)",
            "(declare-const revocation_occurs Bool)",
            "(declare-const triggered Bool)",
            "(declare-const normal_witness Bool)"
        ],
        [
            "(>= t_trig 0)",
            "(>= delta 1)",
            "(>= t_s t_trig)",
            "(=> revocation_occurs (>= t_r t_trig))",
            "(= revoked_at_ts (and revocation_occurs (<= t_r t_s)))",
            "(= revoked_before_delay (and revocation_occurs (< t_r (+ t_trig delta))))",
            "(=> clawback_occurred (>= t_claw t_trig))",
            "(=> revoked_before_delay (and clawback_occurred (<= t_r t_claw) (< t_claw (+ t_trig delta))))",
            "(= vault_accept (and triggered normal_witness (<= (+ t_trig delta) t_s) (or (not clawback_occurred) (> t_claw t_s))))",
            "triggered",
            "normal_witness",
            "revocation_occurs",
            "(>= t_r (+ t_trig delta))",
            "(<= t_r t_s)",
            "vault_accept",
            "revoked_at_ts"
        ]
    ],
    "multi_input_primary_only_bypass": [
        [
            "(declare-const in0_valid Bool)",
            "(declare-const in1_valid Bool)",
            "(declare-const primary_only_accept Bool)"
        ],
        [
            "(= primary_only_accept in0_valid)",
            "in0_valid",
            "(not in1_valid)",
            "primary_only_accept",
            "(not (and in0_valid in1_valid))"
        ]
    ],
    "multi_input_all_checked_blocks": [
        [
            "(declare-const in0_valid Bool)",
            "(declare-const in1_valid Bool)",
            "(declare-const all_inputs_accept Bool)"
        ],
        [
            "(= all_inputs_accept (and in0_valid in1_valid))",
            "(not in1_valid)",
            "all_inputs_accept"
        ]
    ],
    "unauthenticated_watermark_bypass": [
        [
            "(declare-const chain_wm Int)",
            "(declare-const signed_wm Int)",
            "(declare-const unauth_wm Int)",
            "(declare-const unauth_wm_accept Bool)"
        ],
        [
            "(<= signed_wm chain_wm)",
            "(> unauth_wm chain_wm)",
            "(= unauth_wm_accept (> unauth_wm chain_wm))",
            "unauth_wm_accept"
        ]
    ],
    "authenticated_watermark_blocks": [
        [
            "(declare-const chain_wm Int)",
            "(declare-const signed_wm Int)",
            "(declare-const auth_wm_accept Bool)"
        ],
        [
            "(<= signed_wm chain_wm)",
            "(= auth_wm_accept (> signed_wm chain_wm))",
            "auth_wm_accept"
        ]
    ],
    "caller_trigger_bypass": [
        [
            "(declare-const t_s Int)",
            "(declare-const delta Int)",
            "(declare-const chain_triggered Bool)",
            "(declare-const caller_t_trig Int)",
            "(declare-const caller_trigger_accept Bool)"
        ],
        [
            "(not chain_triggered)",
            "(<= (+ caller_t_trig delta) t_s)",
            "(>= delta 1)",
            "(= caller_trigger_accept (<= (+ caller_t_trig delta) t_s))",
            "caller_trigger_accept"
        ]
    ],
    "stateful_trigger_blocks": [
        [
            "(declare-const t_s Int)",
            "(declare-const delta Int)",
            "(declare-const chain_triggered Bool)",
            "(declare-const chain_t_trig Int)",
            "(declare-const stateful_trigger_accept Bool)"
        ],
        [
            "(not chain_triggered)",
            "(= stateful_trigger_accept (and chain_triggered (<= (+ chain_t_trig delta) t_s)))",
            "stateful_trigger_accept"
        ]
    ],
    "unconstrained_recovery_dest_bypass": [
        [
            "(declare-const tx_dest Int)",
            "(declare-const pinned_dest Int)",
            "(declare-const open_recovery_accept Bool)"
        ],
        [
            "open_recovery_accept",
            "(not (= tx_dest pinned_dest))"
        ]
    ],
    "pinned_recovery_dest_blocks": [
        [
            "(declare-const tx_dest Int)",
            "(declare-const pinned_dest Int)",
            "(declare-const pinned_recovery_accept Bool)"
        ],
        [
            "(=> pinned_recovery_accept (= tx_dest pinned_dest))",
            "(not (= tx_dest pinned_dest))",
            "pinned_recovery_accept"
        ]
    ],
    "strand_desync_without_alignment": [
        [
            "(declare-const slotA Int)",
            "(declare-const slotB Int)",
            "(declare-const verifyA_ok Bool)",
            "(declare-const verifyB_ok Bool)",
            "(declare-const issuedA Bool)",
            "(declare-const issuedB Bool)",
            "(declare-const pair_accept Bool)",
            "(declare-const epochA Int)",
            "(declare-const epochB Int)",
            "(declare-const current_epoch Int)",
            "(declare-const settle_slot Int)"
        ],
        [
            "(>= current_epoch 1)",
            "(>= settle_slot 0)",
            "issuedA",
            "issuedB",
            "(= verifyA_ok (and issuedA (= epochA current_epoch) (<= 0 slotA) (<= slotA settle_slot)))",
            "(= verifyB_ok (and issuedB (= epochB current_epoch) (<= 0 slotB) (<= slotB settle_slot)))",
            "(= pair_accept (and verifyA_ok verifyB_ok))",
            "pair_accept",
            "(= slotA 0)",
            "(= slotB 1)",
            "(not (= slotA slotB))"
        ]
    ],
    "recovery_governed_history_sound": [
        [
            "(declare-const accept_total Bool)",
            "(declare-const accept_normal Bool)",
            "(declare-const accept_recover Bool)",
            "(declare-const v1_normal Bool)",
            "(declare-const v1_recovery Bool)",
            "(declare-const cold_dest_ok Bool)"
        ],
        [
            "(=> accept_total (or accept_normal accept_recover))",
            "(=> accept_normal v1_normal)",
            "(=> accept_recover (and v1_recovery cold_dest_ok))",
            "accept_total",
            "(not v1_normal)",
            "(not (and v1_recovery cold_dest_ok))"
        ]
    ],
    "recovery_single_admin_cut_collapse": [
        [
            "(declare-const cost Int)",
            "(declare-const budget Int)",
            "(declare-const compA1 Bool)",
            "(declare-const compA2 Bool)",
            "(declare-const compB1 Bool)",
            "(declare-const compB2 Bool)",
            "(declare-const compRecovery Bool)",
            "(declare-const normal_hit Bool)",
            "(declare-const recovery_hit Bool)"
        ],
        [
            "(= cost (+ (ite compA1 1 0) (ite compA2 1 0) (ite compB1 1 0) (ite compB2 1 0) (ite compRecovery 1 0)))",
            "(= normal_hit (and compA1 compA2 compB1 compB2))",
            "(= recovery_hit compRecovery)",
            "(= budget 1)",
            "(<= cost budget)",
            "(or normal_hit recovery_hit)",
            "(not normal_hit)"
        ]
    ],
    "heterogeneous_policy_collapse_bypass": [
        [
            "(declare-const in0_delay Int)",
            "(declare-const in1_delay Int)",
            "(declare-const out_delay Int)"
        ],
        [
            "(= in0_delay 0)",
            "(= in1_delay 6)",
            "(= out_delay in0_delay)",
            "(< out_delay in1_delay)"
        ]
    ],
    "authenticated_policy_transition_blocks": [
        [
            "(declare-const in0_delay Int)",
            "(declare-const in1_delay Int)",
            "(declare-const out_delay Int)",
            "(declare-const policy_checked Bool)"
        ],
        [
            "(= in0_delay 0)",
            "(= in1_delay 6)",
            "(=> policy_checked (and (>= out_delay in0_delay) (>= out_delay in1_delay)))",
            "policy_checked",
            "(< out_delay in1_delay)"
        ]
    ],
    "future_unanchored_watermark_bypass": [
        [
            "(declare-const chain_wm Int)",
            "(declare-const signed_wm Int)",
            "(declare-const chain_height Int)",
            "(declare-const future_wm_accept Bool)"
        ],
        [
            "(= chain_height 100)",
            "(= chain_wm 100)",
            "(> signed_wm chain_height)",
            "(= future_wm_accept (> signed_wm chain_wm))",
            "future_wm_accept"
        ]
    ],
    "anchored_watermark_blocks": [
        [
            "(declare-const chain_wm Int)",
            "(declare-const signed_wm Int)",
            "(declare-const chain_height Int)",
            "(declare-const anchored_wm_accept Bool)"
        ],
        [
            "(>= chain_height 0)",
            "(>= chain_wm 0)",
            "(<= chain_wm chain_height)",
            "(= anchored_wm_accept (and (> signed_wm chain_wm) (<= signed_wm chain_height)))",
            "(> signed_wm chain_height)",
            "anchored_wm_accept"
        ]
    ],
    "quorum_byzantine_constructive_sufficiency": [
        [
            "(declare-const n Int)",
            "(declare-const q Int)",
            "(declare-const g Int)",
            "(declare-const P Int)",
            "(declare-const f Int)"
        ],
        [
            "(>= n 1)",
            "(>= g 0)",
            "(>= P 0)",
            "(>= f 0)",
            "(< (+ (* 3 (+ g P)) (* 2 f)) n)",
            "(= q (- n (+ g P) f))",
            "(not (and (< (+ g P) q) (<= (+ q g P f) n) (< (+ n g P) (* 2 q))))"
        ]
    ],
    "quorum_byzantine_regime_nonvacuous": [
        [
            "(declare-const n Int)",
            "(declare-const q Int)",
            "(declare-const g Int)",
            "(declare-const P Int)",
            "(declare-const f Int)"
        ],
        [
            "(>= n 1)",
            "(>= g 0)",
            "(>= P 0)",
            "(>= f 0)",
            "(< (+ (* 3 (+ g P)) (* 2 f)) n)",
            "(= q (- n (+ g P) f))",
            "(< (+ g P) q)",
            "(<= (+ q g P f) n)",
            "(< (+ n g P) (* 2 q))",
            "(>= (+ g P) 1)",
            "(>= f 1)"
        ]
    ],
    "strand_common_slot_blocks_desync": [
        [
            "(declare-const slotA Int)",
            "(declare-const slotB Int)",
            "(declare-const verifyA_ok Bool)",
            "(declare-const verifyB_ok Bool)",
            "(declare-const issuedA Bool)",
            "(declare-const issuedB Bool)",
            "(declare-const pair_accept Bool)",
            "(declare-const epochA Int)",
            "(declare-const epochB Int)",
            "(declare-const current_epoch Int)",
            "(declare-const settle_slot Int)",
            "(declare-const intent_slot Int)"
        ],
        [
            "(>= current_epoch 1)",
            "(>= settle_slot 0)",
            "issuedA",
            "issuedB",
            "(= verifyA_ok (and issuedA (= epochA current_epoch) (<= 0 slotA) (<= slotA settle_slot)))",
            "(= verifyB_ok (and issuedB (= epochB current_epoch) (<= 0 slotB) (<= slotB settle_slot)))",
            "(= pair_accept (and verifyA_ok verifyB_ok (= slotA intent_slot) (= slotB intent_slot)))",
            "pair_accept",
            "(not (= slotA slotB))"
        ]
    ],
    "strand_common_slot_nonvacuous": [
        [
            "(declare-const slotA Int)",
            "(declare-const slotB Int)",
            "(declare-const verifyA_ok Bool)",
            "(declare-const verifyB_ok Bool)",
            "(declare-const issuedA Bool)",
            "(declare-const issuedB Bool)",
            "(declare-const pair_accept Bool)",
            "(declare-const epochA Int)",
            "(declare-const epochB Int)",
            "(declare-const current_epoch Int)",
            "(declare-const settle_slot Int)",
            "(declare-const intent_slot Int)"
        ],
        [
            "(>= current_epoch 1)",
            "(>= settle_slot 0)",
            "issuedA",
            "issuedB",
            "(= verifyA_ok (and issuedA (= epochA current_epoch) (<= 0 slotA) (<= slotA settle_slot)))",
            "(= verifyB_ok (and issuedB (= epochB current_epoch) (<= 0 slotB) (<= slotB settle_slot)))",
            "(= pair_accept (and verifyA_ok verifyB_ok (= slotA intent_slot) (= slotB intent_slot)))",
            "pair_accept",
            "(= intent_slot 1)"
        ]
    ],
    "recovery_combined_cut_lower_bound": [
        [
            "(declare-const cost Int)",
            "(declare-const compA1 Bool)",
            "(declare-const compA2 Bool)",
            "(declare-const compB1 Bool)",
            "(declare-const compB2 Bool)",
            "(declare-const compRecovery Bool)",
            "(declare-const normal_hit Bool)",
            "(declare-const recovery_hit Bool)"
        ],
        [
            "(= cost (+ (ite compA1 1 0) (ite compA2 1 0) (ite compB1 1 0) (ite compB2 1 0) (ite compRecovery 1 0)))",
            "(= normal_hit (and compA1 compA2 compB1 compB2))",
            "(= recovery_hit compRecovery)",
            "(< cost 1)",
            "(or normal_hit recovery_hit)"
        ]
    ],
    "normal_route_four_root_lower_bound": [
        [
            "(declare-const cost Int)",
            "(declare-const compA1 Bool)",
            "(declare-const compA2 Bool)",
            "(declare-const compB1 Bool)",
            "(declare-const compB2 Bool)",
            "(declare-const compRecovery Bool)",
            "(declare-const normal_hit Bool)",
            "(declare-const recovery_hit Bool)"
        ],
        [
            "(= cost (+ (ite compA1 1 0) (ite compA2 1 0) (ite compB1 1 0) (ite compB2 1 0) (ite compRecovery 1 0)))",
            "(= normal_hit (and compA1 compA2 compB1 compB2))",
            "(= recovery_hit compRecovery)",
            "(< cost 4)",
            "normal_hit"
        ]
    ],
    "normal_route_four_root_witness": [
        [
            "(declare-const cost Int)",
            "(declare-const compA1 Bool)",
            "(declare-const compA2 Bool)",
            "(declare-const compB1 Bool)",
            "(declare-const compB2 Bool)",
            "(declare-const compRecovery Bool)",
            "(declare-const normal_hit Bool)",
            "(declare-const recovery_hit Bool)"
        ],
        [
            "(= cost (+ (ite compA1 1 0) (ite compA2 1 0) (ite compB1 1 0) (ite compB2 1 0) (ite compRecovery 1 0)))",
            "(= normal_hit (and compA1 compA2 compB1 compB2))",
            "(= recovery_hit compRecovery)",
            "(= cost 4)",
            "normal_hit"
        ]
    ],
    "anchored_watermark_nonvacuous": [
        [
            "(declare-const chain_wm Int)",
            "(declare-const signed_wm Int)",
            "(declare-const chain_height Int)",
            "(declare-const anchored_wm_accept Bool)"
        ],
        [
            "(>= chain_height 0)",
            "(>= chain_wm 0)",
            "(<= chain_wm chain_height)",
            "(= anchored_wm_accept (and (> signed_wm chain_wm) (<= signed_wm chain_height)))",
            "anchored_wm_accept"
        ]
    ],
    "conjunctive_soundness_nonvacuous": [
        [
            "(declare-const V1_init Bool)",
            "(declare-const V2_accept Bool)",
            "(declare-const conj_enforced Bool)",
            "(declare-const sigA_valid Bool)",
            "(declare-const sigB_valid Bool)"
        ],
        [
            "conj_enforced",
            "(=> (and conj_enforced V2_accept) (and sigA_valid sigB_valid))",
            "(=> (and sigA_valid sigB_valid) V1_init)",
            "V2_accept"
        ]
    ],
    "disjoint_closure_two_root_witness": [
        [
            "(declare-const hit_A Bool)",
            "(declare-const hit_B Bool)",
            "(declare-const comp_rA Bool)",
            "(declare-const comp_rB Bool)",
            "(declare-const cost Int)",
            "(declare-const budget Int)"
        ],
        [
            "(= hit_A comp_rA)",
            "(= hit_B comp_rB)",
            "(= cost (+ (ite comp_rA 1 0) (ite comp_rB 1 0)))",
            "hit_A",
            "hit_B",
            "(<= cost budget)",
            "(= budget 2)"
        ]
    ],
    "epoch_separation_nonvacuous": [
        [
            "(declare-const qe Int)",
            "(declare-const s1 Int)",
            "(declare-const s2 Int)"
        ],
        [
            "(>= qe 2)",
            "(>= s1 0)",
            "(>= s2 0)",
            "(< s2 qe)",
            "(or (>= s1 qe) (>= s2 qe))",
            "(>= s1 qe)",
            "(< s2 qe)"
        ]
    ],
    "strict_watermark_progress_nonvacuous": [
        [
            "(declare-const w1 Int)",
            "(declare-const w2 Int)"
        ],
        [
            "(> w2 w1)"
        ]
    ],
    "all_inputs_nonvacuous": [
        [
            "(declare-const in0_valid Bool)",
            "(declare-const in1_valid Bool)",
            "(declare-const all_inputs_accept Bool)"
        ],
        [
            "(= all_inputs_accept (and in0_valid in1_valid))",
            "all_inputs_accept",
            "in0_valid",
            "in1_valid"
        ]
    ],
    "authenticated_watermark_nonvacuous": [
        [
            "(declare-const chain_wm Int)",
            "(declare-const signed_wm Int)",
            "(declare-const auth_wm_accept Bool)"
        ],
        [
            "(= auth_wm_accept (> signed_wm chain_wm))",
            "auth_wm_accept"
        ]
    ],
    "stateful_trigger_nonvacuous": [
        [
            "(declare-const t_s Int)",
            "(declare-const delta Int)",
            "(declare-const chain_triggered Bool)",
            "(declare-const chain_t_trig Int)",
            "(declare-const stateful_trigger_accept Bool)"
        ],
        [
            "(= stateful_trigger_accept (and chain_triggered (<= (+ chain_t_trig delta) t_s)))",
            "stateful_trigger_accept",
            "chain_triggered",
            "(>= delta 1)",
            "(>= chain_t_trig 0)"
        ]
    ],
    "pinned_recovery_nonvacuous": [
        [
            "(declare-const tx_dest Int)",
            "(declare-const pinned_dest Int)",
            "(declare-const pinned_recovery_accept Bool)"
        ],
        [
            "(=> pinned_recovery_accept (= tx_dest pinned_dest))",
            "pinned_recovery_accept"
        ]
    ],
    "governed_recovery_nonvacuous": [
        [
            "(declare-const accept_total Bool)",
            "(declare-const accept_normal Bool)",
            "(declare-const accept_recover Bool)",
            "(declare-const v1_normal Bool)",
            "(declare-const v1_recovery Bool)",
            "(declare-const cold_dest_ok Bool)"
        ],
        [
            "(=> accept_total (or accept_normal accept_recover))",
            "(=> accept_normal v1_normal)",
            "(=> accept_recover (and v1_recovery cold_dest_ok))",
            "accept_total",
            "(not v1_normal)",
            "accept_recover",
            "(not accept_normal)"
        ]
    ],
    "policy_transition_nonvacuous": [
        [
            "(declare-const in0_delay Int)",
            "(declare-const in1_delay Int)",
            "(declare-const out_delay Int)",
            "(declare-const policy_checked Bool)"
        ],
        [
            "(= in0_delay 0)",
            "(= in1_delay 6)",
            "(=> policy_checked (and (>= out_delay in0_delay) (>= out_delay in1_delay)))",
            "policy_checked",
            "(= out_delay in1_delay)"
        ]
    ]
}

ARTIFACT_ID = "verification/phase17/obligations.smt2"
MANIFEST = Path(__file__).with_name("obligation_manifest.json")


def smt_script() -> str:
    lines = ["(set-logic QF_LIA)", "(set-option :print-success false)",
             "(set-option :global-decls false)"]
    if list(OBLIGATIONS) != list(EXPECTED):
        raise ValueError("SMT obligation order differs from EXPECTED")
    for name, (declarations, assertions) in OBLIGATIONS.items():
        lines.extend([f"; {name}", "(push 1)", *declarations])
        lines.extend(f"(assert {a})" for a in assertions)
        lines.extend(["(check-sat)", "(pop 1)"])
    return "\n".join(lines) + "\n"


def check_manifest(path: Path) -> bytes:
    raw = path.read_bytes()
    data = json.loads(raw)
    entries = data["obligations"]
    if data["schema_version"] != 1 or list(entries) != list(EXPECTED):
        raise ValueError("obligation manifest keys/order differ from EXPECTED")
    for name, entry in entries.items():
        if entry["expected"] != EXPECTED[name] or not entry["classification"] or not entry["scope"]:
            raise ValueError(f"invalid obligation classification: {name}")
    return raw


def check_stream(result: subprocess.CompletedProcess[str], expected: dict[str, str]) -> dict[str, str]:
    if result.returncode != 0 or result.stderr.strip():
        raise ValueError(f"Z3 failed or emitted diagnostic output: {result.stderr!r}")
    actual = result.stdout.splitlines()
    if actual != list(expected.values()):
        raise ValueError(f"unexpected ordered solver transcript {actual!r} vs {list(expected.values())!r}")
    return dict(zip(expected, actual))


def hashed(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def evidence_digest(evidence: dict) -> str:
    return hashed((json.dumps(evidence, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8"))


def run(z3: str, artifact: Path, out: Path, write_artifact: bool = False, *,
        allow_non_release_z3: bool = False, manifest_path: Path | None = None) -> dict[str, str]:
    artifact, out = Path(artifact), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    receipt = out / "z3_receipt.json"
    receipt.unlink(missing_ok=True)
    script = smt_script()
    if write_artifact:
        artifact.write_bytes(script.encode("utf-8"))
    elif artifact.read_bytes() != script.encode("utf-8"):
        raise ValueError("SMT artifact differs from verified generator")
    manifest_file = MANIFEST if manifest_path is None else Path(manifest_path)
    manifest_bytes = check_manifest(manifest_file)
    resolved_z3 = shutil.which(z3)
    if resolved_z3 is None:
        raise FileNotFoundError(f"cannot locate solver: {z3}")
    resolved_z3 = str(Path(resolved_z3).resolve())
    version = subprocess.run([resolved_z3, "--version"], capture_output=True, text=True, check=True, timeout=15)
    version_str = version.stdout.strip()
    match = re.fullmatch(r"Z3 version ([0-9]+\.[0-9]+\.[0-9]+)(?:\s.*)?", version_str)
    if not match or version.stderr:
        raise ValueError(f"unrecognized Z3 version output: {version.stdout!r}")
    solver_version = match.group(1)
    is_pinned = solver_version == "4.16.0"
    if not is_pinned and not allow_non_release_z3:
        raise ValueError(f"expected Z3 4.16.0, got {version_str!r}")
    command = [resolved_z3, "-smt2", str(artifact)]
    result = subprocess.run(command, capture_output=True, text=True, timeout=60)
    (out / "z3.stdout.log").write_text(result.stdout, encoding="utf-8")
    (out / "z3.stderr.log").write_text(result.stderr, encoding="utf-8")
    (out / "z3_version.txt").write_text(version.stdout, encoding="utf-8")
    verdicts = check_stream(result, EXPECTED)
    # Successful transcripts are normalized to ordered verdicts, not machine-specific raw logs.
    canonical_evidence = {
        "receipt_schema_version": 2, "logic": "QF_LIA",
        "command": ["z3", "-smt2", ARTIFACT_ID],  # canonical logical identity, not actual argv
        "source_sha256": hashed(artifact.read_bytes()),
        "manifest_sha256": hashed(manifest_bytes),
        "ordered_checks": list(EXPECTED), "verdicts": verdicts,
        "solver_version": solver_version, "exit_code": result.returncode,
        "stdout_sha256": hashed(("\n".join(verdicts.values()) + "\n").encode("utf-8")),
        "stderr_sha256": hashed(b""),
    }
    execution_metadata = {
        "invoked_z3_argument": z3, "invoked_z3_executable": resolved_z3,
        "invoked_artifact_path": str(artifact), "invoked_command": command,
        "invoked_manifest_path": str(manifest_file), "version": version_str,
        "allow_non_release_z3": allow_non_release_z3,
        "solver_version_mismatch": not is_pinned,
        "release_compatible": is_pinned and not allow_non_release_z3,
        "release_authoritative": False,  # external trusted CI provenance is required
        "raw_stdout_sha256": hashed(result.stdout.encode("utf-8")),
        "raw_stderr_sha256": hashed(result.stderr.encode("utf-8")),
    }
    payload = {**canonical_evidence, "version": version_str,
               "canonical_evidence": canonical_evidence,
               "evidence_sha256": evidence_digest(canonical_evidence),
               "execution_metadata": execution_metadata}
    temp = receipt.with_suffix(".tmp")
    temp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(receipt)
    if not is_pinned:
        print(f"WARNING: Non-release Z3 override active ({version_str}); receipt is non-authoritative")
    print(f"Checked {len(verdicts)} ordered Phase 17 QF_LIA verdicts")
    return verdicts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--z3", default="z3")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--write-artifact", action="store_true")
    parser.add_argument("--allow-non-release-z3", action="store_true")
    args = parser.parse_args()
    run(args.z3, Path(__file__).with_name("obligations.smt2"), args.out,
        write_artifact=args.write_artifact, allow_non_release_z3=args.allow_non_release_z3)
