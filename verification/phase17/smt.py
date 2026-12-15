"""Verify Phase 17 Z3 SMT-LIB2 mathematical and counterexample obligations."""
import argparse
import hashlib
import json
from pathlib import Path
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
}


def smt_script() -> str:
    lines = [
        "(set-logic QF_LIA)",
        "(set-option :print-success false)",
    ]

    def query(name: str, asserts: list[str]) -> None:
        lines.extend([f"; {name}", "(push 1)"])
        lines.extend(f"(assert {a})" for a in asserts)
        lines.extend(["(check-sat)", "(pop 1)"])

    # 1-2: Conjunctive Type 2 soundness vs classical bypass
    lines.extend([
        "(declare-const V1_init Bool)",
        "(declare-const V2_accept Bool)",
        "(declare-const conj_enforced Bool)",
        "(declare-const sigA_valid Bool)",
        "(declare-const sigB_valid Bool)",
        "(declare-const classical_route_open Bool)",
        "(declare-const Q_broken Bool)",
    ])
    # Under unavoidable conjunctive enforcement + PQ unforgeability:
    # V2_accept => sigA_valid /\ sigB_valid, and (sigA_valid /\ sigB_valid) => V1_init.
    query(
        "conjunctive_soundness_blocked",
        [
            "conj_enforced",
            "(=> (and conj_enforced V2_accept) (and sigA_valid sigB_valid))",
            "(=> (and sigA_valid sigB_valid) V1_init)",
            "V2_accept",
            "(not V1_init)",
        ],
    )
    query(
        "classical_bypass_counterexample",
        [
            "classical_route_open",
            "Q_broken",
            "(=> (and classical_route_open Q_broken) V2_accept)",
            "V2_accept",
            "(not V1_init)",
        ],
    )

    # 3-4: Root independence nominal vs transitive closure collapse
    lines.extend([
        "(declare-const nominal_disjoint Bool)",
        "(declare-const hit_A Bool)",
        "(declare-const hit_B Bool)",
        "(declare-const comp_rA Bool)",
        "(declare-const comp_rB Bool)",
        "(declare-const comp_shared_infra Bool)",
        "(declare-const cost Int)",
        "(declare-const budget Int)",
    ])
    query(
        "transitive_shared_root_collapse",
        [
            "nominal_disjoint",
            "(= hit_A (or comp_rA comp_shared_infra))",
            "(= hit_B (or comp_rB comp_shared_infra))",
            "(= cost (+ (ite comp_rA 1 0) (ite comp_rB 1 0) (ite comp_shared_infra 1 0)))",
            "(= budget 1)",
            "hit_A",
            "hit_B",
            "(<= cost budget)",
        ],
    )
    query(
        "disjoint_closure_blocks_single_root",
        [
            "(= hit_A comp_rA)",
            "(= hit_B comp_rB)",
            "(= cost (+ (ite comp_rA 1 0) (ite comp_rB 1 0)))",
            "(= budget 1)",
            "hit_A",
            "hit_B",
            "(<= cost budget)",
        ],
    )

    # 5-6: Quorum threshold regimes (withholding & Byzantine honest intersection)
    lines.extend([
        "(declare-const n Int)",
        "(declare-const q Int)",
        "(declare-const g Int)",
        "(declare-const P Int)",
        "(declare-const f Int)",
    ])
    query(
        "quorum_nominal_passes_withholding_fails",
        [
            "(>= n 1)", "(>= g 0)", "(>= P 0)", "(>= f 0)",
            "(< (+ g P) q)",
            "(<= (+ q f) n)",
            "(> (+ q g P f) n)",
        ],
    )
    query(
        "quorum_byzantine_intersection_exact",
        [
            "(>= n 1)", "(>= g 0)", "(>= P 0)", "(>= f 0)",
            "(< (+ g P) q)",
            "(<= (+ q g P f) n)",
            "(< (+ n g P) (* 2 q))",
            "(>= (+ (* 3 (+ g P)) (* 2 f)) n)",
        ],
    )

    # 7-8: Cross-epoch accumulation vs epoch separation
    lines.extend([
        "(declare-const qe Int)",
        "(declare-const s1 Int)",
        "(declare-const s2 Int)",
    ])
    query(
        "cross_epoch_accumulation_unseparated",
        [
            "(>= qe 2)", "(>= s1 0)", "(>= s2 0)",
            "(< s1 qe)", "(< s2 qe)",
            "(>= (+ s1 s2) qe)",
        ],
    )
    query(
        "epoch_separation_blocks_accumulation",
        [
            "(>= qe 2)", "(>= s1 0)", "(>= s2 0)",
            "(< s1 qe)", "(< s2 qe)",
            "(or (>= s1 qe) (>= s2 qe))",
        ],
    )

    # 9-10: Strict same-block watermark deadlock vs lexicographic (w_ext, nu)
    lines.extend([
        "(declare-const w1 Int)",
        "(declare-const w2 Int)",
        "(declare-const nu1 Int)",
        "(declare-const nu2 Int)",
    ])
    query(
        "strict_same_block_watermark_deadlock",
        ["(= w1 w2)", "(> w2 w1)"],
    )
    query(
        "lexicographic_same_block_concurrency",
        [
            "(= w1 w2)",
            "(or (> w2 w1) (and (= w1 w2) (> nu2 nu1)))",
        ],
    )

    # 11-12: Stateless post-revocation bypass vs vault clawback restoration
    lines.extend([
        "(declare-const t_a Int)",
        "(declare-const t_r Int)",
        "(declare-const t_s Int)",
        "(declare-const t_trig Int)",
        "(declare-const delta Int)",
        "(declare-const t_claw Int)",
        "(declare-const v1_auth_at_ta Bool)",
        "(declare-const revoked_at_ts Bool)",
        "(declare-const stateless_v2_accept Bool)",
        "(declare-const vault_accept Bool)",
        "(declare-const clawback_occurred Bool)",
        "(declare-const revoked_before_delay Bool)",
    ])
    query(
        "stateless_post_revocation_bypass",
        [
            "(<= 0 t_a)", "(< t_a t_r)", "(<= t_r t_s)",
            "v1_auth_at_ta",
            "revoked_at_ts",
            "(=> v1_auth_at_ta stateless_v2_accept)",
            "stateless_v2_accept",
            "revoked_at_ts",
        ],
    )
    query(
        "vault_clawback_prevents_revoked_settlement",
        [
            "(>= t_trig 0)",
            "(>= delta 1)",
            "(<= (+ t_trig delta) t_s)",
            "(=> (and vault_accept clawback_occurred) (not (<= t_claw t_s)))",
            "(=> revoked_before_delay (and clawback_occurred (< t_claw (+ t_trig delta))))",
            "vault_accept",
            "revoked_before_delay",
        ],
    )

    # 13: Conservation without authorization
    lines.extend([
        "(declare-const Y0 Int)",
        "(declare-const G_t Int)",
        "(declare-const Y_t Int)",
        "(declare-const Z_t Int)",
        "(declare-const e_t Int)",
        "(declare-const authorized Bool)",
    ])
    query(
        "conservation_without_authorization_sat",
        [
            "(= Y0 100)", "(= G_t 0)",
            "(>= Y_t 0)", "(>= Z_t 0)", "(>= e_t 0)",
            "(= (+ Y_t Z_t e_t) (+ Y0 G_t))",
            "(> Z_t 0)",
            "(not authorized)",
        ],
    )

    # 14-15: Vault clawback non-vacuity and late-revocation boundary (Phase 17B F5)
    query(
        "vault_clawback_hypotheses_satisfiable",
        [
            "(>= t_trig 0)",
            "(>= delta 1)",
            "(<= (+ t_trig delta) t_s)",
            "(=> (and vault_accept clawback_occurred) (not (<= t_claw t_s)))",
            "(=> revoked_before_delay (and clawback_occurred (< t_claw (+ t_trig delta))))",
            "vault_accept",
            "(not revoked_before_delay)",
        ],
    )
    query(
        "vault_late_revocation_sat",
        [
            "(>= t_trig 0)",
            "(>= delta 1)",
            "(<= (+ t_trig delta) t_s)",
            "(>= t_r (+ t_trig delta))",
            "(<= t_r t_s)",
            "vault_accept",
            "revoked_at_ts",
        ],
    )

    # 16-17: Multi-input primary-only bypass vs all-input verification (Phase 17B F1)
    lines.extend([
        "(declare-const in0_valid Bool)",
        "(declare-const in1_valid Bool)",
        "(declare-const primary_only_accept Bool)",
        "(declare-const all_inputs_accept Bool)",
    ])
    query(
        "multi_input_primary_only_bypass",
        [
            "(= primary_only_accept in0_valid)",
            "in0_valid",
            "(not in1_valid)",
            "primary_only_accept",
            "(not (and in0_valid in1_valid))",
        ],
    )
    query(
        "multi_input_all_checked_blocks",
        [
            "(= all_inputs_accept (and in0_valid in1_valid))",
            "(not in1_valid)",
            "all_inputs_accept",
        ],
    )

    # 18-19: Unauthenticated tx watermark bypass vs signed-intent watermark (Phase 17B F2)
    lines.extend([
        "(declare-const chain_wm Int)",
        "(declare-const signed_wm Int)",
        "(declare-const unauth_wm Int)",
        "(declare-const unauth_wm_accept Bool)",
        "(declare-const auth_wm_accept Bool)",
    ])
    query(
        "unauthenticated_watermark_bypass",
        [
            "(<= signed_wm chain_wm)",
            "(> unauth_wm chain_wm)",
            "(= unauth_wm_accept (> unauth_wm chain_wm))",
            "unauth_wm_accept",
        ],
    )
    query(
        "authenticated_watermark_blocks",
        [
            "(<= signed_wm chain_wm)",
            "(= auth_wm_accept (> signed_wm chain_wm))",
            "auth_wm_accept",
        ],
    )

    # 20-21: Caller-controlled trigger height vs chain-stateful trigger (Phase 17B F3)
    lines.extend([
        "(declare-const chain_triggered Bool)",
        "(declare-const chain_t_trig Int)",
        "(declare-const caller_t_trig Int)",
        "(declare-const caller_trigger_accept Bool)",
        "(declare-const stateful_trigger_accept Bool)",
    ])
    query(
        "caller_trigger_bypass",
        [
            "(not chain_triggered)",
            "(<= (+ caller_t_trig delta) t_s)",
            "(>= delta 1)",
            "(= caller_trigger_accept (<= (+ caller_t_trig delta) t_s))",
            "caller_trigger_accept",
        ],
    )
    query(
        "stateful_trigger_blocks",
        [
            "(not chain_triggered)",
            "(= stateful_trigger_accept (and chain_triggered (<= (+ chain_t_trig delta) t_s)))",
            "stateful_trigger_accept",
        ],
    )

    # 22-23: Unconstrained recovery destination vs pinned recovery script (Phase 17B F9)
    lines.extend([
        "(declare-const tx_dest Int)",
        "(declare-const pinned_dest Int)",
        "(declare-const open_recovery_accept Bool)",
        "(declare-const pinned_recovery_accept Bool)",
    ])
    query(
        "unconstrained_recovery_dest_bypass",
        [
            "open_recovery_accept",
            "(not (= tx_dest pinned_dest))",
        ],
    )
    query(
        "pinned_recovery_dest_blocks",
        [
            "(=> pinned_recovery_accept (= tx_dest pinned_dest))",
            "(not (= tx_dest pinned_dest))",
            "pinned_recovery_accept",
        ],
    )

    # 24: Strand slot/epoch desynchronization without common intent binding (Phase 17B F6)
    lines.extend([
        "(declare-const slotA Int)",
        "(declare-const slotB Int)",
        "(declare-const verifyA_ok Bool)",
        "(declare-const verifyB_ok Bool)",
    ])
    query(
        "strand_desync_without_alignment",
        [
            "verifyA_ok",
            "verifyB_ok",
            "(= slotA 0)",
            "(= slotB 1)",
            "(not (= slotA slotB))",
        ],
    )

    # 25-26: Complete-history recovery governance & single-admin collapse (Obligation 5)
    lines.extend([
        "(declare-const accept_total Bool)",
        "(declare-const accept_normal Bool)",
        "(declare-const accept_recover Bool)",
        "(declare-const v1_normal Bool)",
        "(declare-const v1_recovery Bool)",
        "(declare-const cold_dest_ok Bool)",
        "(declare-const normal_cut Int)",
        "(declare-const rec_cut Int)",
    ])
    query(
        "recovery_governed_history_sound",
        [
            "(=> accept_total (or accept_normal accept_recover))",
            "(=> accept_normal v1_normal)",
            "(=> accept_recover (and v1_recovery cold_dest_ok))",
            "accept_total",
            "(not v1_normal)",
            "(not (and v1_recovery cold_dest_ok))",
        ],
    )
    query(
        "recovery_single_admin_cut_collapse",
        [
            "(>= normal_cut 4)",
            "(= rec_cut 1)",
            "(= budget 1)",
            "(<= rec_cut budget)",
        ],
    )

    # 27-28: Heterogeneous input policy collapse vs non-downgrade output policy (Obligation 2)
    lines.extend([
        "(declare-const in0_delay Int)",
        "(declare-const in1_delay Int)",
        "(declare-const out_delay Int)",
        "(declare-const policy_checked Bool)",
    ])
    query(
        "heterogeneous_policy_collapse_bypass",
        [
            "(= in0_delay 0)",
            "(= in1_delay 6)",
            "(= out_delay in0_delay)",
            "(< out_delay in1_delay)",
        ],
    )
    query(
        "authenticated_policy_transition_blocks",
        [
            "(= in0_delay 0)",
            "(= in1_delay 6)",
            "(=> policy_checked (and (>= out_delay in0_delay) (>= out_delay in1_delay)))",
            "policy_checked",
            "(< out_delay in1_delay)",
        ],
    )

    # 29-30: Future unanchored watermark bypass vs authenticated chain-height anchor (Obligation 3)
    lines.extend([
        "(declare-const chain_height Int)",
        "(declare-const anchor_wm_ext Int)",
        "(declare-const future_wm_accept Bool)",
        "(declare-const anchored_wm_accept Bool)",
    ])
    query(
        "future_unanchored_watermark_bypass",
        [
            "(= chain_height 100)",
            "(= chain_wm 100)",
            "(> signed_wm chain_height)",
            "(= future_wm_accept (> signed_wm chain_wm))",
            "future_wm_accept",
        ],
    )
    query(
        "anchored_watermark_blocks",
        [
            "(= chain_height 100)",
            "(> signed_wm chain_height)",
            "(=> anchored_wm_accept (<= signed_wm chain_height))",
            "anchored_wm_accept",
        ],
    )

    return "\n".join(lines) + "\n"


