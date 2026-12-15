"""Automated tests and mutation checks for Phase 17."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.phase17.arch_models import (
    AuthenticatedChainAnchor,
    BitcoinTx,
    CanonicalIntent,
    ChainSettlementState,
    GovernedPolicySpec,
    MAX_LOCKTIME,
    MAX_MONEY_SATS,
    PerInputWitness,
    StrandALedgerPlane,
    StrandBCommittee,
    TxOutputSpec,
    UtxoRecord,
    verify_type1_annealing,
    verify_type2_settlement,
)
from experiments.phase17.exhaustive_audit import (
    cross_check_exposure_cohorts,
    enumerate_bounded_state_histories,
    enumerate_quorum_regimes,
    enumerate_root_dependency_closures,
)
from experiments.phase17.pq_primitives import (
    ManagedWotsSigner,
    MerkleWotsTree,
    WotsKeyReuseError,
    WotsKeypair,
    WotsPersistenceWAL,
    WotsSignature,
    ecdsa_sign_der,
    forge_wots_from_reused_key_signatures,
    forge_wots_from_two_signatures,
    schnorr_sign,
    schnorr_verify,
    sha256,
    taproot_tweak_priv,
    xonly_pubkey_from_priv,
)
from experiments.phase17.run_phase17 import run_all
from experiments.phase17.scenarios import run_all_scenarios


class TestPrimitives(unittest.TestCase):
    def test_wots_sign_verify_and_domain_separation(self) -> None:
        kp_a = WotsKeypair.generate(strand="STRAND_A", epoch=1, lane_id="ledger_A", version=1, seed_material=b"seedA")
        kp_b = WotsKeypair.generate(strand="STRAND_B", epoch=1, lane_id="lane_0", version=1, seed_material=b"seedA")
        msg = sha256(b"canonical-intent-1")
        sig_a = kp_a.sign(msg)
        self.assertTrue(
            sig_a.verify(
                msg,
                expected_strand="STRAND_A",
                expected_epoch=1,
                expected_lane_id="ledger_A",
                expected_version=1,
                expected_pk_hash=kp_a.public_key_hash,
            )
        )
        # Cross-strand replay MUST fail
        self.assertFalse(
            sig_a.verify(
                msg,
                expected_strand="STRAND_B",
                expected_epoch=1,
                expected_lane_id="lane_0",
                expected_version=1,
                expected_pk_hash=kp_b.public_key_hash,
            )
        )
        # Cross-epoch replay MUST fail
        self.assertFalse(
            sig_a.verify(
                msg,
                expected_strand="STRAND_A",
                expected_epoch=2,
                expected_lane_id="ledger_A",
                expected_version=1,
                expected_pk_hash=kp_a.public_key_hash,
            )
        )
        # Altered message MUST fail
        self.assertFalse(
            sig_a.verify(
                sha256(b"canonical-intent-2"),
                expected_strand="STRAND_A",
                expected_epoch=1,
                expected_lane_id="ledger_A",
                expected_version=1,
                expected_pk_hash=kp_a.public_key_hash,
            )
        )
        # Tampered node MUST fail
        bad_nodes = (b"\x00" * 32,) + sig_a.nodes[1:]
        bad_sig = WotsSignature(sig_a.strand, sig_a.epoch, sig_a.lane_id, sig_a.version, sig_a.public_key_hash, bad_nodes)
        self.assertFalse(
            bad_sig.verify(
                msg,
                expected_strand="STRAND_A",
                expected_epoch=1,
                expected_lane_id="ledger_A",
                expected_version=1,
                expected_pk_hash=kp_a.public_key_hash,
            )
        )

    def test_secp256k1_schnorr_and_ecdsa(self) -> None:
        sk = 0xABCDEF0123456789ABCDEF0123456789ABCDEF0123456789ABCDEF0123456789
        pk_x = xonly_pubkey_from_priv(sk)
        msg = sha256(b"bip340-test")
        sig = schnorr_sign(msg, sk)
        self.assertTrue(schnorr_verify(msg, pk_x, sig))
        self.assertFalse(schnorr_verify(sha256(b"tampered"), pk_x, sig))
        q_sk, q_x, _ = taproot_tweak_priv(sk, sha256(b"tapleaf"))
        sig_q = schnorr_sign(msg, q_sk)
        self.assertTrue(schnorr_verify(msg, q_x, sig_q))
        der = ecdsa_sign_der(msg, sk)
        self.assertEqual(der[0], 0x30)

    def test_wots_lifecycle_and_reuse_forgery(self) -> None:
        kp = WotsKeypair.generate(strand="STRAND_A", epoch=1, lane_id="ledger_A", version=2, seed_material=b"reuse-seed")
        signer = ManagedWotsSigner(kp)
        d1 = sha256(b"msg-1")
        d2 = sha256(b"msg-2")
        s1 = signer.sign_once(d1)
        self.assertTrue(
            s1.verify(
                d1,
                expected_strand="STRAND_A",
                expected_epoch=1,
                expected_lane_id="ledger_A",
                expected_version=2,
                expected_pk_hash=kp.public_key_hash,
            )
        )
        with self.assertRaises(WotsKeyReuseError):
            signer.sign_once(d2)

        # MerkleWotsTree enforces finite sequential single-use leaves
        tree = MerkleWotsTree(strand="STRAND_A", epoch=1, lane_id="ledger_A", version=1, seed_material=b"tree-seed", height=2)
        for k in range(4):
            d = sha256(f"leaf-{k}".encode())
            msig = tree.sign_next(d)
            self.assertEqual(msig.leaf_idx, k)
            self.assertTrue(
                msig.verify(
                    d,
                    expected_strand="STRAND_A",
                    expected_epoch=1,
                    expected_lane_id="ledger_A",
                    expected_version=1,
                    expected_merkle_root=tree.merkle_root,
                    expected_height=2,
                )
            )
        with self.assertRaises(WotsKeyReuseError):
            tree.sign_next(sha256(b"overflow"))

        # Scaled k=2 two-signature forgery and full 67-chain reuse forgery without secret_seed
        res_scaled = forge_wots_from_two_signatures(("STRAND_A", 1, "ledger_A", 2, kp.public_key_hash))
        self.assertTrue(res_scaled["scaled_two_sig_forged_valid"])
        pairs = [(sha256(f"full-{k}".encode()), kp.sign(sha256(f"full-{k}".encode()))) for k in range(24)]
        cand, forged = forge_wots_from_reused_key_signatures(pairs)
        self.assertTrue(
            forged.verify(
                cand,
                expected_strand="STRAND_A",
                expected_epoch=1,
                expected_lane_id="ledger_A",
                expected_version=2,
                expected_pk_hash=kp.public_key_hash,
            )
        )

    def test_canonical_vs_partial_intent_digest(self) -> None:
        i1 = CanonicalIntent(
            "D", "regtest", "p", 1, 100, 1, "tip",
            (("a" * 64, 0, 1000, "p2mr_conj_pq"),),
            (TxOutputSpec("dest1", 900), TxOutputSpec("chg", 90, True)),
            10, 0, "r1",
        )
        i2 = CanonicalIntent(
            "D", "regtest", "p", 1, 100, 1, "tip",
            (("a" * 64, 0, 1000, "p2mr_conj_pq"),),
            (TxOutputSpec("dest1", 900), TxOutputSpec("attacker", 50, False)),
            50, 0, "r1",
        )
        self.assertNotEqual(i1.digest32(), i2.digest32())
        self.assertEqual(i1.partial_ambiguous_digest32(), i2.partial_ambiguous_digest32())


class TestHardeningObligations(unittest.TestCase):
    """Targeted regression tests for Phase 17B release-candidate hardening obligations."""

    def test_malformed_inputs_money_locktime_thresholds_and_routes(self) -> None:
        sa = StrandALedgerPlane(policy_digest="polH1", seed_material=b"h1A")
        sb = StrandBCommittee(n=3, q=2, lane_roots=[frozenset({f"r{i}"}) for i in range(3)], seed_material=b"h1B")
        with self.assertRaises(ValueError):
            StrandBCommittee(n=3, q=0, lane_roots=[frozenset({"r0"}), frozenset({"r1"}), frozenset({"r2"})], seed_material=b"badq0")
        with self.assertRaises(ValueError):
            StrandBCommittee(n=3, q=4, lane_roots=[frozenset({"r0"}), frozenset({"r1"}), frozenset({"r2"})], seed_material=b"badq4")

        u = UtxoRecord(
            txid="11" * 32,
            vout=0,
            amount_sats=100_000,
            script_type="p2mr_conj_pq",
            classical_pubkeys_xonly=sb.classical_pubkeys(),
            strand_a_pk_hash=sa.current_tree.public_key_hash,
            strand_b_pk_hashes=sb.pk_hashes(),
            strand_b_threshold=2,
            epoch=1,
        )
        chain = ChainSettlementState(block_height=100, branch_tip="tip_h1", utxos={(u.txid, u.vout): u})

        base_intent = CanonicalIntent(
            "D", "regtest", "polH1", 1, 100, 1, "tip_h1",
            ((u.txid, 0, u.amount_sats, u.script_type),),
            (TxOutputSpec("dest_h1", 90_000, False),),
            10_000, 0, "h1_base",
        )
        sig_a = sa.sign_intent(base_intent)
        _, pq_b, cl_b, _ = sb.sign_intent(base_intent, context_first_ok=True)
        valid_tx = BitcoinTx(
            txid="22" * 32,
            inputs=((u.txid, 0),),
            outputs=base_intent.outputs,
            fee_sats=10_000,
            locktime=0,
            intent_context=base_intent,
            classical_sigs=cl_b,
            strand_a_sig=sig_a,
            strand_b_sigs=pq_b,
        )

        # Unsupported architecture and route identifiers
        ok_arch, r_arch = verify_type2_settlement(valid_tx, chain, architecture="XYZ")
        self.assertFalse(ok_arch)
        self.assertIn("architecture", r_arch)
        bad_route_tx = BitcoinTx(**{**valid_tx.__dict__, "route_used": "vault_recover"})
        ok_rt, r_rt = verify_type2_settlement(bad_route_tx, chain, architecture="C1")
        self.assertFalse(ok_rt)
        self.assertIn("route", r_rt)

        # Duplicate inputs
        dup_intent = CanonicalIntent(
            "D", "regtest", "polH1", 1, 100, 2, "tip_h1",
            ((u.txid, 0, u.amount_sats, u.script_type), (u.txid, 0, u.amount_sats, u.script_type)),
            (TxOutputSpec("dest_h1", 90_000, False),),
            10_000, 0, "h1_dup",
        )
        sig_a_dup = sa.sign_intent(dup_intent)
        _, pq_b_dup, cl_b_dup, _ = sb.sign_intent(dup_intent, context_first_ok=True)
        dup_tx = BitcoinTx(
            txid="23" * 32,
            inputs=((u.txid, 0), (u.txid, 0)),
            outputs=dup_intent.outputs,
            fee_sats=10_000,
            locktime=0,
            intent_context=dup_intent,
            classical_sigs=cl_b_dup,
            strand_a_sig=sig_a_dup,
            strand_b_sigs=pq_b_dup,
        )
        ok_dup, r_dup = verify_type2_settlement(dup_tx, chain, architecture="C1")
        self.assertFalse(ok_dup)
        self.assertEqual(r_dup, "duplicate_input")

        # Invalid monetary outputs (<= 0 and > MAX_MONEY_SATS), invalid locktime and tx_version
        for bad_amt in (0, MAX_MONEY_SATS + 1):
            bad_out_tx = BitcoinTx(**{**valid_tx.__dict__, "outputs": (TxOutputSpec("dest_h1", bad_amt, False),)})
            ok_amt, _ = verify_type2_settlement(bad_out_tx, chain, architecture="C1")
            self.assertFalse(ok_amt)
        for bad_lt in (-1, MAX_LOCKTIME + 1):
            bad_lt_tx = BitcoinTx(**{**valid_tx.__dict__, "locktime": bad_lt})
            ok_lt, _ = verify_type2_settlement(bad_lt_tx, chain, architecture="C1")
            self.assertFalse(ok_lt)
        bad_ver_tx = BitcoinTx(**{**valid_tx.__dict__, "tx_version": 0})
        ok_ver, _ = verify_type2_settlement(bad_ver_tx, chain, architecture="C1")
        self.assertFalse(ok_ver)

        # Malformed UTXO threshold (0 and > len(strand_b_pk_hashes))
        for bad_q in (0, 5):
            bad_u = UtxoRecord(**{**u.__dict__, "strand_b_threshold": bad_q})
            bad_chain = ChainSettlementState(block_height=100, branch_tip="tip_h1", utxos={(bad_u.txid, bad_u.vout): bad_u})
            ok_q, _ = verify_type2_settlement(valid_tx, bad_chain, architecture="C1")
            self.assertFalse(ok_q)

    def test_heterogeneous_input_policy_collapse_and_authenticated_transition(self) -> None:
        sa = StrandALedgerPlane(policy_digest="polH2", seed_material=b"h2A", branch_tip="tip_h2", height=120)
        sb = StrandBCommittee(n=3, q=2, lane_roots=[frozenset({f"r{i}"}) for i in range(3)], seed_material=b"h2B")
        rec_kp = MerkleWotsTree(strand="RECOVERY", epoch=1, lane_id="rec", version=1, seed_material=b"recH2", height=3)
        u1 = UtxoRecord(
            txid="31" * 32, vout=0, amount_sats=60_000, script_type="p2mr_conj_pq",
            classical_pubkeys_xonly=sb.classical_pubkeys(),
            strand_a_pk_hash=sa.current_tree.public_key_hash,
            strand_b_pk_hashes=sb.pk_hashes(),
            strand_b_threshold=2, epoch=1,
        )
        u2 = UtxoRecord(
            txid="32" * 32, vout=0, amount_sats=50_000, script_type="vault_csv_pq",
            classical_pubkeys_xonly=sb.classical_pubkeys(),
            strand_a_pk_hash=sa.current_tree.public_key_hash,
            strand_b_pk_hashes=sb.pk_hashes(),
            strand_b_threshold=2, epoch=1,
            vault_delay_blocks=6,
            vault_stage="triggered",
            triggered_at_height=110,
            recovery_pk_hash=rec_kp.public_key_hash,
            recovery_dest="bc1q_cold_vault_h2",
        )
        chain = ChainSettlementState(
            block_height=120,
            branch_tip="tip_h2",
            utxos={(u1.txid, 0): u1, (u2.txid, 0): u2},
        )
        sa.history_snapshots[sa.active_tip].utxos.update({(u1.txid, 0): u1, (u2.txid, 0): u2})
        in_specs = ((u1.txid, 0, 60_000, u1.script_type), (u2.txid, 0, 50_000, u2.script_type))

        def _build_signed_tx(outputs: tuple, req_id: str) -> BitcoinTx:
            intent = CanonicalIntent(
                "D", "regtest", "polH2", 1, 120, 1, "tip_h2",
                in_specs, outputs, 10_000, 0, req_id,
            )
            sig_a = sa.sign_intent(intent)
            _, pq_b, cl_b, _ = sb.sign_intent(intent, context_first_ok=True)
            _, pq_b2, cl_b2, _ = sb.sign_intent(intent, context_first_ok=True)
            sa2 = sa.sign_intent(intent)
            return BitcoinTx(
                txid="33" * 32,
                inputs=((u1.txid, 0), (u2.txid, 0)),
                outputs=outputs,
                fee_sats=10_000,
                locktime=0,
                intent_context=intent,
                classical_sigs=cl_b,
                strand_a_sig=sig_a,
                strand_b_sigs=pq_b,
                per_input_witnesses=(
                    PerInputWitness(classical_sigs=cl_b, strand_a_sig=sig_a, strand_b_sigs=pq_b, route_used="conjunctive"),
                    PerInputWitness(classical_sigs=cl_b2, strand_a_sig=sa2, strand_b_sigs=pq_b2, route_used="vault_finalize"),
                ),
            )

        # 1) Governed change output with omitted target_policy on heterogeneous inputs MUST fail (no first_in collapse)
        tx_no_pol = _build_signed_tx((TxOutputSpec("chg_h2", 100_000, is_governed_change=True, target_policy=None),), "no_pol")
        ok_no_pol, r_no_pol = verify_type2_settlement(tx_no_pol, chain, architecture="C2")
        self.assertFalse(ok_no_pol)
        self.assertEqual(r_no_pol, "heterogeneous_input_policy_requires_explicit_output_policy")

        # 2) Downgrading target_policy that strips vault protection MUST fail
        downgrade_pol = GovernedPolicySpec(
            script_type="p2mr_conj_pq",
            epoch=1,
            classical_pubkeys_xonly=sb.classical_pubkeys(),
            strand_a_pk_hash=sa.current_tree.public_key_hash,
            strand_b_pk_hashes=sb.pk_hashes(),
            strand_b_threshold=2,
        )
        tx_down = _build_signed_tx((TxOutputSpec("chg_h2", 100_000, is_governed_change=True, target_policy=downgrade_pol),), "down_pol")
        ok_down, r_down = verify_type2_settlement(tx_down, chain, architecture="C2")
        self.assertFalse(ok_down)
        self.assertIn("vault", r_down)

        # 3) Non-downgrade authenticated target_policy MUST succeed and persist target_policy (not u1's policy)
        upgrade_pol = GovernedPolicySpec(
            script_type="vault_csv_pq",
            epoch=2,
            classical_pubkeys_xonly=sb.classical_pubkeys(),
            strand_a_pk_hash=sa.current_tree.public_key_hash,
            strand_b_pk_hashes=sb.pk_hashes(),
            strand_b_threshold=3,
            vault_delay_blocks=8,
            recovery_pk_hash=rec_kp.public_key_hash,
            recovery_dest="bc1q_cold_vault_h2",
        )
        tx_up = _build_signed_tx((TxOutputSpec("chg_h2", 100_000, is_governed_change=True, target_policy=upgrade_pol),), "up_pol")
        ok_up, r_up = chain.apply_tx(tx_up, architecture="C2")
        self.assertTrue(ok_up, r_up)
        created = chain.utxos[("33" * 32, 0)]
        self.assertEqual(created.script_type, "vault_csv_pq")
        self.assertEqual(created.strand_b_threshold, 3)
        self.assertEqual(created.vault_delay_blocks, 8)
        self.assertEqual(created.epoch, 2)

    def test_external_watermark_anchoring(self) -> None:
        sa = StrandALedgerPlane(policy_digest="polH3", seed_material=b"h3A", branch_tip="tip_h3")
        sb = StrandBCommittee(n=3, q=2, lane_roots=[frozenset({f"r{i}"}) for i in range(3)], seed_material=b"h3B")
        anchor = AuthenticatedChainAnchor(block_height=100, branch_tip="tip_h3", chain_watermark=(100, 1))
        ok_fut, _, r_fut = sa.check_and_advance_watermark(105, chain_anchor=anchor)
        self.assertFalse(ok_fut)
        self.assertIn("anchor", r_fut)
        ok_cur, _, _ = sa.check_and_advance_watermark(100, chain_anchor=anchor)
        self.assertTrue(ok_cur)

        intent_future = CanonicalIntent(
            "D", "regtest", "polH3", 1, 105, 1, "tip_h3",
            (("41" * 32, 0, 50_000, "stateful_c2"),),
            (TxOutputSpec("dest_h3", 40_000, False),),
            10_000, 0, "h3_fut",
        )
        sa2 = StrandALedgerPlane(policy_digest="polH3", seed_material=b"h3A2", branch_tip="tip_h3")
        u_h3 = UtxoRecord(
            txid="41" * 32,
            vout=0,
            amount_sats=50_000,
            script_type="stateful_c2",
            classical_pubkeys_xonly=sb.classical_pubkeys(),
            strand_a_pk_hash=sa2.current_tree.public_key_hash,
            strand_b_pk_hashes=sb.pk_hashes(),
            strand_b_threshold=2,
            epoch=1,
        )
        sa2.history_snapshots[sa2.active_tip].utxos[(u_h3.txid, 0)] = u_h3
        sig_a = sa2.sign_intent(intent_future)
        _, pq_b, _, _ = sb.sign_intent(intent_future, context_first_ok=True)
        sa2.approved_intents[intent_future.digest32()] = intent_future
        ok_v1, r_v1 = verify_type1_annealing(
            sa2, sb, intent_future, sig_a, pq_b,
            last_watermark=(100, 0), chain_anchor=anchor,
        )
        self.assertFalse(ok_v1)
        self.assertIn("anchor", r_v1)

        intent_bad_branch = CanonicalIntent(
            "D", "regtest", "polH3", 1, 100, 2, "wrong_tip",
            (("41" * 32, 0, 50_000, "stateful_c2"),),
            (TxOutputSpec("dest_h3", 40_000, False),),
            10_000, 0, "h3_br",
        )
        sig_a_br = sa2.sign_intent(intent_bad_branch)
        _, pq_b_br, _, _ = sb.sign_intent(intent_bad_branch, context_first_ok=True)
        sa2.approved_intents[intent_bad_branch.digest32()] = intent_bad_branch
        ok_br, r_br = verify_type1_annealing(
            sa2, sb, intent_bad_branch, sig_a_br, pq_b_br,
            last_watermark=(100, 0), chain_anchor=anchor,
        )
        self.assertFalse(ok_br)
        self.assertIn("branch", r_br)

    def test_wots_wal_persistence_crash_orphan_and_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            wal_path = Path(td) / "wots.wal.json"
            wal = WotsPersistenceWAL(wal_path=wal_path)
            tree = MerkleWotsTree(
                strand="STRAND_B", epoch=1, lane_id="lane_wal", version=1,
                height=3, seed_material=b"wal_seed", wal=wal,
            )
            snapshot_leaf0 = tree.export_state()
            s0 = tree.sign_next(sha256(b"m0"))
            self.assertEqual(s0.leaf_idx, 0)
            self.assertEqual(wal.durable_next_leaf(tree.merkle_root), 1)

            # Simulate crash after durable WAL reservation before signature release
            with self.assertRaises(RuntimeError):
                tree.sign_next(sha256(b"m1_crash"), simulate_crash_after_wal_before_release=True)
            self.assertEqual(wal.durable_next_leaf(tree.merkle_root), 2)

            # Reopen WAL from disk and ensure leaf 1 is orphaned and next signature uses leaf 2
            wal_reopened = WotsPersistenceWAL(wal_path=wal_path)
            self.assertEqual(wal_reopened.durable_next_leaf(tree.merkle_root), 2)
            tree2 = MerkleWotsTree(
                strand="STRAND_B", epoch=1, lane_id="lane_wal", version=1,
                height=3, seed_material=b"wal_seed", wal=wal_reopened,
            )
            # Restoring stale snapshot without forward sync MUST be rejected against WAL
            with self.assertRaises(WotsKeyReuseError):
                tree2.restore_state(snapshot_leaf0, allow_wal_forward_sync=False)
            # Forward-sync restoration advances past burned + orphaned leaves to leaf 2
            tree2.restore_state(snapshot_leaf0, allow_wal_forward_sync=True)
            s2 = tree2.sign_next(sha256(b"m2"))
            self.assertEqual(s2.leaf_idx, 2)

    def test_recovery_governed_transition_and_history_reconciliation(self) -> None:
        sa0 = StrandALedgerPlane(policy_digest="polH5", seed_material=b"h5A")
        sb = StrandBCommittee(n=3, q=2, lane_roots=[frozenset({f"r{i}"}) for i in range(3)], seed_material=b"h5B")
        rec_tree = MerkleWotsTree(strand="RECOVERY", epoch=1, lane_id="recovery_0", version=1, height=3, seed_material=b"recH5")
        vault_u = UtxoRecord(
            txid="51" * 32, vout=0, amount_sats=200_000, script_type="vault_csv_pq",
            classical_pubkeys_xonly=sb.classical_pubkeys(),
            strand_a_pk_hash=sa0.current_tree.public_key_hash,
            strand_b_pk_hashes=sb.pk_hashes(),
            strand_b_threshold=2, epoch=1,
            vault_delay_blocks=6,
            recovery_pk_hash=rec_tree.public_key_hash,
            recovery_dest="bc1q_cold_custody_h5",
        )
        chain = ChainSettlementState(block_height=150, branch_tip="tip_h5", utxos={(vault_u.txid, 0): vault_u})

        # Unquarantined non-governed recovery output MUST be rejected
        bad_rec_intent = CanonicalIntent(
            "D", "regtest", "polH5", 1, 150, 1, "tip_h5",
            ((vault_u.txid, 0, 200_000, "vault_csv_pq"),),
            (TxOutputSpec("bc1q_cold_custody_h5", 190_000, is_governed_change=False),),
            10_000, 0, "rec_ungov",
        )
        tx_ungov = BitcoinTx(
            txid="52" * 32,
            inputs=((vault_u.txid, 0),),
            outputs=bad_rec_intent.outputs,
            fee_sats=10_000,
            locktime=0,
            intent_context=bad_rec_intent,
            recovery_sig=rec_tree.sign_next(bad_rec_intent.digest32()),
            route_used="vault_recover",
        )
        ok_ungov, r_ungov = verify_type2_settlement(tx_ungov, chain, architecture="C2")
        self.assertFalse(ok_ungov)
        self.assertIn("governed", r_ungov)

        # Governed recovery output succeeds on-chain and Quarantines output; Strand A flags UNAUTHORIZED until recovery governance approves
        rec_intent = CanonicalIntent(
            "D", "regtest", "polH5", 1, 150, 2, "tip_h5",
            ((vault_u.txid, 0, 200_000, "vault_csv_pq"),),
            (TxOutputSpec("bc1q_cold_custody_h5", 190_000, is_governed_change=True),),
            10_000, 0, "rec_gov",
        )
        tx_rec = BitcoinTx(
            txid="53" * 32,
            inputs=((vault_u.txid, 0),),
            outputs=rec_intent.outputs,
            fee_sats=10_000,
            locktime=0,
            intent_context=rec_intent,
            recovery_sig=rec_tree.sign_next(rec_intent.digest32()),
            route_used="vault_recover",
        )
        ok_rec, r_rec = chain.apply_tx(tx_rec, architecture="C2")
        self.assertTrue(ok_rec, r_rec)
        rec_utxo = chain.utxos[("53" * 32, 0)]
        self.assertTrue(rec_utxo.recovery_quarantined)

        # Reconcile BEFORE separate recovery authorization -> UNAUTHORIZED + discrepancy
        sa_unauth = StrandALedgerPlane(policy_digest="polH5", seed_material=b"h5A", initial_utxos=(vault_u,), branch_tip="tip_h5", height=150)
        reconcile_unauth = sa_unauth.reconcile_settled_tx(tx_rec, new_tip="tip_h5_1", new_height=151)
        self.assertEqual(reconcile_unauth["auth_classification"], "UNAUTHORIZED")
        self.assertTrue(reconcile_unauth["discrepancy"])

        # Reconcile AFTER separate recovery authorization -> V1_recovery + no discrepancy
        sa_auth = StrandALedgerPlane(policy_digest="polH5", seed_material=b"h5A", initial_utxos=(vault_u,), branch_tip="tip_h5", height=150)
        ok_auth_rec, r_auth_rec = sa_auth.authorize_recovery_intent(rec_intent, expected_recovery_dest="bc1q_cold_custody_h5")
        self.assertTrue(ok_auth_rec, r_auth_rec)
        reconcile_auth = sa_auth.reconcile_settled_tx(tx_rec, new_tip="tip_h5_1", new_height=151)
        self.assertEqual(reconcile_auth["auth_classification"], "V1_recovery")
        self.assertFalse(reconcile_auth["discrepancy"])


class TestComparativeScenariosAndEnumerations(unittest.TestCase):
    def test_all_20_scenarios(self) -> None:
        rows = {s.scenario_id: s.outcomes for s in run_all_scenarios()}
        self.assertEqual(len(rows), 20)
        self.assertTrue(rows["S01_classical_break_Q"]["A"]["bypassed"])
        self.assertTrue(rows["S01_classical_break_Q"]["B"]["bypassed"])
        self.assertTrue(rows["S01_classical_break_Q"]["B"]["discrepancy_detected"])
        self.assertTrue(rows["S01_classical_break_Q"]["B"]["conserved"])
        self.assertFalse(rows["S01_classical_break_Q"]["C1"]["bypassed"])
        self.assertFalse(rows["S01_classical_break_Q"]["C2"]["bypassed"])
        self.assertFalse(rows["S02_strand_a_only_compromise"]["C1"]["bypassed"])
        self.assertTrue(rows["S03_strand_b_only_compromise"]["B"]["bypassed"])
        self.assertFalse(rows["S03_strand_b_only_compromise"]["C1"]["bypassed"])
        self.assertTrue(rows["S04_shared_dependency_compromise"]["C1"]["compromised_within_b1"])
        self.assertTrue(rows["S05_unauthorized_tx_substitution"]["C1"]["substitution_blocked"])
        self.assertTrue(rows["S06_tx_intent_ambiguity"]["B"]["ambiguity_exploited"])
        self.assertTrue(rows["S06_tx_intent_ambiguity"]["C1"]["ambiguity_blocked"])
        self.assertEqual(rows["S02_strand_a_only_compromise"]["B"]["v1_reason"], "W_B_insufficient_valid_0_of_3")
        self.assertFalse(rows["S07_stale_authorization_and_replay"]["C1"]["v2_accept"])
        self.assertTrue(rows["S07_stale_authorization_and_replay"]["epoch2_liveness_preserved"])
        self.assertEqual(rows["S07_stale_authorization_and_replay"]["Type1"]["reason"], "F_stale_watermark")
        self.assertTrue(rows["S08_revoked_credential_reuse"]["C1_stateless"]["post_revocation_bypass"])
        self.assertEqual(rows["S08_revoked_credential_reuse"]["Type1"]["reason"], "R_revoked")
        self.assertFalse(rows["S08_revoked_credential_reuse"]["C2_vault"]["early_finalize_accept"])
        self.assertEqual(rows["S08_revoked_credential_reuse"]["C2_vault"]["early_reason"], "rejected_c2_vault_delay_not_elapsed")
        self.assertTrue(rows["S08_revoked_credential_reuse"]["C2_vault"]["clawback_accept"])
        self.assertFalse(rows["S08_revoked_credential_reuse"]["C2_stateful"]["v2_accept"])
        self.assertEqual(rows["S08_revoked_credential_reuse"]["C2_stateful"]["reason"], "rejected_c2_onchain_revoked")
        self.assertTrue(rows["S09_ledger_rollback"]["naive_internal"]["rolled_back_reaccepts_v1"])
        self.assertTrue(rows["S10_blockchain_reorg"]["LCA_conservation"]["conserved"])
        self.assertFalse(rows["S10_blockchain_reorg"]["naive_no_rewind"]["conserved"])
        self.assertFalse(rows["S11_concurrent_auth_requests"]["strict_external"]["tx2_ok"])
        self.assertTrue(rows["S11_concurrent_auth_requests"]["lexicographic_pair"]["strict_lex_ordered"])
        self.assertFalse(rows["S12_committee_outage_and_withholding"]["n5_q3_gP2_f1"]["liveness_ok"])
        self.assertTrue(rows["S12_committee_outage_and_withholding"]["n6_q3_gP2_f1"]["liveness_ok"])
        self.assertFalse(rows["S13_cross_epoch_credential_accumulation"]["epoch_bound_C1"]["v2_accept"])
        self.assertEqual(rows["S13_cross_epoch_credential_accumulation"]["epoch_bound_C1"]["reason"], "insufficient_strand_b_pq_1_of_3")
        self.assertFalse(rows["S14_selective_replacement_and_recovery"]["retired_lane_reuse_C1"]["v2_accept"])
        self.assertEqual(rows["S14_selective_replacement_and_recovery"]["retired_lane_reuse_C1"]["reason"], "insufficient_strand_b_pq_2_of_3")
        self.assertTrue(rows["S15_alternative_settlement_and_honest_liveness"]["B_taproot_bypass"]["v2_accept"])
        self.assertTrue(rows["S15_alternative_settlement_and_honest_liveness"]["C1_honest_tx_under_Q"]["v1_auth"])
        self.assertTrue(rows["S15_alternative_settlement_and_honest_liveness"]["C1_honest_tx_under_Q"]["v2_accept"])
        self.assertEqual(rows["S15_alternative_settlement_and_honest_liveness"]["C1_honest_tx_under_Q"]["reason"], "accepted_c1_conjunctive_pq")
        # Phase 17B corrective scenarios (S16-S20)
        self.assertFalse(rows["S16_multi_input_enforcement"]["omitted_input1_witness"]["v2_accept"])
        self.assertEqual(rows["S16_multi_input_enforcement"]["omitted_input1_witness"]["reason"], "missing_per_input_witnesses")
        self.assertFalse(rows["S16_multi_input_enforcement"]["invalid_input1_pq"]["v2_accept"])
        self.assertTrue(rows["S16_multi_input_enforcement"]["all_inputs_valid"]["v2_accept"])
        self.assertFalse(rows["S17_authenticated_stateful_watermark_and_recovery"]["spoofed_wrapper_watermark"]["v2_accept"])
        self.assertFalse(rows["S17_authenticated_stateful_watermark_and_recovery"]["future_unanchored_watermark"]["v2_accept"])
        self.assertEqual(
            rows["S17_authenticated_stateful_watermark_and_recovery"]["future_unanchored_watermark"]["reason"],
            "rejected_c2_future_watermark_exceeds_chain_height",
        )
        self.assertTrue(rows["S17_authenticated_stateful_watermark_and_recovery"]["signed_monotonic_watermark"]["v2_accept"])
        self.assertFalse(rows["S17_authenticated_stateful_watermark_and_recovery"]["unpinned_recovery_dest"]["v2_accept"])
        self.assertEqual(rows["S17_authenticated_stateful_watermark_and_recovery"]["unpinned_recovery_dest"]["reason"], "rejected_c2_recovery_dest_mismatch")
        self.assertFalse(rows["S18_stateful_two_stage_vault_lifecycle"]["caller_trigger_bypass"]["v2_accept"])
        self.assertEqual(rows["S18_stateful_two_stage_vault_lifecycle"]["caller_trigger_bypass"]["reason"], "rejected_c2_vault_not_triggered")
        self.assertFalse(rows["S18_stateful_two_stage_vault_lifecycle"]["early_at_205"]["v2_accept"])
        self.assertTrue(rows["S18_stateful_two_stage_vault_lifecycle"]["mature_at_206"]["v2_accept"])
        self.assertFalse(rows["S18_stateful_two_stage_vault_lifecycle"]["orphaned_by_reorg"]["v2_accept"])
        self.assertTrue(rows["S19_wots_ots_consumption_and_two_sig_forgery"]["managed_signer_blocked_reuse"])
        self.assertTrue(rows["S19_wots_ots_consumption_and_two_sig_forgery"]["scaled_k2_forgery_valid"])
        self.assertTrue(rows["S19_wots_ots_consumption_and_two_sig_forgery"]["full_67chain_reuse_forgery_valid"])
        self.assertFalse(rows["S19_wots_ots_consumption_and_two_sig_forgery"]["reused_merkle_leaf_onchain"]["v2_accept"])
        self.assertEqual(rows["S19_wots_ots_consumption_and_two_sig_forgery"]["reused_merkle_leaf_onchain"]["reason"], "rejected_reused_ots_leaf")
        self.assertFalse(rows["S20_hybrid_classical_enforced_and_canonical_fields"]["omitted_classical_hybrid"]["v2_accept"])
        self.assertEqual(rows["S20_hybrid_classical_enforced_and_canonical_fields"]["omitted_classical_hybrid"]["reason"], "invalid_classical_hybrid_sig")
        self.assertFalse(rows["S20_hybrid_classical_enforced_and_canonical_fields"]["mutated_tx_version"]["v2_accept"])
        self.assertEqual(rows["S20_hybrid_classical_enforced_and_canonical_fields"]["mutated_tx_version"]["reason"], "tx_intent_body_mismatch")
        self.assertTrue(rows["S20_hybrid_classical_enforced_and_canonical_fields"]["mixed_input_conservation"]["conserved"])
        self.assertEqual(rows["S20_hybrid_classical_enforced_and_canonical_fields"]["mixed_input_conservation"]["G_sats"], 50_000_000)

    def test_structural_injection_and_input_sequence_prevout_binding(self) -> None:
        sa = StrandALedgerPlane(policy_digest="pol", seed_material=b"injA")
        sb = StrandBCommittee(n=3, q=2, lane_roots=[frozenset({f"r{i}"}) for i in range(3)], seed_material=b"injB")
        u = UtxoRecord(
            txid="1" * 64, vout=0, amount_sats=100_000, script_type="p2mr_conj_pq",
            classical_pubkeys_xonly=sb.classical_pubkeys(),
            strand_a_pk_hash=sa.current_tree.public_key_hash,
            strand_b_pk_hashes=sb.pk_hashes(),
            strand_b_threshold=2, epoch=1,
        )
        sa.history_snapshots["tip_0"].utxos[u.outpoint] = u
        chain = ChainSettlementState(block_height=100, branch_tip="tip_0", utxos={u.outpoint: u})
        intent = CanonicalIntent(
            "DOM", "regtest", "pol", 1, 100, 1, "tip_0",
            ((u.txid, 0, 100_000, "p2mr_conj_pq"),),
            (TxOutputSpec("dst", 90_000, False),), 10_000, 0, "seq1",
            tx_version=2, input_sequences=(0xFFFFFFFE,),
        )
        sig_a = sa.sign_intent(intent)
        _, sigs_b, cl_sigs, _ = sb.sign_intent(intent, context_first_ok=True)
        tx_bad_seq = BitcoinTx(
            "2" * 64, (u.outpoint,), intent.outputs, 10_000, 0,
            intent_context=intent, classical_sigs=cl_sigs, strand_a_sig=sig_a, strand_b_sigs=sigs_b,
            tx_version=2, input_sequences=(123,),
        )
        self.assertEqual(verify_type2_settlement(tx_bad_seq, chain, architecture="C1"), (False, "tx_intent_body_mismatch"))
        tx_good = BitcoinTx(
            "2" * 64, (u.outpoint,), intent.outputs, 10_000, 0,
            intent_context=intent, classical_sigs=cl_sigs, strand_a_sig=sig_a, strand_b_sigs=sigs_b,
            tx_version=2, input_sequences=(0xFFFFFFFE,),
        )
        self.assertEqual(verify_type2_settlement(tx_good, chain, architecture="C1"), (True, "accepted_c1_conjunctive_pq"))

    def test_exhaustive_enumerations(self) -> None:
        r = enumerate_root_dependency_closures()
        self.assertEqual(r["total_topologies"], 512)
        self.assertTrue(r["additive_whenever_closure_disjoint"])
        self.assertGreater(r["collapse_to_1_count"], 0)

        q = enumerate_quorum_regimes(max_n=8)
        self.assertEqual(q["nominal_mismatches"], 0)
        self.assertEqual(q["withholding_mismatches"], 0)
        self.assertEqual(q["honest_benign_mismatches"], 0)
        self.assertEqual(q["honest_byz_mismatches"], 0)
        self.assertGreater(q["nominal_passes_but_withholding_fails"], 0)

        s = enumerate_bounded_state_histories()
        self.assertEqual(s["A"]["total_traces"], 2401)
        self.assertGreater(s["A"]["init_correspondence_violations"], 0)
        self.assertGreater(s["B"]["init_correspondence_violations"], 0)
        self.assertEqual(s["C1"]["init_correspondence_violations"], 0)
        self.assertGreater(s["C1"]["settle_correspondence_violations"], 0)
        self.assertEqual(s["C2_vault_watchtower"]["init_correspondence_violations"], 0)
        self.assertEqual(s["C2_vault_watchtower"]["pre_delay_revocation_violations"], 0)
        self.assertGreater(s["C2_vault_watchtower"]["late_post_delay_revocation_violations"], 0)
        self.assertEqual(s["C2_stateful"]["settle_correspondence_violations"], 0)

        c = cross_check_exposure_cohorts()
        self.assertTrue(c["conservation_check"]["conserved"])

    def test_deterministic_ledgers_and_mutations(self) -> None:
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            h1 = run_all(Path(d1))
            h2 = run_all(Path(d2))
            self.assertEqual(h1, h2)

    def test_formal_tools_and_negative_mutations(self) -> None:
        require_tools = os.environ.get("PHASE17_REQUIRE_TOOLS") == "1"
        lean_bin = shutil.which("lean")
        z3_bin = shutil.which("z3")
        if not lean_bin or not z3_bin:
            if require_tools:
                self.fail("PHASE17_REQUIRE_TOOLS=1 requires lean and z3 on PATH")
            self.skipTest("lean or z3 not on PATH")

        from verification.phase17 import audit as lean_audit
        from verification.phase17 import smt as smt_mod

        with tempfile.TemporaryDirectory() as tmp:
            tpath = Path(tmp)
            # Valid runs
            rows = lean_audit.audit(lean_bin, ROOT / "verification/phase17/Phase17Proofs.lean", tpath / "lean_ok")
            self.assertEqual(len(rows), 34)
            verdicts = smt_mod.run(z3_bin, ROOT / "verification/phase17/obligations.smt2", tpath / "z3_ok")
            self.assertEqual(list(verdicts), list(smt_mod.EXPECTED))
            self.assertEqual(len(verdicts), 48)

            # Mutation 1: Inject sorry in Lean source -> MUST reject
            bad_lean = tpath / "Bad.lean"
            bad_lean.write_text(
                (ROOT / "verification/phase17/Phase17Proofs.lean").read_text(encoding="utf-8")
                + "\ntheorem tampered : False := by sorry\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                lean_audit.audit(lean_bin, bad_lean, tpath / "lean_bad")

            # Mutation 2: Tamper SMT artifact -> MUST reject
            bad_smt = tpath / "bad.smt2"
            bad_smt.write_text("; tampered\n(check-sat)\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                smt_mod.run(z3_bin, bad_smt, tpath / "z3_bad")

            # Mutation 3: Every Lean declaration listed in CLAIM_MANIFEST exists in audited rows
            manifest = json.loads((ROOT / "experiments/phase17/CLAIM_MANIFEST.json").read_text(encoding="utf-8"))
            for claim in manifest["claims"]:
                for decl in claim["lean_declarations"]:
                    self.assertIn(decl, rows)
                for smt_name in claim["smt_checks"]:
                    self.assertIn(smt_name, verdicts)


if __name__ == "__main__":
    unittest.main()
