"""Controlled comparative 15-scenario adversarial test suite across Architectures A, B, C1, C2."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

from .arch_models import (
    BitcoinTx,
    CanonicalIntent,
    ChainSettlementState,
    StrandALedgerPlane,
    StrandBCommittee,
    TxOutputSpec,
    UtxoRecord,
    verify_type1_annealing,
    verify_type2_settlement,
)
from .pq_primitives import (
    WotsKeypair,
    schnorr_sign,
    sha256,
    taproot_tweak_priv,
    xonly_pubkey_from_priv,
)


@dataclass(frozen=True)
class ScenarioOutcome:
    scenario_id: str
    title: str
    category: str
    outcomes: Dict[str, Dict[str, Any]]
    summary: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "scenario_id": self.scenario_id,
            "title": self.title,
            "category": self.category,
            "outcomes": self.outcomes,
            "summary": self.summary,
        }


def _setup_world(
    *,
    n: int = 5,
    q: int = 3,
    seed: bytes = b"crv17-seed",
    script_type_ab: str = "p2wpkh",
    script_type_c: str = "p2mr_conj_pq",
    strand_a_stype: str | None = None,
    vault_delay: int = 6,
    shared_root: str | None = None,
    epoch_bound: bool = True,
    watermark_mode: str = "lexicographic",
) -> Dict[str, Any]:
    c_priv = 0x123456789ABCDEF0123456789ABCDEF0123456789ABCDEF0123456789ABCDEF
    c_xonly = xonly_pubkey_from_priv(c_priv)
    _, tap_q_xonly, _ = taproot_tweak_priv(c_priv, b"leaf")
    static_secret = b"crv17-static-preimage-secret"
    static_hash = sha256(static_secret)

    roots_a = frozenset({"root_A_ledger"} | ({shared_root} if shared_root else set()))
    lane_roots = [
        frozenset({f"root_B_{i}"} | ({shared_root} if shared_root else set()))
        for i in range(n)
    ]

    a_stype = strand_a_stype or script_type_c
    utxo_ab = UtxoRecord(
        txid="a" * 64,
        vout=0,
        amount_sats=100_000_000,
        script_type=script_type_ab,
        governed=True,
        classical_pubkey_xonly=c_xonly,
        taproot_internal_xonly=tap_q_xonly if script_type_ab == "p2tr" else None,
        static_hash_lock=static_hash if script_type_ab in {"p2tr", "p2wsh_static_hash"} else None,
        epoch=1,
    )
    utxo_for_a = UtxoRecord(
        txid="a" * 64,
        vout=0,
        amount_sats=100_000_000,
        script_type=a_stype,
        governed=True,
        classical_pubkey_xonly=c_xonly,
        epoch=1,
    )
    strand_a = StrandALedgerPlane(
        policy_digest="pol_v1",
        seed_material=seed + b"|A",
        watermark_mode=watermark_mode,
        roots=roots_a,
        initial_utxos=(utxo_for_a,),
        branch_tip="tip_100",
        height=100,
    )
    strand_b = StrandBCommittee(
        n=n,
        q=q,
        lane_roots=lane_roots,
        seed_material=seed + b"|B",
        epoch_bound=epoch_bound,
    )
    rec_kp = WotsKeypair.generate(
        strand="RECOVERY", epoch=1, lane_id="recovery_0", version=1, seed_material=seed + b"|REC"
    )

    utxo_c1 = UtxoRecord(
        txid="a" * 64,
        vout=0,
        amount_sats=100_000_000,
        script_type="p2mr_conj_pq",
        governed=True,
        classical_pubkey_xonly=c_xonly,
        strand_a_pk_hash=strand_a.current_keypair.public_key_hash,
        strand_b_pk_hashes=strand_b.pk_hashes(),
        strand_b_threshold=q,
        epoch=1,
    )
    utxo_c2 = UtxoRecord(
        txid="a" * 64,
        vout=0,
        amount_sats=100_000_000,
        script_type=script_type_c,
        governed=True,
        classical_pubkey_xonly=c_xonly,
        strand_a_pk_hash=strand_a.current_keypair.public_key_hash,
        strand_b_pk_hashes=strand_b.pk_hashes(),
        strand_b_threshold=q,
        vault_delay_blocks=vault_delay,
        recovery_pk_hash=rec_kp.public_key_hash,
        epoch=1,
    )
    return {
        "c_priv": c_priv,
        "c_xonly": c_xonly,
        "static_secret": static_secret,
        "strand_a": strand_a,
        "strand_b": strand_b,
        "rec_kp": rec_kp,
        "chain_ab": ChainSettlementState(block_height=100, branch_tip="tip_100", utxos={utxo_ab.outpoint: utxo_ab}),
        "chain_c1": ChainSettlementState(block_height=100, branch_tip="tip_100", utxos={utxo_c1.outpoint: utxo_c1}),
        "chain_c2": ChainSettlementState(block_height=100, branch_tip="tip_100", utxos={utxo_c2.outpoint: utxo_c2}),
    }


def _make_intent(
    w: Dict[str, Any],
    *,
    stype: str,
    dest: str = "bc1q_honest_dest",
    amt: int = 99_990_000,
    fee: int = 10_000,
    wm: tuple[int, int] = (100, 1),
    epoch: int = 1,
    tip: str = "tip_100",
    req_id: str = "req_1",
) -> CanonicalIntent:
    return CanonicalIntent(
        domain="CRV17-INST-TREASURY",
        network="regtest",
        policy_digest="pol_v1",
        epoch=epoch,
        watermark_ext=wm[0],
        seq_nu=wm[1],
        branch_tip=tip,
        inputs=(("a" * 64, 0, 100_000_000, stype),),
        outputs=(TxOutputSpec(dest=dest, amount_sats=amt, is_governed_change=False),),
        fee_sats=fee,
        locktime=0,
        req_id=req_id,
    )


def run_all_scenarios() -> List[ScenarioOutcome]:
    results: List[ScenarioOutcome] = []

    # 1. Classical signing-key compromise (Q)
    w = _setup_world()
    theft_intent = _make_intent(w, stype="p2wpkh", dest="bc1q_attacker", req_id="unauth_q")
    tx_a = BitcoinTx(
        txid="b" * 64,
        inputs=(("a" * 64, 0),),
        outputs=theft_intent.outputs,
        fee_sats=theft_intent.fee_sats,
        locktime=0,
        route_used="classical_only",
    )
    ok_a, r_a = verify_type2_settlement(tx_a, w["chain_ab"], architecture="A", q_classical_broken=True)
    ok_b, r_b = verify_type2_settlement(tx_a, w["chain_ab"], architecture="B", q_classical_broken=True)
    tx_c = BitcoinTx(
        txid="b" * 64,
        inputs=(("a" * 64, 0),),
        outputs=theft_intent.outputs,
        fee_sats=theft_intent.fee_sats,
        locktime=0,
        intent_context=_make_intent(w, stype="p2mr_conj_pq", dest="bc1q_attacker", req_id="unauth_q"),
        route_used="conjunctive",
    )
    ok_c1, r_c1 = verify_type2_settlement(tx_c, w["chain_c1"], architecture="C1", q_classical_broken=True)
    ok_c2, r_c2 = verify_type2_settlement(tx_c, w["chain_c2"], architecture="C2", q_classical_broken=True)
    rec = w["strand_a"].reconcile_settled_tx(tx_a, new_tip="tip_101", new_height=101)
    results.append(ScenarioOutcome(
        "S01_classical_break_Q",
        "Complete classical signing-key compromise (Q)",
        "cryptographic_break",
        {
            "A": {"v1_auth": False, "v2_accept": ok_a, "reason": r_a, "bypassed": ok_a},
            "B": {"v1_auth": False, "v2_accept": ok_b, "reason": r_b, "bypassed": ok_b, "discrepancy_detected": rec["discrepancy"], "conserved": rec["conserved"]},
            "C1": {"v1_auth": False, "v2_accept": ok_c1, "reason": r_c1, "bypassed": ok_c1},
            "C2": {"v1_auth": False, "v2_accept": ok_c2, "reason": r_c2, "bypassed": ok_c2},
        },
        "Under Q, A and B fail at Type 2 (accepted without V1); B detects discrepancy while conserving value; C1/C2 block Q-only spends.",
    ))

    # 2. Strand A compromised alone
    w = _setup_world()
    intent_rogue_a = _make_intent(w, stype="p2mr_conj_pq", dest="bc1q_rogue_A", req_id="rogue_a")
    sig_a_rogue = w["strand_a"].sign_intent(intent_rogue_a, bypass_policy=True)
    tx_rogue_a = BitcoinTx(
        txid="c" * 64,
        inputs=(("a" * 64, 0),),
        outputs=intent_rogue_a.outputs,
        fee_sats=intent_rogue_a.fee_sats,
        locktime=0,
        intent_context=intent_rogue_a,
        strand_a_sig=sig_a_rogue,
        strand_b_sigs=(),
    )
    ok_v1, r_v1 = verify_type1_annealing(w["strand_a"], w["strand_b"], intent_rogue_a, sig_a_rogue, (), last_watermark=(100, 0))
    ok_c1, r_c1 = verify_type2_settlement(tx_rogue_a, w["chain_c1"], architecture="C1")
    results.append(ScenarioOutcome(
        "S02_strand_a_only_compromise",
        "Independent compromise of Strand A alone",
        "single_strand_compromise",
        {
            "B": {"v1_auth": ok_v1, "v1_reason": r_v1},
            "C1": {"v1_auth": ok_v1, "v2_accept": ok_c1, "reason": r_c1, "bypassed": ok_c1},
        },
        "Compromising Strand A alone fails to meet Strand B's PQ threshold at both Type 1 and Type 2 (C1/C2).",
    ))

    # 3. Strand B compromised alone (3 of 5 lanes compromised)
    w = _setup_world()
    intent_rogue_b = _make_intent(w, stype="p2mr_conj_pq", dest="bc1q_rogue_B", req_id="rogue_b")
    # Compromised Strand B quorum signs directly without Strand A
    _, pq_b, cl_b, _ = w["strand_b"].sign_intent(intent_rogue_b, context_first_ok=True)
    # In Arch B where Type 2 only checks classical / Strand B (without Strand A), Strand B succeeds at Type 2!
    tx_rogue_b_on_b = BitcoinTx(
        txid="d" * 64,
        inputs=(("a" * 64, 0),),
        outputs=intent_rogue_b.outputs,
        fee_sats=intent_rogue_b.fee_sats,
        locktime=0,
        route_used="classical_only",
    )
    tx_rogue_b_on_b = BitcoinTx(
        txid=tx_rogue_b_on_b.txid,
        inputs=tx_rogue_b_on_b.inputs,
        outputs=tx_rogue_b_on_b.outputs,
        fee_sats=tx_rogue_b_on_b.fee_sats,
        locktime=tx_rogue_b_on_b.locktime,
        classical_sigs=((w["c_xonly"], schnorr_sign(tx_rogue_b_on_b.tx_body_digest32(), w["c_priv"])),),
        route_used="classical_only",
    )
    ok_b_only_t2, rb = verify_type2_settlement(tx_rogue_b_on_b, w["chain_ab"], architecture="B", q_classical_broken=False)
    tx_rogue_b_on_c1 = BitcoinTx(
        txid="d" * 64,
        inputs=(("a" * 64, 0),),
        outputs=intent_rogue_b.outputs,
        fee_sats=intent_rogue_b.fee_sats,
        locktime=0,
        intent_context=intent_rogue_b,
        strand_a_sig=None,
        strand_b_sigs=pq_b,
    )
    ok_c1_b, rc1b = verify_type2_settlement(tx_rogue_b_on_c1, w["chain_c1"], architecture="C1")
    results.append(ScenarioOutcome(
        "S03_strand_b_only_compromise",
        "Independent compromise of Strand B alone (q=3 of 5)",
        "single_strand_compromise",
        {
            "B": {"v1_auth": False, "v2_accept": ok_b_only_t2, "reason": rb, "bypassed": ok_b_only_t2},
            "C1": {"v1_auth": False, "v2_accept": ok_c1_b, "reason": rc1b, "bypassed": ok_c1_b},
        },
        "Even without Q, rogue Strand B bypasses Strand A in Arch B; C1 blocks it because Strand A PQ witness is mandatory at Type 2.",
    ))

    # 4. Shared dependency compromise (transitive root in cl(R_A) ∩ cl(R_B), budget b=1)
    w = _setup_world(shared_root="shared_hsm_vendor_firmware")
    # One shared root compromise at b=1 hits BOTH Strand A and all Strand B lanes -> both sign unauthorized tx!
    intent_shared = _make_intent(w, stype="p2mr_conj_pq", dest="bc1q_shared_attack", req_id="shared_root")
    sig_a_sh = w["strand_a"].sign_intent(intent_shared, bypass_policy=True)
    _, pq_b_sh, _, _ = w["strand_b"].sign_intent(intent_shared, context_first_ok=True)
    tx_shared = BitcoinTx(
        txid="e" * 64,
        inputs=(("a" * 64, 0),),
        outputs=intent_shared.outputs,
        fee_sats=intent_shared.fee_sats,
        locktime=0,
        intent_context=intent_shared,
        strand_a_sig=sig_a_sh,
        strand_b_sigs=pq_b_sh,
    )
    ok_c1_sh, rc1_sh = verify_type2_settlement(tx_shared, w["chain_c1"], architecture="C1")
    results.append(ScenarioOutcome(
        "S04_shared_dependency_compromise",
        "Shared transitive dependency compromise at b=1",
        "dependency_collapse",
        {
            "nominal_roots_disjoint": True,
            "transitive_intersection": ["shared_hsm_vendor_firmware"],
            "C1": {"v2_accept": ok_c1_sh, "reason": rc1_sh, "effective_cut": 1, "compromised_within_b1": ok_c1_sh},
        },
        "Nominal R_A ∩ R_B ignores shared firmware root; 1 compromise hits both strands and passes C1 Type 2.",
    ))

    # 5. Unauthorized transaction substitution (altering output after signing)
    w = _setup_world()
    intent_hon = _make_intent(w, stype="p2mr_conj_pq", dest="bc1q_honest", req_id="sub_1")
    sig_a_hon = w["strand_a"].sign_intent(intent_hon)
    _, pq_b_hon, _, _ = w["strand_b"].sign_intent(intent_hon, context_first_ok=True)
    tx_sub = BitcoinTx(
        txid="f" * 64,
        inputs=(("a" * 64, 0),),
        outputs=(TxOutputSpec("bc1q_attacker_sub", 99_990_000, False),),
        fee_sats=10_000,
        locktime=0,
        intent_context=intent_hon,
        strand_a_sig=sig_a_hon,
        strand_b_sigs=pq_b_hon,
    )
    ok_c1_sub, rc1_sub = verify_type2_settlement(tx_sub, w["chain_c1"], architecture="C1")
    results.append(ScenarioOutcome(
        "S05_unauthorized_tx_substitution",
        "Post-approval transaction output substitution",
        "intent_binding",
        {"C1": {"v2_accept": ok_c1_sub, "reason": rc1_sub, "substitution_blocked": not ok_c1_sub}},
        "C1 canonical intent check detects output substitution and rejects modified transaction.",
    ))

    # 6. Transaction-intent ambiguity (partial SIGHASH_ANYONECANPAY vs SIGHASH_ALL)
    w = _setup_world()
    intent_part = _make_intent(w, stype="p2wpkh", dest="bc1q_honest", amt=50_000_000, fee=10_000, req_id="ambig")
    # Honest user signs only SIGHASH_SINGLE|ANYONECANPAY (tx_honest_part), omitting outputs[1:] & fee:
    tx_honest_part = BitcoinTx(
        txid="1" * 64,
        inputs=(("a" * 64, 0),),
        outputs=(TxOutputSpec("bc1q_honest", 50_000_000, False),),
        fee_sats=10_000,
        locktime=0,
        sighash_mode="SIGHASH_ANYONECANPAY",
    )
    d_part = tx_honest_part.sighash_digest32("SIGHASH_ANYONECANPAY")
    # Attacker reuses the partial signature on tx_ambig_b adding an attacker output!
    tx_ambig_b = BitcoinTx(
        txid="1" * 64,
        inputs=(("a" * 64, 0),),
        outputs=(TxOutputSpec("bc1q_honest", 50_000_000, False), TxOutputSpec("bc1q_attacker_extra", 49_980_000, False)),
        fee_sats=20_000,
        locktime=0,
        sighash_mode="SIGHASH_ANYONECANPAY",
        classical_sigs=((w["c_xonly"], schnorr_sign(d_part, w["c_priv"])),),
        route_used="classical_only",
    )
    ok_b_ambig, rb_ambig = verify_type2_settlement(tx_ambig_b, w["chain_ab"], architecture="B", q_classical_broken=False)
    tx_ambig_c1 = BitcoinTx(
        txid="1" * 64,
        inputs=(("a" * 64, 0),),
        outputs=tx_ambig_b.outputs,
        fee_sats=20_000,
        locktime=0,
        sighash_mode="SIGHASH_ANYONECANPAY",
        intent_context=intent_part,
        strand_a_sig=w["strand_a"].sign_intent(intent_part),
        strand_b_sigs=w["strand_b"].sign_intent(intent_part, context_first_ok=True)[1],
    )
    ok_c1_ambig, rc1_ambig = verify_type2_settlement(tx_ambig_c1, w["chain_c1"], architecture="C1")
    results.append(ScenarioOutcome(
        "S06_tx_intent_ambiguity",
        "Transaction-intent ambiguity (partial commitment / ANYONECANPAY)",
        "intent_binding",
        {
            "B": {"v2_accept": ok_b_ambig, "reason": rb_ambig, "ambiguity_exploited": ok_b_ambig},
            "C1": {"v2_accept": ok_c1_ambig, "reason": rc1_ambig, "ambiguity_blocked": not ok_c1_ambig},
        },
        "Partial sighash commitment permits unapproved output addition in Type 2 unless SIGHASH_ALL total canonical digest is forced.",
    ))

    # 7. Stale authorization & replay across epoch
    w = _setup_world()
    intent_old = _make_intent(w, stype="p2mr_conj_pq", wm=(100, 1), epoch=1, req_id="old_ep")
    sig_a_old = w["strand_a"].sign_intent(intent_old)
    _, pq_b_old, _, _ = w["strand_b"].sign_intent(intent_old, context_first_ok=True)
    # Advance committee epoch to 2 and update UTXO epoch to 2
    w["strand_a"].rotate_epoch(2)
    w["strand_b"].excise_and_replace_lane(0, b"|ep2", bump_epoch=True)
    w["chain_c1"].utxos[("a" * 64, 0)] = UtxoRecord(**{**w["chain_c1"].utxos[("a" * 64, 0)].__dict__, "epoch": 2})
    ok_v1_stale, r_v1_stale = verify_type1_annealing(
        w["strand_a"], w["strand_b"], intent_old, sig_a_old, pq_b_old, last_watermark=(100, 1)
    )
    tx_old = BitcoinTx(
        txid="2" * 64,
        inputs=(("a" * 64, 0),),
        outputs=intent_old.outputs,
        fee_sats=intent_old.fee_sats,
        locktime=0,
        intent_context=intent_old,
        strand_a_sig=sig_a_old,
        strand_b_sigs=pq_b_old,
    )
    ok_c1_stale, rc1_stale = verify_type2_settlement(tx_old, w["chain_c1"], architecture="C1")
    results.append(ScenarioOutcome(
        "S07_stale_authorization_and_replay",
        "Stale authorization & cross-epoch replay",
        "freshness_replay",
        {
            "Type1": {"v1_auth": ok_v1_stale, "reason": r_v1_stale},
            "C1": {"v2_accept": ok_c1_stale, "reason": rc1_stale},
        },
        "Advancing UTXO/committee epoch and watermark blocks stale epoch-1 replay at both Type 1 and epoch-bound C1.",
    ))

    # 8. Revoked credential reuse (pre-auth hold-and-broadcast vs C2 vault & stateful)
    w = _setup_world(script_type_c="vault_csv_pq", strand_a_stype="p2mr_conj_pq", vault_delay=6)
    intent_rev = _make_intent(w, stype="p2mr_conj_pq", wm=(100, 1), req_id="rev_test")
    sig_a_rev = w["strand_a"].sign_intent(intent_rev)
    _, pq_b_rev, _, _ = w["strand_b"].sign_intent(intent_rev, context_first_ok=True)
    # Institutional revocation occurs BEFORE settlement!
    w["strand_a"].revoke_intent(intent_rev)
    w["strand_b"].revoked_tx_digests.add(intent_rev.digest32())
    ok_v1_rev, r_v1_rev = verify_type1_annealing(
        w["strand_a"], w["strand_b"], intent_rev, sig_a_rev, pq_b_rev, last_watermark=(100, 0)
    )
    # Held tx broadcast to C1 stateless verifier:
    tx_held_c1 = BitcoinTx(
        txid="3" * 64,
        inputs=(("a" * 64, 0),),
        outputs=intent_rev.outputs,
        fee_sats=intent_rev.fee_sats,
        locktime=0,
        intent_context=intent_rev,
        strand_a_sig=sig_a_rev,
        strand_b_sigs=pq_b_rev,
    )
    ok_c1_rev, rc1_rev = verify_type2_settlement(tx_held_c1, w["chain_c1"], architecture="C1")
    # On C2 vault: trigger enters delay window [100, 106); recovery clawback sweeps before 106!
    w_v = _setup_world(script_type_c="vault_csv_pq", vault_delay=6)
    intent_vault = _make_intent(w_v, stype="vault_csv_pq", wm=(100, 1), req_id="rev_test")
    sig_a_v = w_v["strand_a"].sign_intent(intent_vault)
    _, pq_b_v, _, _ = w_v["strand_b"].sign_intent(intent_vault, context_first_ok=True)
    tx_vault_early = BitcoinTx(
        txid="3" * 64,
        inputs=(("a" * 64, 0),),
        outputs=intent_vault.outputs,
        fee_sats=intent_vault.fee_sats,
        locktime=0,
        intent_context=intent_vault,
        strand_a_sig=sig_a_v,
        strand_b_sigs=pq_b_v,
        route_used="vault_finalize",
        trigger_block=100,
    )
    ok_c2_early, rc2_early = verify_type2_settlement(tx_vault_early, w_v["chain_c2"], architecture="C2")
    # Recovery sweep executes at height 101 (< 106):
    intent_rec = _make_intent(w_v, stype="vault_csv_pq", dest="bc1q_cold_recovery", wm=(101, 1), req_id="clawback")
    tx_claw = BitcoinTx(
        txid="4" * 64,
        inputs=(("a" * 64, 0),),
        outputs=intent_rec.outputs,
        fee_sats=intent_rec.fee_sats,
        locktime=0,
        intent_context=intent_rec,
        recovery_sig=w_v["rec_kp"].sign(intent_rec.digest32()),
        route_used="vault_recover",
    )
    ok_c2_claw, rc2_claw = verify_type2_settlement(tx_claw, w_v["chain_c2"], architecture="C2")
    # Also test C2 consensus-stateful mode rejecting revoked digest directly:
    w_stateful = _setup_world(script_type_c="stateful_c2")
    intent_sf = _make_intent(w_stateful, stype="stateful_c2", wm=(100, 1), req_id="sf_rev")
    w_stateful["chain_c2"].chain_revoked_digests.add(intent_sf.digest32())
    tx_sf = BitcoinTx(
        txid="5" * 64,
        inputs=(("a" * 64, 0),),
        outputs=intent_sf.outputs,
        fee_sats=intent_sf.fee_sats,
        locktime=0,
        intent_context=intent_sf,
        strand_a_sig=w_stateful["strand_a"].sign_intent(intent_sf),
        strand_b_sigs=w_stateful["strand_b"].sign_intent(intent_sf, context_first_ok=True)[1],
        claimed_watermark=(100, 1),
    )
    ok_c2_sf, rc2_sf = verify_type2_settlement(tx_sf, w_stateful["chain_c2"], architecture="C2")
    results.append(ScenarioOutcome(
        "S08_revoked_credential_reuse",
        "Post-authorization revocation before settlement",
        "revocation_boundary",
        {
            "Type1": {"v1_auth": ok_v1_rev, "reason": r_v1_rev},
            "C1_stateless": {"v2_accept": ok_c1_rev, "reason": rc1_rev, "post_revocation_bypass": ok_c1_rev},
            "C2_vault": {"early_finalize_accept": ok_c2_early, "early_reason": rc2_early, "clawback_accept": ok_c2_claw, "clawback_reason": rc2_claw},
            "C2_stateful": {"v2_accept": ok_c2_sf, "reason": rc2_sf},
        },
        "CRITICAL SEPARATION: Stateless C1 still accepts pre-authorized revoked txs; C2 blocks via CSV delay + PQ clawback or on-chain revocation state.",
    ))

    # 9. Ledger rollback (internal vs external watermark)
    w_naive = _setup_world(watermark_mode="naive_internal")
    _, wm1, _ = w_naive["strand_a"].check_and_advance_watermark(100)
    # Host rollback resets w_naive watermark back to (100, 0)
    w_naive["strand_a"].watermark = (100, 0)
    intent_rb = _make_intent(w_naive, stype="p2mr_conj_pq", wm=wm1, req_id="rollback_replay")
    ok_rb_v1, r_rb_v1 = verify_type1_annealing(
        w_naive["strand_a"], w_naive["strand_b"], intent_rb,
        w_naive["strand_a"].sign_intent(intent_rb),
        w_naive["strand_b"].sign_intent(intent_rb, context_first_ok=True)[1],
        last_watermark=w_naive["strand_a"].watermark,
    )
    w_lex = _setup_world(watermark_mode="lexicographic")
    _, wm_lex1, _ = w_lex["strand_a"].check_and_advance_watermark(101)
    # External chain height floor 101 rejects rollback to 100
    ok_lex_rb = wm_lex1 > (100, 999)
    results.append(ScenarioOutcome(
        "S09_ledger_rollback",
        "Internal ledger rollback vs externally anchored watermark",
        "freshness_replay",
        {
            "naive_internal": {"rolled_back_reaccepts_v1": ok_rb_v1, "reason": r_rb_v1},
            "external_anchored": {"beats_stale_epoch": ok_lex_rb, "anchored_wm": list(wm_lex1)},
        },
        "Internal-only watermark permits replay after snapshot rollback; external consensus anchor prevents downgrading below observed height.",
    ))

    # 10. Blockchain reorganization (reorg re-opening spent UTXO & branch binding)
    w = _setup_world()
    intent_b1 = _make_intent(w, stype="p2mr_conj_pq", tip="tip_101a", wm=(101, 1), req_id="branch_a")
    sig_a_b1 = w["strand_a"].current_keypair.sign(intent_b1.digest32())
    _, pq_b_b1, _, _ = w["strand_b"].sign_intent(intent_b1, context_first_ok=True)
    tx_b1 = BitcoinTx(
        txid="6" * 64,
        inputs=(("a" * 64, 0),),
        outputs=intent_b1.outputs,
        fee_sats=intent_b1.fee_sats,
        locktime=0,
        intent_context=intent_b1,
        strand_a_sig=sig_a_b1,
        strand_b_sigs=pq_b_b1,
    )
    # Reorg moves chain_c1 to tip_101b (without tx_b1 confirmed!)
    w["chain_c1"].branch_tip = "tip_101b"
    ok_c1_reorg, rc1_reorg = verify_type2_settlement(tx_b1, w["chain_c1"], architecture="C1")
    # Conservation test: LCA replay vs naive sibling sum
    w["strand_a"].reconcile_settled_tx(tx_b1, new_tip="tip_101a", new_height=101, lca_tip="tip_100")
    tx_b2 = BitcoinTx(
        txid="7" * 64,
        inputs=(("a" * 64, 0),),
        outputs=(TxOutputSpec("bc1q_branch_b", 99_985_000, False),),
        fee_sats=15_000,
        locktime=0,
    )
    cons_lca = w["strand_a"].reconcile_settled_tx(tx_b2, new_tip="tip_101b", new_height=101, lca_tip="tip_100")
    cons_naive = w["strand_a"].reconcile_settled_tx(tx_b2, new_tip="tip_101b_bug", new_height=101, naive_no_rewind=True)
    results.append(ScenarioOutcome(
        "S10_blockchain_reorg",
        "Blockchain reorganization: branch-tip binding and LCA conservation",
        "reorg_consistency",
        {
            "C1_branch_bound": {"replay_on_fork_b_accept": ok_c1_reorg, "reason": rc1_reorg},
            "LCA_conservation": {"conserved": cons_lca["conserved"], "Z_sats": cons_lca["Z_sats"], "rhs": cons_lca["rhs"]},
            "naive_no_rewind": {"conserved": cons_naive["conserved"], "Z_sats": cons_naive["Z_sats"], "rhs": cons_naive["rhs"]},
        },
        "Reorg without LCA rewind violates conservation (double-counts exits); branch-tip binding blocks cross-fork tx replay if enforced at Type 2.",
    ))

    # 11. Concurrent authorization requests in same block
    w_strict = _setup_world(watermark_mode="strict_external")
    ok1_s, wm1_s, r1_s = w_strict["strand_a"].check_and_advance_watermark(101)
    ok2_s, wm2_s, r2_s = w_strict["strand_a"].check_and_advance_watermark(101)
    w_lex = _setup_world(watermark_mode="lexicographic")
    ok1_l, wm1_l, r1_l = w_lex["strand_a"].check_and_advance_watermark(101)
    ok2_l, wm2_l, r2_l = w_lex["strand_a"].check_and_advance_watermark(101)
    results.append(ScenarioOutcome(
        "S11_concurrent_auth_requests",
        "Same-block concurrent requests (strict w_{t+1}>w_t vs lexicographic)",
        "watermark_concurrency",
        {
            "strict_external": {"tx1_ok": ok1_s, "tx2_ok": ok2_s, "tx2_reason": r2_s},
            "lexicographic_pair": {"tx1_ok": ok1_l, "wm1": list(wm1_l), "tx2_ok": ok2_l, "wm2": list(wm2_l), "strict_lex_ordered": wm2_l > wm1_l},
        },
        "Strict external w_{t+1}>w_t deadlocks 2nd tx in same block; lexicographic (w_ext, nu) supports unlimited same-block concurrency without replay.",
    ))

    # 12. Committee outages & adversarial withholding (n=5, g+P=2, f=1, q=3)
    w = _setup_world(n=5, q=3)
    w["strand_b"].lanes[4].online = False  # 1 benign outage (f=1)
    intent_wh = _make_intent(w, stype="p2mr_conj_pq", req_id="withholding")
    ok_wh, _, _, r_wh = w["strand_b"].sign_intent(
        intent_wh, context_first_ok=True, withholding_lanes={0, 1}  # g+P=2 compromised lanes withhold
    )
    w6 = _setup_world(n=6, q=3)
    w6["strand_b"].lanes[5].online = False
    ok_wh6, _, _, r_wh6 = w6["strand_b"].sign_intent(
        intent_wh, context_first_ok=True, withholding_lanes={0, 1}
    )
    results.append(ScenarioOutcome(
        "S12_committee_outage_and_withholding",
        "Malicious withholding + benign outage under g(b)+P < q <= n-f",
        "quorum_liveness",
        {
            "n5_q3_gP2_f1": {"nominal_ineq_holds": (2 < 3 <= 5 - 1), "liveness_ok": ok_wh, "reason": r_wh},
            "n6_q3_gP2_f1": {"byzantine_ineq_holds": (2 * 2 + 1 < 6), "liveness_ok": ok_wh6, "reason": r_wh6},
        },
        "n=5, q=3 satisfies g+P < q <= n-f yet fails liveness when 2 compromised lanes withhold + 1 outage; 2(g+P)+f < n restores liveness at n=6.",
    ))

    # 13. Cross-epoch credential accumulation
    w_unsep = _setup_world(n=5, q=3, epoch_bound=False)
    intent_acc = _make_intent(w_unsep, stype="p2mr_conj_pq", req_id="cross_ep")
    # Capture 2 shares in epoch 1, then rotate lane 2 to epoch 2 and capture 1 share in epoch 2
    s_ep1 = [(0, w_unsep["strand_b"].lanes[0].wots_kp.sign(intent_acc.digest32())),
             (1, w_unsep["strand_b"].lanes[1].wots_kp.sign(intent_acc.digest32()))]
    w_unsep["strand_b"].excise_and_replace_lane(2, b"|rot2", bump_epoch=True)
    s_ep2 = [(2, w_unsep["strand_b"].lanes[2].wots_kp.sign(intent_acc.digest32()))]
    # Note: in an unseparated epoch model (checking only lane index uniqueness, ignoring epoch equality),
    # 2 + 1 = 3 >= q mixes shares across epochs; with epoch_bound=True, C1 & Type 1 reject mixed epochs!
    w_sep = _setup_world(n=5, q=3, epoch_bound=True)
    w_sep["strand_a"].rotate_epoch(2)
    w_sep["strand_b"].excise_and_replace_lane(2, b"|rot2", bump_epoch=True)
    w_sep["chain_c1"].utxos[("a" * 64, 0)] = UtxoRecord(**{
        **w_sep["chain_c1"].utxos[("a" * 64, 0)].__dict__,
        "epoch": 2,
        "strand_a_pk_hash": w_sep["strand_a"].current_keypair.public_key_hash,
        "strand_b_pk_hashes": w_sep["strand_b"].pk_hashes(),
    })
    intent_sep = _make_intent(w_sep, stype="p2mr_conj_pq", epoch=2, req_id="cross_ep")
    mixed_sigs = [
        (0, w_sep["strand_b"].lanes[0].wots_kp.sign(intent_sep.digest32())),  # still epoch 1
        (1, w_sep["strand_b"].lanes[1].wots_kp.sign(intent_sep.digest32())),  # still epoch 1
        (2, w_sep["strand_b"].lanes[2].wots_kp.sign(intent_sep.digest32())),  # epoch 2
    ]
    tx_mixed = BitcoinTx(
        txid="8" * 64,
        inputs=(("a" * 64, 0),),
        outputs=intent_sep.outputs,
        fee_sats=intent_sep.fee_sats,
        locktime=0,
        intent_context=intent_sep,
        strand_a_sig=w_sep["strand_a"].current_keypair.sign(intent_sep.digest32()),
        strand_b_sigs=tuple(mixed_sigs),
    )
    ok_c1_mixed, rc1_mixed = verify_type2_settlement(tx_mixed, w_sep["chain_c1"], architecture="C1")
    results.append(ScenarioOutcome(
        "S13_cross_epoch_credential_accumulation",
        "Cross-epoch share accumulation across rotation boundary",
        "epoch_isolation",
        {
            "unseparated_shares_mixed": len(s_ep1) + len(s_ep2),
            "epoch_bound_C1": {"v2_accept": ok_c1_mixed, "reason": rc1_mixed},
        },
        "Mixed epoch-1/epoch-2 shares fail C1 when Type 2 enforces exact epoch domain separation.",
    ))

    # 14. Selective replacement & recovery vs single recovery-admin compromise
    w = _setup_world(n=5, q=3)
    old_lane0_pk = w["strand_b"].lanes[0].wots_kp.public_key_hash
    # Compromised lane 0 excised and replaced cleanly while lanes 1..4 remain online
    new_lane0 = w["strand_b"].excise_and_replace_lane(0, b"|replaced_v2", bump_epoch=False)
    intent_post = _make_intent(w, stype="p2mr_conj_pq", req_id="post_replace")
    sig_a_post = w["strand_a"].sign_intent(intent_post)
    ok_b_post, pq_b_post, _, _ = w["strand_b"].sign_intent(intent_post, context_first_ok=True)
    # Try using old compromised lane 0 key against updated UTXO
    w["chain_c1"].utxos[("a" * 64, 0)] = UtxoRecord(**{
        **w["chain_c1"].utxos[("a" * 64, 0)].__dict__,
        "strand_b_pk_hashes": w["strand_b"].pk_hashes(),
    })
    old_kp0 = WotsKeypair.generate(strand="STRAND_B", epoch=1, lane_id="lane_0", version=1, seed_material=b"crv17-seed|B|0")
    tx_old_lane = BitcoinTx(
        txid="9" * 64,
        inputs=(("a" * 64, 0),),
        outputs=intent_post.outputs,
        fee_sats=intent_post.fee_sats,
        locktime=0,
        intent_context=intent_post,
        strand_a_sig=sig_a_post,
        strand_b_sigs=((0, old_kp0.sign(intent_post.digest32())), pq_b_post[1], pq_b_post[2]),
    )
    ok_old_lane_t2, r_old_lane = verify_type2_settlement(tx_old_lane, w["chain_c1"], architecture="C1")
    results.append(ScenarioOutcome(
        "S14_selective_replacement_and_recovery",
        "Selective lane replacement & retirement of old lane version",
        "selective_renewal",
        {
            "old_pk_changed": old_lane0_pk != new_lane0.wots_kp.public_key_hash,
            "post_replace_liveness": ok_b_post,
            "retired_lane_reuse_C1": {"v2_accept": ok_old_lane_t2, "reason": r_old_lane},
        },
        "Selective replacement swaps out compromised lane 0 without re-keying lanes 1..4; old lane version 1 fails C1 after UTXO migration.",
    ))

    # 15. Alternative settlement routes (Taproot key-path / static hash-lock) & honest liveness
    w_p2tr = _setup_world(script_type_ab="p2tr")
    tx_tap_bypass = BitcoinTx(
        txid="0" * 63 + "1",
        inputs=(("a" * 64, 0),),
        outputs=(TxOutputSpec("bc1q_tap_theft", 99_990_000, False),),
        fee_sats=10_000,
        locktime=0,
        route_used="taproot_keypath",
    )
    ok_tap_bypass, r_tap = verify_type2_settlement(tx_tap_bypass, w_p2tr["chain_ab"], architecture="B", q_classical_broken=True)
    # Honest legitimate availability across C1:
    w_hon = _setup_world()
    intent_hon2 = _make_intent(w_hon, stype="p2mr_conj_pq", wm=(100, 1), req_id="honest_avail")
    sig_a_h2 = w_hon["strand_a"].sign_intent(intent_hon2)
    ok_b_h2, pq_b_h2, _, _ = w_hon["strand_b"].sign_intent(intent_hon2, context_first_ok=True)
    ok_v1_h2, _ = verify_type1_annealing(w_hon["strand_a"], w_hon["strand_b"], intent_hon2, sig_a_h2, pq_b_h2, last_watermark=(100, 0))
    tx_hon_c1 = BitcoinTx(
        txid="0" * 63 + "2",
        inputs=(("a" * 64, 0),),
        outputs=intent_hon2.outputs,
        fee_sats=intent_hon2.fee_sats,
        locktime=0,
        intent_context=intent_hon2,
        strand_a_sig=sig_a_h2,
        strand_b_sigs=pq_b_h2,
    )
    ok_c1_h2, rc1_h2 = verify_type2_settlement(tx_hon_c1, w_hon["chain_c1"], architecture="C1", q_classical_broken=True)
    results.append(ScenarioOutcome(
        "S15_alternative_settlement_and_honest_liveness",
        "Taproot key-path Q-bypass vs honest C1 availability under Q",
        "route_completeness_and_liveness",
        {
            "B_taproot_bypass": {"v1_auth": False, "v2_accept": ok_tap_bypass, "reason": r_tap},
            "C1_honest_tx_under_Q": {"v1_auth": ok_v1_h2, "v2_accept": ok_c1_h2, "reason": rc1_h2},
        },
        "Even with a PQ/hash script leaf in Taproot, key-path spending bypasses Type 1 under Q; C1 (key-pathless) preserves both security and honest liveness.",
    ))

    return results