def check_stream(result: subprocess.CompletedProcess[str], expected: dict[str, str]) -> dict[str, str]:
    if result.returncode != 0 or result.stderr.strip():
        raise ValueError(f"Z3 failed or emitted diagnostic output: {result.stderr!r}")
    actual = result.stdout.splitlines()
    if actual != list(expected.values()):
        raise ValueError(f"unexpected ordered solver transcript {actual!r} vs {list(expected.values())!r}")
    return dict(zip(expected, actual))


def run(z3: str, artifact: Path, out: Path, write_artifact: bool = False) -> dict[str, str]:
    script = smt_script()
    if write_artifact:
        artifact.write_text(script, encoding="utf-8")
    elif artifact.read_text(encoding="utf-8") != script:
        raise ValueError("SMT artifact differs from verified generator")
    version = subprocess.run([z3, "--version"], capture_output=True, text=True, check=True)
    if not version.stdout.startswith("Z3 version 4.16.0 ") or version.stderr:
        raise ValueError(f"expected Z3 4.16.0, got {version.stdout!r}")
    out.mkdir(parents=True, exist_ok=True)
    receipt = out / "z3_receipt.json"
    receipt.unlink(missing_ok=True)
    result = subprocess.run([z3, "-smt2", str(artifact)], capture_output=True, text=True, timeout=60)
    (out / "z3.stdout.log").write_text(result.stdout, encoding="utf-8")
    (out / "z3.stderr.log").write_text(result.stderr, encoding="utf-8")
    (out / "z3_version.txt").write_text(version.stdout, encoding="utf-8")
    verdicts = check_stream(result, EXPECTED)
    hashed = lambda s: hashlib.sha256(s).hexdigest()
    payload = {
        "verdicts": verdicts,
        "ordered_checks": list(EXPECTED),
        "command": ["z3", "-smt2", "verification/phase17/obligations.smt2"],
        "logic": "QF_LIA",
        "source_sha256": hashed(artifact.read_bytes()),
        "stdout_sha256": hashed(result.stdout.encode("utf-8")),
        "stderr_sha256": hashed(result.stderr.encode("utf-8")),
        "exit_code": result.returncode,
        "version": version.stdout.strip(),
    }
    temp = receipt.with_suffix(".tmp")
    temp.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(receipt)
    print(f"Checked {len(verdicts)} ordered Phase 17 QF_LIA verdicts")
    return verdicts


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--z3", default="z3")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--write-artifact", action="store_true")
    args = parser.parse_args()
    run(args.z3, Path(__file__).with_name("obligations.smt2"), args.out, write_artifact=args.write_artifact)
