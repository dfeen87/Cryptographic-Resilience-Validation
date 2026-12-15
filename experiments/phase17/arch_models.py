"""Controlled comparative architectures A, B, C1, and C2 for Phase 17.

Implements:
- Architecture A: Classical signature authorization + Bitcoin Type 2 verifier.
- Architecture B: Two-strand complementary institutional governance (Type 1) +
  unmodified external Bitcoin Type 2 settlement verifier.
- Architecture C1: Complementary settlement enforcement (stateless conjunctive
  Type 2 reference verifier requiring Classical AND PQ Strand A AND PQ Strand B).
- Architecture C2: Vault-clawback (BIP-345-style relative delay) and experimental
  consensus-stateful epoch/revocation Type 2 verifier.

All entities are purely synthetic simulation and verification models.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
from typing import Any, Dict, FrozenSet, List, Optional, Sequence, Set, Tuple

from .pq_primitives import (
    SECP_N,
    WotsKeypair,
    WotsSignature,
    schnorr_sign,
    schnorr_verify,
    sha256,
    taproot_tweak_priv,
    xonly_pubkey_from_priv,
)


def canonical_json(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


@dataclass(frozen=True)
class UtxoRecord:
    txid: str
    vout: int
    amount_sats: int
    script_type: str  # "p2wpkh", "p2tr", "p2wsh_static_hash", "p2mr_conj_pq", "vault_csv_pq", "stateful_c2"
    governed: bool = True
    classical_pubkey_xonly: Optional[bytes] = None
    taproot_internal_xonly: Optional[bytes] = None
    static_hash_lock: Optional[bytes] = None
    strand_a_pk_hash: Optional[bytes] = None
    strand_b_pk_hashes: Tuple[bytes, ...] = ()
    strand_b_threshold: int = 0
    vault_delay_blocks: int = 0
    recovery_pk_hash: Optional[bytes] = None
    epoch: int = 1
    spent_on_tip: Optional[str] = None

    @property
    def outpoint(self) -> Tuple[str, int]:
        return (self.txid, self.vout)


@dataclass(frozen=True)
class TxOutputSpec:
    dest: str
    amount_sats: int
    is_governed_change: bool = False


@dataclass(frozen=True)
class CanonicalIntent:
    domain: str
    network: str
    policy_digest: str
    epoch: int
    watermark_ext: int
    seq_nu: int
    branch_tip: str
    inputs: Tuple[Tuple[str, int, int, str], ...]  # (txid, vout, amount_sats, script_type)
    outputs: Tuple[TxOutputSpec, ...]
    fee_sats: int
    locktime: int
    req_id: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "domain": self.domain,
            "network": self.network,
            "policy_digest": self.policy_digest,
            "epoch": self.epoch,
            "watermark_ext": self.watermark_ext,
            "seq_nu": self.seq_nu,
            "branch_tip": self.branch_tip,
            "inputs": [list(i) for i in self.inputs],
            "outputs": [[o.dest, o.amount_sats, o.is_governed_change] for o in self.outputs],
            "fee_sats": self.fee_sats,
            "locktime": self.locktime,
            "req_id": self.req_id,
        }

    def digest32(self) -> bytes:
        return sha256(b"CRV17-CANON-INTENT|" + canonical_json(self.to_dict()))

    def partial_ambiguous_digest32(self) -> bytes:
        """Flawed digest omitting outputs[1:], fee, locktime, and branch (for attack tests)."""
        partial = {
            "first_out_dest": self.outputs[0].dest if self.outputs else "",
            "inputs": [list(i) for i in self.inputs],
        }
        return sha256(b"CRV17-PARTIAL-INTENT|" + canonical_json(partial))


@dataclass(frozen=True)
class BitcoinTx:
    txid: str
    inputs: Tuple[Tuple[str, int], ...]
    outputs: Tuple[TxOutputSpec, ...]
    fee_sats: int
    locktime: int
    sighash_mode: str = "SIGHASH_ALL"  # or "SIGHASH_ANYONECANPAY", "SIGHASH_NONE"
    intent_context: Optional[CanonicalIntent] = None
    classical_sigs: Tuple[Tuple[bytes, bytes], ...] = ()  # (xonly_pk, sig64)
    static_preimages: Tuple[bytes, ...] = ()
    strand_a_sig: Optional[WotsSignature] = None
    strand_b_sigs: Tuple[Tuple[int, WotsSignature], ...] = ()  # (lane_idx, sig)
    recovery_sig: Optional[WotsSignature] = None
    route_used: str = "conjunctive"  # "classical_only", "taproot_keypath", "static_hash_classical", "conjunctive", "vault_trigger", "vault_finalize", "vault_recover"
    claimed_epoch: int = 1
    claimed_watermark: Tuple[int, int] = (0, 0)
    trigger_block: Optional[int] = None

    def tx_body_digest32(self) -> bytes:
        body = {
            "inputs": [list(i) for i in self.inputs],
            "outputs": [[o.dest, o.amount_sats, o.is_governed_change] for o in self.outputs],
            "fee_sats": self.fee_sats,
            "locktime": self.locktime,
        }
        return sha256(b"CRV17-TXBODY|" + canonical_json(body))

    def sighash_digest32(self, mode: str) -> bytes:
        if mode == "SIGHASH_ALL":
            if self.intent_context is not None:
                return self.intent_context.digest32()
            return self.tx_body_digest32()
        if mode == "SIGHASH_ANYONECANPAY":
            first_out = [self.outputs[0].dest, self.outputs[0].amount_sats] if self.outputs else []
            return sha256(b"CRV17-SINGLE-ANYONECANPAY|" + canonical_json({"in0": list(self.inputs[0]), "out0": first_out}))
        if mode == "SIGHASH_NONE":
            return sha256(b"CRV17-NONE|" + canonical_json([list(i) for i in self.inputs]))
        raise ValueError(f"Unsupported sighash mode {mode}")


# =========================================================================
# Strand A — Internal Ledger, Freshness, Conservation & Discrepancy Plane
# =========================================================================


@dataclass
class BranchSnapshot:
    branch_tip: str
    height: int
    utxos: Dict[Tuple[str, int], UtxoRecord]
    Y0_sats: int
    G_sats: int
    Z_sats: int
    e_sats: int
    authorized_exit_sats: int

    @property
    def Y_sats(self) -> int:
        return sum(u.amount_sats for u in self.utxos.values() if u.governed and u.spent_on_tip is None)

    def conserved(self) -> bool:
        return (self.Y_sats + self.Z_sats + self.e_sats) == (self.Y0_sats + self.G_sats)


class StrandALedgerPlane:
    """Strand A: Intent creation, policy, UTXO conservation, watermark & reconciliation."""

    def __init__(
        self,
        *,
        policy_digest: str,
        seed_material: bytes,
        watermark_mode: str = "lexicographic",  # "strict_external", "lexicographic", "naive_internal"
        roots: FrozenSet[str] = frozenset({"root_A_ledger"}),
        initial_utxos: Sequence[UtxoRecord] = (),
        branch_tip: str = "tip_0",
        height: int = 100,
    ) -> None:
        self.policy_digest = policy_digest
        self.watermark_mode = watermark_mode
        self.roots = set(roots)
        self.epoch = 1
        self.watermark: Tuple[int, int] = (height, 0)
        self.approved_intents: Dict[bytes, CanonicalIntent] = {}
        self.revoked_intents: Set[bytes] = set()
        self.discrepancy_log: List[Dict[str, Any]] = []
        self.compromised_roots: Set[str] = set()
        self.sign_counter = 0
        self.seed_material = seed_material
        self.current_keypair = WotsKeypair.generate(
            strand="STRAND_A",
            epoch=self.epoch,
            lane_id="ledger_A",
            version=1,
            seed_material=seed_material,
        )
        y0 = sum(u.amount_sats for u in initial_utxos if u.governed)
        utxo_map = {u.outpoint: u for u in initial_utxos}
        self.history_snapshots: Dict[str, BranchSnapshot] = {
            branch_tip: BranchSnapshot(
                branch_tip=branch_tip,
                height=height,
                utxos=utxo_map,
                Y0_sats=y0,
                G_sats=0,
                Z_sats=0,
                e_sats=0,
                authorized_exit_sats=0,
            )
        }
        self.active_tip = branch_tip

    def rotate_epoch(self, new_epoch: int) -> None:
        self.epoch = new_epoch
        self.current_keypair = WotsKeypair.generate(
            strand="STRAND_A",
            epoch=self.epoch,
            lane_id="ledger_A",
            version=new_epoch,
            seed_material=self.seed_material,
        )

    def check_and_advance_watermark(self, observed_ext_height: int) -> Tuple[bool, Tuple[int, int], str]:
        prev_ext, prev_nu = self.watermark
        if self.watermark_mode == "strict_external":
            if observed_ext_height > prev_ext:
                new_wm = (observed_ext_height, 0)
                self.watermark = new_wm
                return True, new_wm, "ok"
            return False, self.watermark, "strict_external_same_block_deadlock"
        if self.watermark_mode == "naive_internal":
            new_wm = (prev_ext, prev_nu + 1)
            self.watermark = new_wm
            return True, new_wm, "ok"
        # Corrected lexicographic pair (w_ext, nu) with monotonic floor on external anchor
        eff_ext = max(prev_ext, observed_ext_height)
        if eff_ext > prev_ext:
            new_wm = (eff_ext, 1)
        else:
            new_wm = (eff_ext, prev_nu + 1)
        self.watermark = new_wm
        return True, new_wm, "ok"

    def evaluate_L_A(self, intent: CanonicalIntent, *, max_fee_sats: int = 100_000) -> Tuple[bool, str]:
        snap = self.history_snapshots[self.active_tip]
        if intent.policy_digest != self.policy_digest:
            return False, "policy_digest_mismatch"
        if intent.branch_tip != self.active_tip:
            return False, "branch_tip_mismatch"
        if intent.fee_sats < 0 or intent.fee_sats > max_fee_sats:
            return False, "fee_out_of_policy"
        total_in = 0
        for txid, vout, amt, stype in intent.inputs:
            rec = snap.utxos.get((txid, vout))
            if rec is None or rec.spent_on_tip is not None:
                return False, "missing_or_spent_utxo"
            if rec.amount_sats != amt or rec.script_type != stype:
                return False, "utxo_field_mismatch"
            total_in += rec.amount_sats
        total_out = sum(o.amount_sats for o in intent.outputs)
        if total_in != total_out + intent.fee_sats:
            return False, "unbalanced_value"
        return True, "ok"

    def sign_intent(self, intent: CanonicalIntent, *, bypass_policy: bool = False) -> Optional[WotsSignature]:
        if not bypass_policy:
            ok, _ = self.evaluate_L_A(intent)
            if not ok:
                return None
        d = intent.digest32()
        self.approved_intents[d] = intent
        # In single-use WOTS, rotate or track index cleanly; for deterministic test,
        # advance version or keep deterministic keypair matching UTXO lock.
        return self.current_keypair.sign(d)

    def revoke_intent(self, intent: CanonicalIntent) -> None:
        self.revoked_intents.add(intent.digest32())

    def reconcile_settled_tx(
        self,
        tx: BitcoinTx,
        *,
        new_tip: str,
        new_height: int,
        lca_tip: Optional[str] = None,
        naive_no_rewind: bool = False,
    ) -> Dict[str, Any]:
        base_tip = lca_tip if (lca_tip is not None and not naive_no_rewind) else self.active_tip
        base_snap = self.history_snapshots[base_tip]
        new_utxos = dict(base_snap.utxos)
        spent_gov = 0
        for outp in tx.inputs:
            rec = new_utxos.get(outp)
            if rec is not None and rec.spent_on_tip is None:
                if rec.governed:
                    spent_gov += rec.amount_sats
                new_utxos[outp] = UtxoRecord(**{**rec.__dict__, "spent_on_tip": new_tip})
        live_change = 0
        ext_exit = 0
        for idx, out in enumerate(tx.outputs):
            if out.is_governed_change:
                live_change += out.amount_sats
                new_utxos[(tx.txid, idx)] = UtxoRecord(
                    txid=tx.txid,
                    vout=idx,
                    amount_sats=out.amount_sats,
                    script_type="p2mr_conj_pq",
                    governed=True,
                )
            else:
                ext_exit += out.amount_sats
        # Compute exit/fee attributable to governed inputs
        auth_match = (
            tx.intent_context is not None
            and tx.intent_context.digest32() in self.approved_intents
            and tx.intent_context.digest32() not in self.revoked_intents
            and tx.tx_body_digest32() == BitcoinTx(
                txid=tx.txid,
                inputs=tuple((i[0], i[1]) for i in tx.intent_context.inputs),
                outputs=tx.intent_context.outputs,
                fee_sats=tx.intent_context.fee_sats,
                locktime=tx.intent_context.locktime,
            ).tx_body_digest32()
        )
        new_snap = BranchSnapshot(
            branch_tip=new_tip,
            height=new_height,
            utxos=new_utxos,
            Y0_sats=base_snap.Y0_sats,
            G_sats=base_snap.G_sats,
            Z_sats=base_snap.Z_sats + ext_exit,
            e_sats=base_snap.e_sats + tx.fee_sats,
            authorized_exit_sats=base_snap.authorized_exit_sats + (ext_exit if auth_match else 0),
        )
        self.history_snapshots[new_tip] = new_snap
        self.active_tip = new_tip
        discrepancy = not auth_match
        if discrepancy:
            self.discrepancy_log.append({
                "txid": tx.txid,
                "tip": new_tip,
                "unauthorized_exit_sats": ext_exit,
                "conserved": new_snap.conserved(),
            })
        return {
            "conserved": new_snap.conserved(),
            "discrepancy": discrepancy,
            "Y_sats": new_snap.Y_sats,
            "Z_sats": new_snap.Z_sats,
            "e_sats": new_snap.e_sats,
            "rhs": new_snap.Y0_sats + new_snap.G_sats,
            "unauthorized_exit_sats": new_snap.Z_sats - new_snap.authorized_exit_sats,
        }


# =========================================================================
# Strand B — Modular Wallet Signing & Execution Committee
# =========================================================================


@dataclass
class LaneState:
    lane_id: str
    lane_idx: int
    version: int
    epoch: int
    roots: FrozenSet[str]
    wots_kp: WotsKeypair
    classical_priv: int
    classical_xonly: bytes
    online: bool = True
    compromised: bool = False
    revoked: bool = False


class StrandBCommittee:
    """Strand B: n modular lanes, q-of-n threshold, selective replacement, ¬R."""

    def __init__(
        self,
        *,
        n: int,
        q: int,
        lane_roots: Sequence[FrozenSet[str]],
        seed_material: bytes,
        epoch_bound: bool = True,
    ) -> None:
        if len(lane_roots) != n:
            raise ValueError("lane_roots length must equal n")
        self.n = n
        self.q = q
        self.epoch = 1
        self.epoch_bound = epoch_bound
        self.seed_material = seed_material
        self.lanes: List[LaneState] = []
        self.revoked_tx_digests: Set[bytes] = set()
        for i in range(n):
            kp = WotsKeypair.generate(
                strand="STRAND_B",
                epoch=self.epoch,
                lane_id=f"lane_{i}",
                version=1,
                seed_material=seed_material + f"|{i}".encode(),
            )
            c_priv = (int.from_bytes(sha256(b"CRV17-SECP|" + seed_material + f"|{i}".encode()), "big") % (SECP_N - 1)) + 1
            self.lanes.append(
                LaneState(
                    lane_id=f"lane_{i}",
                    lane_idx=i,
                    version=1,
                    epoch=self.epoch,
                    roots=lane_roots[i],
                    wots_kp=kp,
                    classical_priv=c_priv,
                    classical_xonly=xonly_pubkey_from_priv(c_priv),
                )
            )

    def pk_hashes(self) -> Tuple[bytes, ...]:
        return tuple(l.wots_kp.public_key_hash for l in self.lanes)

    def active_eligible_lanes(self) -> List[LaneState]:
        return [
            l for l in self.lanes
            if l.online and not l.revoked and (not self.epoch_bound or l.epoch == self.epoch)
        ]

    def sign_intent(
        self,
        intent: CanonicalIntent,
        *,
        context_first_ok: bool,
        withholding_lanes: Set[int] = frozenset(),
    ) -> Tuple[bool, Tuple[Tuple[int, WotsSignature], ...], Tuple[Tuple[bytes, bytes], ...], str]:
        if not context_first_ok:
            return False, (), (), "pam_context_first_rejected"
        d = intent.digest32()
        if d in self.revoked_tx_digests:
            return False, (), (), "transaction_revoked"
        eligible = [l for l in self.active_eligible_lanes() if l.lane_idx not in withholding_lanes]
        if len(eligible) < self.q:
            return False, (), (), f"insufficient_quorum_{len(eligible)}_of_{self.q}"
        chosen = eligible[: self.q]
        pq_sigs = tuple((l.lane_idx, l.wots_kp.sign(d)) for l in chosen)
        cl_sigs = tuple((l.classical_xonly, schnorr_sign(d, l.classical_priv)) for l in chosen)
        return True, pq_sigs, cl_sigs, "ok"

    def excise_and_replace_lane(self, lane_idx: int, new_seed_tag: bytes, *, bump_epoch: bool = False) -> LaneState:
        old = self.lanes[lane_idx]
        if bump_epoch:
            self.epoch += 1
        new_ver = old.version + 1
        new_epoch = self.epoch if bump_epoch else old.epoch
        new_kp = WotsKeypair.generate(
            strand="STRAND_B",
            epoch=new_epoch,
            lane_id=old.lane_id,
            version=new_ver,
            seed_material=self.seed_material + new_seed_tag,
        )
        new_c_priv = (int.from_bytes(sha256(b"CRV17-SECP|" + self.seed_material + new_seed_tag), "big") % (SECP_N - 1)) + 1
        updated = LaneState(
            lane_id=old.lane_id,
            lane_idx=lane_idx,
            version=new_ver,
            epoch=new_epoch,
            roots=frozenset({f"fresh_root_{lane_idx}_v{new_ver}"}),
            wots_kp=new_kp,
            classical_priv=new_c_priv,
            classical_xonly=xonly_pubkey_from_priv(new_c_priv),
            online=True,
            compromised=False,
            revoked=False,
        )
        self.lanes[lane_idx] = updated
        return updated


# =========================================================================
# Type 1 Annealing & Type 2 External Settlement Verifiers (A, B, C1, C2)
# =========================================================================


@dataclass
class ChainSettlementState:
    block_height: int
    branch_tip: str
    utxos: Dict[Tuple[str, int], UtxoRecord]
    chain_epoch: int = 1
    chain_watermark: Tuple[int, int] = (100, 0)
    chain_revoked_digests: Set[bytes] = field(default_factory=set)
    pending_triggers: Dict[Tuple[str, int], Tuple[BitcoinTx, int]] = field(default_factory=dict)


def verify_type1_annealing(
    strand_a: StrandALedgerPlane,
    strand_b: StrandBCommittee,
    intent: CanonicalIntent,
    sig_a: Optional[WotsSignature],
    sigs_b: Sequence[Tuple[int, WotsSignature]],
    *,
    last_watermark: Tuple[int, int],
    require_epoch_match: bool = True,
) -> Tuple[bool, str]:
    ok_a, reason_a = strand_a.evaluate_L_A(intent)
    if not ok_a:
        return False, f"L_A_failed:{reason_a}"
    d = intent.digest32()
    if d in strand_a.revoked_intents or d in strand_b.revoked_tx_digests:
        return False, "R_revoked"
    wm = (intent.watermark_ext, intent.seq_nu)
    if not (wm[0] > last_watermark[0] or (wm[0] == last_watermark[0] and wm[1] > last_watermark[1])):
        return False, "F_stale_watermark"
    if intent.branch_tip != strand_a.active_tip:
        return False, "F_wrong_branch"
    if require_epoch_match and (intent.epoch != strand_a.epoch or intent.epoch != strand_b.epoch):
        return False, "F_epoch_mismatch"
    if sig_a is None or not sig_a.verify(
        d,
        expected_strand="STRAND_A",
        expected_epoch=strand_a.current_keypair.epoch,
        expected_lane_id="ledger_A",
        expected_version=strand_a.current_keypair.version,
        expected_pk_hash=strand_a.current_keypair.public_key_hash,
    ):
        return False, "C_AB_strandA_sig_invalid"
    seen_lanes: Set[int] = set()
    valid_b = 0
    for idx, sb in sigs_b:
        if idx in seen_lanes or not (0 <= idx < strand_b.n):
            continue
        lane = strand_b.lanes[idx]
        if lane.revoked:
            continue
        if require_epoch_match and lane.epoch != strand_b.epoch:
            continue
        if sb.verify(
            d,
            expected_strand="STRAND_B",
            expected_epoch=lane.epoch,
            expected_lane_id=lane.lane_id,
            expected_version=lane.version,
            expected_pk_hash=lane.wots_kp.public_key_hash,
        ):
            seen_lanes.add(idx)
            valid_b += 1
    if valid_b < strand_b.q:
        return False, f"W_B_insufficient_valid_{valid_b}_of_{strand_b.q}"
    return True, "V1_authorized"


def verify_type2_settlement(
    tx: BitcoinTx,
    chain: ChainSettlementState,
    *,
    architecture: str,  # "A", "B", "C1", "C2"
    q_classical_broken: bool = True,
) -> Tuple[bool, str]:
    """External Type 2 settlement verifier.

    - A & B: Standard Bitcoin rules (classical P2WPKH / P2TR / P2WSH static hash).
    - C1: Stateless conjunctive PQ+Classical enforcement over canonical SIGHASH_ALL.
    - C2: C1 + delayed vault clawback AND/OR consensus-stateful epoch & revocation.
    """
    if not tx.inputs:
        return False, "no_inputs"
    for outp in tx.inputs:
        rec = chain.utxos.get(outp)
        if rec is None or rec.spent_on_tip is not None:
            return False, "missing_or_double_spent_input"
    if tx.locktime > chain.block_height:
        return False, "non_final_locktime"
    in_sum = sum(chain.utxos[o].amount_sats for o in tx.inputs)
    out_sum = sum(o.amount_sats for o in tx.outputs)
    if out_sum + tx.fee_sats != in_sum or tx.fee_sats < 0:
        return False, "bad_value_conservation"

    primary_utxo = chain.utxos[tx.inputs[0]]

    if architecture in {"A", "B"}:
        # Unmodified Bitcoin consensus routes:
        if primary_utxo.script_type == "p2wpkh":
            if tx.route_used == "classical_only":
                if q_classical_broken and primary_utxo.classical_pubkey_xonly is not None:
                    # Under Q, secp256k1 sig is forgeable against any visible/known pubkey
                    return True, "accepted_p2wpkh_classical"
                d = tx.sighash_digest32(tx.sighash_mode)
                if tx.classical_sigs and primary_utxo.classical_pubkey_xonly is not None:
                    pk, sig = tx.classical_sigs[0]
                    if pk == primary_utxo.classical_pubkey_xonly and schnorr_verify(d, pk, sig):
                        return True, "accepted_p2wpkh_sig"
                return False, "invalid_p2wpkh_sig"
        if primary_utxo.script_type == "p2tr":
            if tx.route_used == "taproot_keypath":
                if q_classical_broken and primary_utxo.taproot_internal_xonly is not None:
                    return True, "accepted_p2tr_keypath_Q_bypass"
                d = tx.sighash_digest32(tx.sighash_mode)
                if tx.classical_sigs and schnorr_verify(d, tx.classical_sigs[0][0], tx.classical_sigs[0][1]):
                    return True, "accepted_p2tr_keypath_sig"
                return False, "invalid_p2tr_keypath"
            if tx.route_used == "static_hash_classical":
                # P2TR script leaf: OP_SHA256 <h> OP_EQUALVERIFY <pk> OP_CHECKSIG
                if (
                    tx.static_preimages
                    and primary_utxo.static_hash_lock is not None
                    and sha256(tx.static_preimages[0]) == primary_utxo.static_hash_lock
                    and (q_classical_broken or (
                        tx.classical_sigs
                        and primary_utxo.classical_pubkey_xonly is not None
                        and schnorr_verify(tx.sighash_digest32(tx.sighash_mode), primary_utxo.classical_pubkey_xonly, tx.classical_sigs[0][1])
                    ))
                ):
                    return True, "accepted_p2tr_static_hash_leaf"
                return False, "invalid_p2tr_script"
        if primary_utxo.script_type == "p2wsh_static_hash":
            if (
                tx.static_preimages
                and primary_utxo.static_hash_lock is not None
                and sha256(tx.static_preimages[0]) == primary_utxo.static_hash_lock
                and (q_classical_broken or (
                    tx.classical_sigs
                    and primary_utxo.classical_pubkey_xonly is not None
                    and schnorr_verify(tx.sighash_digest32(tx.sighash_mode), primary_utxo.classical_pubkey_xonly, tx.classical_sigs[0][1])
                ))
            ):
                return True, "accepted_p2wsh_static_hash"
            return False, "invalid_p2wsh_static_hash"
        return False, "unsupported_type2_route"

    # Architecture C1 & C2: Mandatory conjunctive PQ + classical, no classical-only route,
    # canonical SIGHASH_ALL intent binding enforced at consensus.
    if tx.sighash_mode != "SIGHASH_ALL":
        return False, "rejected_non_canonical_sighash"
    if tx.intent_context is None:
        return False, "missing_canonical_intent_commitment"
    # Verify canonical body correspondence between BitcoinTx and committed CanonicalIntent
    if tx.tx_body_digest32() != BitcoinTx(
        txid=tx.txid,
        inputs=tuple((i[0], i[1]) for i in tx.intent_context.inputs),
        outputs=tx.intent_context.outputs,
        fee_sats=tx.intent_context.fee_sats,
        locktime=tx.intent_context.locktime,
    ).tx_body_digest32():
        return False, "tx_intent_body_mismatch"
    if tx.intent_context.branch_tip != chain.branch_tip:
        return False, "rejected_branch_mismatch"
    if tx.intent_context.epoch != primary_utxo.epoch:
        return False, "rejected_epoch_mismatch"

    d = tx.intent_context.digest32()

    if architecture == "C2" and tx.route_used == "vault_recover":
        if primary_utxo.recovery_pk_hash is None or tx.recovery_sig is None:
            return False, "missing_recovery_witness"
        if not tx.recovery_sig.verify(
            d,
            expected_strand="RECOVERY",
            expected_epoch=primary_utxo.epoch,
            expected_lane_id="recovery_0",
            expected_version=tx.recovery_sig.version,
            expected_pk_hash=primary_utxo.recovery_pk_hash,
        ):
            return False, "invalid_recovery_sig"
        return True, "accepted_c2_vault_recovery"

    # Verify Strand A PQ signature
    if primary_utxo.strand_a_pk_hash is None or tx.strand_a_sig is None:
        return False, "missing_strand_a_witness"
    if not tx.strand_a_sig.verify(
        d,
        expected_strand="STRAND_A",
        expected_epoch=primary_utxo.epoch,
        expected_lane_id="ledger_A",
        expected_version=tx.strand_a_sig.version,
        expected_pk_hash=primary_utxo.strand_a_pk_hash,
    ):
        return False, "invalid_strand_a_pq_sig"

    # Verify Strand B q-of-n distinct PQ signatures
    seen: Set[int] = set()
    valid_b = 0
    for idx, sig_b in tx.strand_b_sigs:
        if idx in seen or not (0 <= idx < len(primary_utxo.strand_b_pk_hashes)):
            continue
        if sig_b.verify(
            d,
            expected_strand="STRAND_B",
            expected_epoch=primary_utxo.epoch,
            expected_lane_id=f"lane_{idx}",
            expected_version=sig_b.version,
            expected_pk_hash=primary_utxo.strand_b_pk_hashes[idx],
        ):
            seen.add(idx)
            valid_b += 1
    if valid_b < primary_utxo.strand_b_threshold:
        return False, f"insufficient_strand_b_pq_{valid_b}_of_{primary_utxo.strand_b_threshold}"

    if architecture == "C1":
        return True, "accepted_c1_conjunctive_pq"

    # Architecture C2 additional consensus checks:
    # 1. Stateful consensus revocation & monotonic watermark enforcement (if stateful_c2)
    if primary_utxo.script_type == "stateful_c2":
        if d in chain.chain_revoked_digests:
            return False, "rejected_c2_onchain_revoked"
        cw = chain.chain_watermark
        tw = tx.claimed_watermark
        if not (tw[0] > cw[0] or (tw[0] == cw[0] and tw[1] > cw[1])):
            return False, "rejected_c2_stale_onchain_watermark"
        return True, "accepted_c2_stateful_pq"

    # 2. Vault CSV delay enforcement (if vault_csv_pq)
    if primary_utxo.script_type == "vault_csv_pq":
        if tx.route_used == "vault_finalize":
            if tx.trigger_block is None or chain.block_height < tx.trigger_block + primary_utxo.vault_delay_blocks:
                return False, "rejected_c2_vault_delay_not_elapsed"
            return True, "accepted_c2_vault_finalized"
        return True, "accepted_c2_vault_triggered"

    return True, "accepted_c2_conjunctive_pq"
