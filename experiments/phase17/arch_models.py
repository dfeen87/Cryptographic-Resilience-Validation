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
    MerkleWotsSignature,
    MerkleWotsTree,
    WotsKeyReuseError,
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


def _enc_u64(val: int) -> bytes:
    if val < 0:
        raise ValueError(f"Canonical encoding requires non-negative integer, got {val}")
    return val.to_bytes(8, "big")


def _enc_bytes(data: bytes) -> bytes:
    return len(data).to_bytes(4, "big") + data


def _enc_str(text: str) -> bytes:
    return _enc_bytes(text.encode("utf-8"))


@dataclass(frozen=True)
class UtxoRecord:
    txid: str
    vout: int
    amount_sats: int
    script_type: str  # "p2wpkh", "p2tr", "p2wsh_static_hash", "p2mr_conj_pq", "vault_csv_pq", "stateful_c2"
    governed: bool = True
    classical_pubkey_xonly: Optional[bytes] = None
    classical_pubkeys_xonly: Tuple[bytes, ...] = ()
    taproot_internal_xonly: Optional[bytes] = None
    static_hash_lock: Optional[bytes] = None
    strand_a_pk_hash: Optional[bytes] = None
    strand_b_pk_hashes: Tuple[bytes, ...] = ()
    strand_b_threshold: int = 0
    vault_delay_blocks: int = 0
    vault_stage: str = "armed"  # "armed" or "triggered"
    triggered_at_height: Optional[int] = None
    recovery_pk_hash: Optional[bytes] = None
    recovery_pk_hashes: Tuple[bytes, ...] = ()
    recovery_threshold: int = 1
    recovery_dest: Optional[str] = None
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
    tx_version: int = 2
    input_sequences: Tuple[int, ...] = ()

    def resolved_sequences(self) -> Tuple[int, ...]:
        if not self.input_sequences:
            return (0xFFFFFFFE,) * len(self.inputs)
        if len(self.input_sequences) != len(self.inputs):
            raise ValueError("input_sequences length mismatch with inputs")
        return self.input_sequences

    def to_dict(self) -> Dict[str, Any]:
        return {
            "domain": self.domain,
            "network": self.network,
            "policy_digest": self.policy_digest,
            "tx_version": self.tx_version,
            "epoch": self.epoch,
            "watermark_ext": self.watermark_ext,
            "seq_nu": self.seq_nu,
            "branch_tip": self.branch_tip,
            "inputs": [
                [*i, seq] for i, seq in zip(self.inputs, self.resolved_sequences())
            ],
            "outputs": [[o.dest, o.amount_sats, o.is_governed_change] for o in self.outputs],
            "fee_sats": self.fee_sats,
            "locktime": self.locktime,
            "req_id": self.req_id,
        }

    def encode_canonical_bytes(self) -> bytes:
        """Structural length-prefixed injective serialization (independent of SHA-256 CR)."""
        seqs = self.resolved_sequences()
        parts: List[bytes] = [
            b"CRV17-CANON-INTENT-V2|",
            _enc_str(self.domain),
            _enc_str(self.network),
            _enc_str(self.policy_digest),
            _enc_u64(self.tx_version),
            _enc_u64(self.epoch),
            _enc_u64(self.watermark_ext),
            _enc_u64(self.seq_nu),
            _enc_str(self.branch_tip),
            _enc_u64(len(self.inputs)),
        ]
        for (txid, vout, amt, stype), nseq in zip(self.inputs, seqs):
            parts.extend([
                _enc_str(txid),
                _enc_u64(vout),
                _enc_u64(amt),
                _enc_str(stype),
                _enc_u64(nseq),
            ])
        parts.append(_enc_u64(len(self.outputs)))
        for out in self.outputs:
            parts.extend([
                _enc_str(out.dest),
                _enc_u64(out.amount_sats),
                b"\x01" if out.is_governed_change else b"\x00",
            ])
        parts.extend([
            _enc_u64(self.fee_sats),
            _enc_u64(self.locktime),
            _enc_str(self.req_id),
        ])
        return b"".join(parts)

    def encode_body_bytes(self) -> bytes:
        """Structural length-prefixed encoding of transaction-body fields for Type-2 comparison."""
        seqs = self.resolved_sequences()
        parts: List[bytes] = [
            b"CRV17-TXBODY-V2|",
            _enc_u64(self.tx_version),
            _enc_u64(len(self.inputs)),
        ]
        for (txid, vout, amt, stype), nseq in zip(self.inputs, seqs):
            parts.extend([
                _enc_str(txid),
                _enc_u64(vout),
                _enc_u64(nseq),
                _enc_u64(amt),
                _enc_str(stype),
            ])
        parts.append(_enc_u64(len(self.outputs)))
        for out in self.outputs:
            parts.extend([
                _enc_str(out.dest),
                _enc_u64(out.amount_sats),
                b"\x01" if out.is_governed_change else b"\x00",
            ])
        parts.extend([_enc_u64(self.fee_sats), _enc_u64(self.locktime)])
        return b"".join(parts)

    def digest32(self) -> bytes:
        """Collision-resistant commitment over injective canonical encoding."""
        return sha256(self.encode_canonical_bytes())

    def body_digest32(self) -> bytes:
        return sha256(self.encode_body_bytes())

    def partial_ambiguous_digest32(self) -> bytes:
        """Flawed digest omitting outputs[1:], fee, locktime, and branch (for attack tests)."""
        partial = {
            "first_out_dest": self.outputs[0].dest if self.outputs else "",
            "inputs": [list(i) for i in self.inputs],
        }
        return sha256(b"CRV17-PARTIAL-INTENT|" + canonical_json(partial))


@dataclass(frozen=True)
class PerInputWitness:
    """Explicit witness bundle bound to a single input index in BitcoinTx."""
    classical_sigs: Tuple[Tuple[bytes, bytes], ...] = ()  # (xonly_pk, sig64)
    static_preimages: Tuple[bytes, ...] = ()
    strand_a_sig: Optional[Any] = None  # WotsSignature | MerkleWotsSignature
    strand_b_sigs: Tuple[Tuple[int, Any], ...] = ()  # (lane_idx, WotsSignature | MerkleWotsSignature)
    recovery_sig: Optional[Any] = None  # WotsSignature | MerkleWotsSignature
    recovery_sigs: Tuple[Tuple[int, Any], ...] = ()
    route_used: str = "conjunctive"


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
    strand_a_sig: Optional[Any] = None
    strand_b_sigs: Tuple[Tuple[int, Any], ...] = ()  # (lane_idx, sig)
    recovery_sig: Optional[Any] = None
    recovery_sigs: Tuple[Tuple[int, Any], ...] = ()
    route_used: str = "conjunctive"  # "classical_only", "taproot_keypath", "static_hash_classical", "conjunctive", "vault_trigger", "vault_finalize", "vault_recover"
    claimed_epoch: int = 1
    claimed_watermark: Tuple[int, int] = (0, 0)
    trigger_block: Optional[int] = None  # Legacy advisory field; ignored by hardened Type-2 verifier
    tx_version: int = 2
    input_sequences: Tuple[int, ...] = ()
    per_input_witnesses: Tuple[PerInputWitness, ...] = ()

    def resolved_sequences(self) -> Tuple[int, ...]:
        if not self.input_sequences:
            return (0xFFFFFFFE,) * len(self.inputs)
        if len(self.input_sequences) != len(self.inputs):
            raise ValueError("input_sequences length mismatch with inputs")
        return self.input_sequences

    def resolved_witnesses(self) -> Tuple[PerInputWitness, ...]:
        if self.per_input_witnesses:
            if len(self.per_input_witnesses) != len(self.inputs):
                raise ValueError("per_input_witnesses length mismatch with inputs")
            return self.per_input_witnesses
        if len(self.inputs) == 1:
            return (
                PerInputWitness(
                    classical_sigs=self.classical_sigs,
                    static_preimages=self.static_preimages,
                    strand_a_sig=self.strand_a_sig,
                    strand_b_sigs=self.strand_b_sigs,
                    recovery_sig=self.recovery_sig,
                    recovery_sigs=self.recovery_sigs,
                    route_used=self.route_used,
                ),
            )
        raise ValueError("Multi-input transaction missing per_input_witnesses")

    def encode_body_bytes(self, resolved_utxos: Optional[Sequence[UtxoRecord]] = None) -> bytes:
        seqs = self.resolved_sequences()
        if resolved_utxos is not None and len(resolved_utxos) != len(self.inputs):
            raise ValueError("resolved_utxos length mismatch with inputs")
        parts: List[bytes] = [
            b"CRV17-TXBODY-V2|",
            _enc_u64(self.tx_version),
            _enc_u64(len(self.inputs)),
        ]
        for idx, ((txid, vout), nseq) in enumerate(zip(self.inputs, seqs)):
            amt = resolved_utxos[idx].amount_sats if resolved_utxos is not None else 0
            stype = resolved_utxos[idx].script_type if resolved_utxos is not None else ""
            parts.extend([
                _enc_str(txid),
                _enc_u64(vout),
                _enc_u64(nseq),
                _enc_u64(amt),
                _enc_str(stype),
            ])
        parts.append(_enc_u64(len(self.outputs)))
        for out in self.outputs:
            parts.extend([
                _enc_str(out.dest),
                _enc_u64(out.amount_sats),
                b"\x01" if out.is_governed_change else b"\x00",
            ])
        parts.extend([_enc_u64(self.fee_sats), _enc_u64(self.locktime)])
        return b"".join(parts)

    def tx_body_digest32(self, resolved_utxos: Optional[Sequence[UtxoRecord]] = None) -> bytes:
        return sha256(self.encode_body_bytes(resolved_utxos=resolved_utxos))

    def sighash_digest32(self, mode: str, resolved_utxos: Optional[Sequence[UtxoRecord]] = None) -> bytes:
        if mode == "SIGHASH_ALL":
            if self.intent_context is not None:
                return self.intent_context.digest32()
            return self.tx_body_digest32(resolved_utxos=resolved_utxos)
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
        ots_tree_height: int = 5,
    ) -> None:
        self.policy_digest = policy_digest
        self.watermark_mode = watermark_mode
        self.roots = set(roots)
        self.epoch = 1
        self.ots_tree_height = ots_tree_height
        self.watermark: Tuple[int, int] = (height, 0)
        self.approved_intents: Dict[bytes, CanonicalIntent] = {}
        self.revoked_intents: Set[bytes] = set()
        self.discrepancy_log: List[Dict[str, Any]] = []
        self.compromised_roots: Set[str] = set()
        self.sign_counter = 0
        self.seed_material = seed_material
        self.current_tree = MerkleWotsTree(
            strand="STRAND_A",
            epoch=self.epoch,
            lane_id="ledger_A",
            version=1,
            seed_material=seed_material,
            height=ots_tree_height,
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

    @property
    def current_keypair(self) -> MerkleWotsTree:
        return self.current_tree

    def rotate_epoch(self, new_epoch: int) -> None:
        self.epoch = new_epoch
        self.current_tree = MerkleWotsTree(
            strand="STRAND_A",
            epoch=self.epoch,
            lane_id="ledger_A",
            version=new_epoch,
            seed_material=self.seed_material,
            height=self.ots_tree_height,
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

    def sign_intent(self, intent: CanonicalIntent, *, bypass_policy: bool = False) -> Optional[MerkleWotsSignature]:
        if not bypass_policy:
            ok, _ = self.evaluate_L_A(intent)
            if not ok:
                return None
        d = intent.digest32()
        self.approved_intents[d] = intent
        self.sign_counter += 1
        return self.current_tree.sign_next(d)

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
        external_inflows_sats: Optional[int] = None,
    ) -> Dict[str, Any]:
        base_tip = lca_tip if (lca_tip is not None and not naive_no_rewind) else self.active_tip
        base_snap = self.history_snapshots[base_tip]
        new_utxos = dict(base_snap.utxos)
        spent_gov = 0
        already_spent_overlap = 0
        resolved_for_body: List[UtxoRecord] = []
        for outp in tx.inputs:
            rec = new_utxos.get(outp)
            if rec is not None and rec.spent_on_tip is None:
                resolved_for_body.append(rec)
                if rec.governed:
                    spent_gov += rec.amount_sats
                new_utxos[outp] = UtxoRecord(**{**rec.__dict__, "spent_on_tip": new_tip})
            elif rec is not None:
                already_spent_overlap += rec.amount_sats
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
        total_out_and_fee = live_change + ext_exit + tx.fee_sats
        g_delta = (
            external_inflows_sats
            if external_inflows_sats is not None
            else max(0, total_out_and_fee - spent_gov - already_spent_overlap)
        )
        # Verify canonical transaction body correspondence against approved intent
        auth_match = (
            tx.intent_context is not None
            and tx.intent_context.digest32() in self.approved_intents
            and tx.intent_context.digest32() not in self.revoked_intents
            and len(resolved_for_body) == len(tx.inputs)
            and tx.tx_body_digest32(resolved_utxos=resolved_for_body) == tx.intent_context.body_digest32()
        )
        new_snap = BranchSnapshot(
            branch_tip=new_tip,
            height=new_height,
            utxos=new_utxos,
            Y0_sats=base_snap.Y0_sats,
            G_sats=base_snap.G_sats + g_delta,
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
            "G_sats": new_snap.G_sats,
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
    wots_kp: MerkleWotsTree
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
        ots_tree_height: int = 5,
    ) -> None:
        if len(lane_roots) != n:
            raise ValueError("lane_roots length must equal n")
        self.n = n
        self.q = q
        self.epoch = 1
        self.epoch_bound = epoch_bound
        self.ots_tree_height = ots_tree_height
        self.seed_material = seed_material
        self.lanes: List[LaneState] = []
        self.revoked_tx_digests: Set[bytes] = set()
        for i in range(n):
            tree = MerkleWotsTree(
                strand="STRAND_B",
                epoch=self.epoch,
                lane_id=f"lane_{i}",
                version=1,
                seed_material=seed_material + f"|{i}".encode(),
                height=ots_tree_height,
            )
            c_priv = (int.from_bytes(sha256(b"CRV17-SECP|" + seed_material + f"|{i}".encode()), "big") % (SECP_N - 1)) + 1
            self.lanes.append(
                LaneState(
                    lane_id=f"lane_{i}",
                    lane_idx=i,
                    version=1,
                    epoch=self.epoch,
                    roots=lane_roots[i],
                    wots_kp=tree,
                    classical_priv=c_priv,
                    classical_xonly=xonly_pubkey_from_priv(c_priv),
                )
            )

    def pk_hashes(self) -> Tuple[bytes, ...]:
        return tuple(l.wots_kp.public_key_hash for l in self.lanes)

    def classical_pubkeys(self) -> Tuple[bytes, ...]:
        return tuple(l.classical_xonly for l in self.lanes)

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
    ) -> Tuple[bool, Tuple[Tuple[int, MerkleWotsSignature], ...], Tuple[Tuple[bytes, bytes], ...], str]:
        if not context_first_ok:
            return False, (), (), "pam_context_first_rejected"
        d = intent.digest32()
        if d in self.revoked_tx_digests:
            return False, (), (), "transaction_revoked"
        eligible = [l for l in self.active_eligible_lanes() if l.lane_idx not in withholding_lanes]
        if len(eligible) < self.q:
            return False, (), (), f"insufficient_quorum_{len(eligible)}_of_{self.q}"
        chosen = eligible[: self.q]
        pq_sigs = tuple((l.lane_idx, l.wots_kp.sign_next(d)) for l in chosen)
        cl_sigs = tuple((l.classical_xonly, schnorr_sign(d, l.classical_priv)) for l in chosen)
        return True, pq_sigs, cl_sigs, "ok"

    def rotate_epoch(self, new_epoch: int, *, excluded_lanes: FrozenSet[int] = frozenset()) -> None:
        """Synchronize all surviving lanes to a new epoch with fresh OTS trees."""
        self.epoch = new_epoch
        for idx, lane in enumerate(self.lanes):
            if idx in excluded_lanes or lane.revoked:
                lane.revoked = True
                lane.online = False
                continue
            new_ver = lane.version + 1
            tag = f"|ep{new_epoch}|lane{idx}|v{new_ver}".encode()
            new_tree = MerkleWotsTree(
                strand="STRAND_B",
                epoch=new_epoch,
                lane_id=lane.lane_id,
                version=new_ver,
                seed_material=self.seed_material + tag,
                height=self.ots_tree_height,
            )
            new_c_priv = (int.from_bytes(sha256(b"CRV17-SECP|" + self.seed_material + tag), "big") % (SECP_N - 1)) + 1
            self.lanes[idx] = LaneState(
                lane_id=lane.lane_id,
                lane_idx=idx,
                version=new_ver,
                epoch=new_epoch,
                roots=lane.roots,
                wots_kp=new_tree,
                classical_priv=new_c_priv,
                classical_xonly=xonly_pubkey_from_priv(new_c_priv),
                online=lane.online,
                compromised=False,
                revoked=False,
            )

    def excise_and_replace_lane(self, lane_idx: int, new_seed_tag: bytes, *, bump_epoch: bool = False) -> LaneState:
        old = self.lanes[lane_idx]
        if bump_epoch:
            self.epoch += 1
        new_ver = old.version + 1
        new_epoch = self.epoch if bump_epoch else old.epoch
        new_tree = MerkleWotsTree(
            strand="STRAND_B",
            epoch=new_epoch,
            lane_id=old.lane_id,
            version=new_ver,
            seed_material=self.seed_material + new_seed_tag,
            height=self.ots_tree_height,
        )
        new_c_priv = (int.from_bytes(sha256(b"CRV17-SECP|" + self.seed_material + new_seed_tag), "big") % (SECP_N - 1)) + 1
        updated = LaneState(
            lane_id=old.lane_id,
            lane_idx=lane_idx,
            version=new_ver,
            epoch=new_epoch,
            roots=frozenset({f"fresh_root_{lane_idx}_v{new_ver}"}),
            wots_kp=new_tree,
            classical_priv=new_c_priv,
            classical_xonly=xonly_pubkey_from_priv(new_c_priv),
            online=True,
            compromised=False,
            revoked=False,
        )
        self.lanes[lane_idx] = updated
        if bump_epoch:
            for other_idx, other in enumerate(self.lanes):
                if other_idx == lane_idx or other.revoked:
                    continue
                other_ver = other.version + 1
                other_tag = new_seed_tag + f"|sync{other_idx}|ep{new_epoch}|v{other_ver}".encode()
                other_tree = MerkleWotsTree(
                    strand="STRAND_B",
                    epoch=new_epoch,
                    lane_id=other.lane_id,
                    version=other_ver,
                    seed_material=self.seed_material + other_tag,
                    height=self.ots_tree_height,
                )
                other_c_priv = (int.from_bytes(sha256(b"CRV17-SECP|" + self.seed_material + other_tag), "big") % (SECP_N - 1)) + 1
                self.lanes[other_idx] = LaneState(
                    lane_id=other.lane_id,
                    lane_idx=other_idx,
                    version=other_ver,
                    epoch=new_epoch,
                    roots=other.roots,
                    wots_kp=other_tree,
                    classical_priv=other_c_priv,
                    classical_xonly=xonly_pubkey_from_priv(other_c_priv),
                    online=other.online,
                    compromised=other.compromised,
                    revoked=False,
                )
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
    consumed_ots_leaves: Set[Tuple[bytes, int]] = field(default_factory=set)
    consumed_wots_pks: Set[bytes] = field(default_factory=set)
    branch_history: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.branch_tip not in self.branch_history:
            self.save_snapshot(self.branch_tip)

    def save_snapshot(self, tip: Optional[str] = None) -> None:
        key = tip or self.branch_tip
        self.branch_history[key] = {
            "block_height": self.block_height,
            "branch_tip": key,
            "utxos": dict(self.utxos),
            "chain_epoch": self.chain_epoch,
            "chain_watermark": self.chain_watermark,
            "chain_revoked_digests": set(self.chain_revoked_digests),
            "pending_triggers": dict(self.pending_triggers),
            "consumed_ots_leaves": set(self.consumed_ots_leaves),
            "consumed_wots_pks": set(self.consumed_wots_pks),
        }

    def reorg_to(self, lca_tip: str, *, new_tip: Optional[str] = None, new_block_height: Optional[int] = None) -> None:
        snap = self.branch_history[lca_tip]
        self.block_height = new_block_height if new_block_height is not None else snap["block_height"]
        self.branch_tip = new_tip if new_tip is not None else snap["branch_tip"]
        self.utxos = dict(snap["utxos"])
        self.chain_epoch = snap["chain_epoch"]
        self.chain_watermark = snap["chain_watermark"]
        self.chain_revoked_digests = set(snap["chain_revoked_digests"])
        self.pending_triggers = dict(snap["pending_triggers"])
        self.consumed_ots_leaves = set(snap["consumed_ots_leaves"])
        self.consumed_wots_pks = set(snap["consumed_wots_pks"])
        self.save_snapshot(self.branch_tip)

    def apply_tx(
        self,
        tx: BitcoinTx,
        *,
        architecture: str,
        q_classical_broken: bool = True,
        new_tip: Optional[str] = None,
        new_block_height: Optional[int] = None,
    ) -> Tuple[bool, str]:
        ok, reason = verify_type2_settlement(
            tx, self, architecture=architecture, q_classical_broken=q_classical_broken
        )
        if not ok:
            return False, reason
        next_tip = new_tip or self.branch_tip
        trigger_height = self.block_height
        first_in = self.utxos[tx.inputs[0]]
        for outp in tx.inputs:
            rec = self.utxos[outp]
            self.pending_triggers.pop(outp, None)
            self.utxos[outp] = UtxoRecord(**{**rec.__dict__, "spent_on_tip": next_tip})
        witnesses = tx.resolved_witnesses()
        for outp, w_i in zip(tx.inputs, witnesses):
            rec = self.utxos[outp]
            if w_i.strand_a_sig is not None and rec.strand_a_pk_hash is not None:
                if isinstance(w_i.strand_a_sig, MerkleWotsSignature):
                    self.consumed_ots_leaves.add((rec.strand_a_pk_hash, w_i.strand_a_sig.leaf_idx))
                elif isinstance(w_i.strand_a_sig, WotsSignature):
                    self.consumed_wots_pks.add(rec.strand_a_pk_hash)
            for idx_b, sig_b in w_i.strand_b_sigs:
                if 0 <= idx_b < len(rec.strand_b_pk_hashes):
                    pk_b = rec.strand_b_pk_hashes[idx_b]
                    if isinstance(sig_b, MerkleWotsSignature):
                        self.consumed_ots_leaves.add((pk_b, sig_b.leaf_idx))
                    elif isinstance(sig_b, WotsSignature):
                        self.consumed_wots_pks.add(pk_b)
            if w_i.recovery_sig is not None and rec.recovery_pk_hash is not None:
                if isinstance(w_i.recovery_sig, MerkleWotsSignature):
                    self.consumed_ots_leaves.add((rec.recovery_pk_hash, w_i.recovery_sig.leaf_idx))
                elif isinstance(w_i.recovery_sig, WotsSignature):
                    self.consumed_wots_pks.add(rec.recovery_pk_hash)
            for idx_r, sig_r in w_i.recovery_sigs:
                if 0 <= idx_r < len(rec.recovery_pk_hashes):
                    pk_r = rec.recovery_pk_hashes[idx_r]
                    if isinstance(sig_r, MerkleWotsSignature):
                        self.consumed_ots_leaves.add((pk_r, sig_r.leaf_idx))
                    elif isinstance(sig_r, WotsSignature):
                        self.consumed_wots_pks.add(pk_r)
        is_vault_trigger = any(w.route_used == "vault_trigger" for w in witnesses)
        for vout_idx, out_spec in enumerate(tx.outputs):
            if is_vault_trigger and vout_idx == 0:
                triggered_utxo = UtxoRecord(
                    **{
                        **first_in.__dict__,
                        "txid": tx.txid,
                        "vout": vout_idx,
                        "amount_sats": out_spec.amount_sats,
                        "vault_stage": "triggered",
                        "triggered_at_height": trigger_height,
                        "spent_on_tip": None,
                    }
                )
                self.utxos[(tx.txid, vout_idx)] = triggered_utxo
                self.pending_triggers[(tx.txid, vout_idx)] = (tx, trigger_height)
            elif out_spec.is_governed_change:
                self.utxos[(tx.txid, vout_idx)] = UtxoRecord(
                    **{
                        **first_in.__dict__,
                        "txid": tx.txid,
                        "vout": vout_idx,
                        "amount_sats": out_spec.amount_sats,
                        "vault_stage": "armed",
                        "triggered_at_height": None,
                        "spent_on_tip": None,
                    }
                )
        if tx.intent_context is not None and architecture == "C2" and any(
            self.utxos[o].script_type == "stateful_c2" for o in tx.inputs
        ):
            wm = (tx.intent_context.watermark_ext, tx.intent_context.seq_nu)
            if wm > self.chain_watermark:
                self.chain_watermark = wm
        if new_block_height is not None:
            self.block_height = new_block_height
        self.branch_tip = next_tip
        self.save_snapshot(self.branch_tip)
        return True, reason


def _verify_pq_witness(
    sig: Any,
    digest32: bytes,
    *,
    expected_strand: str,
    expected_epoch: int,
    expected_lane_id: str,
    expected_pk_hash: bytes,
    chain: Optional[ChainSettlementState] = None,
    in_tx_ots: Optional[Set[Tuple[bytes, int]]] = None,
    in_tx_wots: Optional[Set[bytes]] = None,
) -> Tuple[bool, str]:
    if isinstance(sig, MerkleWotsSignature):
        key = (expected_pk_hash, sig.leaf_idx)
        if chain is not None and key in chain.consumed_ots_leaves:
            return False, "reused_ots_leaf"
        if in_tx_ots is not None and key in in_tx_ots:
            return False, "reused_ots_leaf"
        ok = sig.verify(
            digest32,
            expected_strand=expected_strand,
            expected_epoch=expected_epoch,
            expected_lane_id=expected_lane_id,
            expected_version=sig.version,
            expected_merkle_root=expected_pk_hash,
        )
        if ok and in_tx_ots is not None:
            in_tx_ots.add(key)
        return (True, "ok") if ok else (False, "invalid_sig")
    if isinstance(sig, WotsSignature):
        if chain is not None and expected_pk_hash in chain.consumed_wots_pks:
            return False, "reused_wots_pk"
        if in_tx_wots is not None and expected_pk_hash in in_tx_wots:
            return False, "reused_wots_pk"
        ok = sig.verify(
            digest32,
            expected_strand=expected_strand,
            expected_epoch=expected_epoch,
            expected_lane_id=expected_lane_id,
            expected_version=sig.version,
            expected_pk_hash=expected_pk_hash,
        )
        if ok and in_tx_wots is not None:
            in_tx_wots.add(expected_pk_hash)
        return (True, "ok") if ok else (False, "invalid_sig")
    return False, "unsupported_pq_sig"


def _verify_classical_hybrid(
    utxo: UtxoRecord,
    witness: PerInputWitness,
    digest32: bytes,
) -> Tuple[bool, str]:
    if utxo.classical_pubkeys_xonly:
        allowed = set(utxo.classical_pubkeys_xonly)
        required = max(1, utxo.strand_b_threshold)
        verified_pks: Set[bytes] = set()
        for pk, sig in witness.classical_sigs:
            if pk in allowed and pk not in verified_pks and schnorr_verify(digest32, pk, sig):
                verified_pks.add(pk)
        if len(verified_pks) < required:
            return False, "invalid_classical_hybrid_sig"
        return True, "ok"
    if utxo.classical_pubkey_xonly is not None:
        for pk, sig in witness.classical_sigs:
            if pk == utxo.classical_pubkey_xonly and schnorr_verify(digest32, pk, sig):
                return True, "ok"
        return False, "invalid_classical_hybrid_sig"
    return False, "missing_classical_key_commitment"


def verify_type1_annealing(
    strand_a: StrandALedgerPlane,
    strand_b: StrandBCommittee,
    intent: CanonicalIntent,
    sig_a: Optional[Any],
    sigs_b: Sequence[Tuple[int, Any]],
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
    if sig_a is None:
        return False, "C_AB_strandA_sig_invalid"
    ok_sig_a, _ = _verify_pq_witness(
        sig_a,
        d,
        expected_strand="STRAND_A",
        expected_epoch=strand_a.current_tree.epoch,
        expected_lane_id="ledger_A",
        expected_pk_hash=strand_a.current_tree.public_key_hash,
    )
    if not ok_sig_a:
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
        ok_sb, _ = _verify_pq_witness(
            sb,
            d,
            expected_strand="STRAND_B",
            expected_epoch=lane.epoch,
            expected_lane_id=lane.lane_id,
            expected_pk_hash=lane.wots_kp.public_key_hash,
        )
        if ok_sb:
            seen_lanes.add(idx)
            valid_b += 1
    if valid_b < strand_b.q:
        return False, f"W_B_insufficient_valid_{valid_b}_of_{strand_b.q}"
    return True, "V1_authorized"


def _ab_verify_schnorr(
    witness: PerInputWitness,
    expected_pk: Optional[bytes],
    d_full: bytes,
    d_plain: Optional[bytes],
) -> bool:
    if expected_pk is None or not witness.classical_sigs:
        return False
    for pk, sig in witness.classical_sigs:
        if pk == expected_pk and (
            schnorr_verify(d_full, pk, sig)
            or (d_plain is not None and schnorr_verify(d_plain, pk, sig))
        ):
            return True
    return False


def _verify_ab_single_input(
    utxo: UtxoRecord,
    witness: PerInputWitness,
    tx: BitcoinTx,
    resolved_utxos: Sequence[UtxoRecord],
    *,
    q_classical_broken: bool,
) -> Tuple[bool, str]:
    d_full = tx.sighash_digest32(tx.sighash_mode, resolved_utxos=resolved_utxos)
    d_plain = tx.sighash_digest32(tx.sighash_mode) if tx.intent_context is None else None
    if utxo.script_type == "p2wpkh" and witness.route_used == "classical_only":
        if q_classical_broken and utxo.classical_pubkey_xonly is not None:
            return True, "accepted_p2wpkh_classical"
        if _ab_verify_schnorr(witness, utxo.classical_pubkey_xonly, d_full, d_plain):
            return True, "accepted_p2wpkh_sig"
        return False, "invalid_p2wpkh_sig"
    if utxo.script_type == "p2tr":
        if witness.route_used == "taproot_keypath":
            if q_classical_broken and utxo.taproot_internal_xonly is not None:
                return True, "accepted_p2tr_keypath_Q_bypass"
            if _ab_verify_schnorr(witness, utxo.taproot_internal_xonly, d_full, d_plain):
                return True, "accepted_p2tr_keypath_sig"
            return False, "invalid_p2tr_keypath"
        if witness.route_used == "static_hash_classical":
            if (
                witness.static_preimages
                and utxo.static_hash_lock is not None
                and sha256(witness.static_preimages[0]) == utxo.static_hash_lock
                and (q_classical_broken or _ab_verify_schnorr(witness, utxo.classical_pubkey_xonly, d_full, d_plain))
            ):
                return True, "accepted_p2tr_static_hash_leaf"
            return False, "invalid_p2tr_script"
    if utxo.script_type == "p2wsh_static_hash":
        if (
            witness.static_preimages
            and utxo.static_hash_lock is not None
            and sha256(witness.static_preimages[0]) == utxo.static_hash_lock
            and (q_classical_broken or _ab_verify_schnorr(witness, utxo.classical_pubkey_xonly, d_full, d_plain))
        ):
            return True, "accepted_p2wsh_static_hash"
        return False, "invalid_p2wsh_static_hash"
    return False, "unsupported_type2_route"


def verify_type2_settlement(
    tx: BitcoinTx,
    chain: ChainSettlementState,
    *,
    architecture: str,  # "A", "B", "C1", "C2"
    q_classical_broken: bool = True,
) -> Tuple[bool, str]:
    """External Type 2 settlement verifier.

    - A & B: Standard Bitcoin rules (ALL inputs checked independently).
    - C1: Stateless conjunctive Classical AND PQ Strand A AND PQ Strand B over canonical SIGHASH_ALL (ALL inputs checked).
    - C2: C1 + stateful delayed vault clawback and consensus-stateful epoch/watermark/revocation (ALL inputs checked).
    """
    if not tx.inputs:
        return False, "no_inputs"
    resolved_utxos: List[UtxoRecord] = []
    for outp in tx.inputs:
        rec = chain.utxos.get(outp)
        if rec is None or rec.spent_on_tip is not None:
            return False, "missing_or_double_spent_input"
        resolved_utxos.append(rec)
    if tx.locktime > chain.block_height:
        return False, "non_final_locktime"
    in_sum = sum(u.amount_sats for u in resolved_utxos)
    out_sum = sum(o.amount_sats for o in tx.outputs)
    if out_sum + tx.fee_sats != in_sum or tx.fee_sats < 0:
        return False, "bad_value_conservation"

    try:
        witnesses = tx.resolved_witnesses()
    except ValueError as exc:
        msg = str(exc).lower()
        if "missing per_input_witnesses" in msg:
            return False, "missing_per_input_witnesses"
        return False, "witness_input_count_mismatch"

    if architecture in {"A", "B"}:
        first_reason = ""
        for idx, (utxo_i, w_i) in enumerate(zip(resolved_utxos, witnesses)):
            ok_i, r_i = _verify_ab_single_input(
                utxo_i, w_i, tx, resolved_utxos, q_classical_broken=q_classical_broken
            )
            if not ok_i:
                return False, r_i if idx == 0 else f"input_{idx}:{r_i}"
            if idx == 0:
                first_reason = r_i
        return True, first_reason

    # Architecture C1 & C2: Mandatory conjunctive Classical + PQ, SIGHASH_ALL, canonical body + branch + epoch across ALL inputs.
    if tx.sighash_mode != "SIGHASH_ALL":
        return False, "rejected_non_canonical_sighash"
    if tx.intent_context is None:
        return False, "missing_canonical_intent_commitment"
    if tx.tx_body_digest32(resolved_utxos=resolved_utxos) != tx.intent_context.body_digest32():
        return False, "tx_intent_body_mismatch"
    if tx.intent_context.branch_tip != chain.branch_tip:
        return False, "rejected_branch_mismatch"
    for utxo_i in resolved_utxos:
        if tx.intent_context.epoch != utxo_i.epoch:
            return False, "rejected_epoch_mismatch"

    d = tx.intent_context.digest32()
    final_reason = "accepted_c1_conjunctive_pq" if architecture == "C1" else "accepted_c2_conjunctive_pq"
    in_tx_ots: Set[Tuple[bytes, int]] = set()
    in_tx_wots: Set[bytes] = set()

    for idx, (utxo_i, w_i) in enumerate(zip(resolved_utxos, witnesses)):
        prefix = "" if idx == 0 else f"input_{idx}:"

        if architecture == "C2" and w_i.route_used == "vault_recover":
            if utxo_i.recovery_dest is None or len(tx.outputs) != 1 or tx.outputs[0].dest != utxo_i.recovery_dest:
                return False, f"{prefix}rejected_c2_recovery_dest_mismatch"
            if tx.fee_sats > max(100_000, in_sum // 20):
                return False, f"{prefix}rejected_c2_excessive_recovery_fee"
            if utxo_i.recovery_pk_hashes:
                seen_rec: Set[int] = set()
                valid_rec = 0
                for r_idx, r_sig in w_i.recovery_sigs:
                    if r_idx in seen_rec or not (0 <= r_idx < len(utxo_i.recovery_pk_hashes)):
                        continue
                    ok_r, r_err = _verify_pq_witness(
                        r_sig,
                        d,
                        expected_strand="RECOVERY",
                        expected_epoch=utxo_i.epoch,
                        expected_lane_id=f"recovery_{r_idx}",
                        expected_pk_hash=utxo_i.recovery_pk_hashes[r_idx],
                        chain=chain,
                        in_tx_ots=in_tx_ots,
                        in_tx_wots=in_tx_wots,
                    )
                    if ok_r:
                        seen_rec.add(r_idx)
                        valid_rec += 1
                    elif r_err in {"reused_ots_leaf", "reused_wots_pk"}:
                        return False, f"{prefix}rejected_reused_ots_leaf"
                if valid_rec < utxo_i.recovery_threshold:
                    return False, f"{prefix}invalid_recovery_sig"
            else:
                if utxo_i.recovery_pk_hash is None or w_i.recovery_sig is None:
                    return False, f"{prefix}missing_recovery_witness"
                ok_rec, r_err = _verify_pq_witness(
                    w_i.recovery_sig,
                    d,
                    expected_strand="RECOVERY",
                    expected_epoch=utxo_i.epoch,
                    expected_lane_id="recovery_0",
                    expected_pk_hash=utxo_i.recovery_pk_hash,
                    chain=chain,
                    in_tx_ots=in_tx_ots,
                    in_tx_wots=in_tx_wots,
                )
                if not ok_rec:
                    code = "rejected_reused_ots_leaf" if r_err in {"reused_ots_leaf", "reused_wots_pk"} else "invalid_recovery_sig"
                    return False, f"{prefix}{code}"
            if idx == 0:
                final_reason = "accepted_c2_vault_recovery"
            continue

        # 1. Genuine hybrid verification: Classical Schnorr MUST verify cleanly
        ok_cl, cl_err = _verify_classical_hybrid(utxo_i, w_i, d)
        if not ok_cl:
            return False, f"{prefix}{cl_err}"

        # 2. Strand A PQ verification (+ single-use OTS check)
        if utxo_i.strand_a_pk_hash is None or w_i.strand_a_sig is None:
            return False, f"{prefix}missing_strand_a_witness"
        ok_a, a_err = _verify_pq_witness(
            w_i.strand_a_sig,
            d,
            expected_strand="STRAND_A",
            expected_epoch=utxo_i.epoch,
            expected_lane_id="ledger_A",
            expected_pk_hash=utxo_i.strand_a_pk_hash,
            chain=chain,
            in_tx_ots=in_tx_ots,
            in_tx_wots=in_tx_wots,
        )
        if not ok_a:
            code = "rejected_reused_ots_leaf" if a_err in {"reused_ots_leaf", "reused_wots_pk"} else "invalid_strand_a_pq_sig"
            return False, f"{prefix}{code}"

        # 3. Strand B q-of-n distinct PQ verification (+ single-use OTS check)
        seen: Set[int] = set()
        valid_b = 0
        for b_idx, sig_b in w_i.strand_b_sigs:
            if b_idx in seen or not (0 <= b_idx < len(utxo_i.strand_b_pk_hashes)):
                continue
            ok_b, b_err = _verify_pq_witness(
                sig_b,
                d,
                expected_strand="STRAND_B",
                expected_epoch=utxo_i.epoch,
                expected_lane_id=f"lane_{b_idx}",
                expected_pk_hash=utxo_i.strand_b_pk_hashes[b_idx],
                chain=chain,
                in_tx_ots=in_tx_ots,
                in_tx_wots=in_tx_wots,
            )
            if ok_b:
                seen.add(b_idx)
                valid_b += 1
            elif b_err in {"reused_ots_leaf", "reused_wots_pk"}:
                return False, f"{prefix}rejected_reused_ots_leaf"
        if valid_b < utxo_i.strand_b_threshold:
            return False, f"{prefix}insufficient_strand_b_pq_{valid_b}_of_{utxo_i.strand_b_threshold}"

        if architecture == "C1":
            continue

        # Architecture C2 additional consensus checks per input:
        if utxo_i.script_type == "stateful_c2":
            if d in chain.chain_revoked_digests:
                return False, f"{prefix}rejected_c2_onchain_revoked"
            wm = (tx.intent_context.watermark_ext, tx.intent_context.seq_nu)
            if tx.claimed_watermark != (0, 0) and tx.claimed_watermark != wm:
                return False, f"{prefix}rejected_c2_watermark_mismatch"
            cw = chain.chain_watermark
            if not (wm[0] > cw[0] or (wm[0] == cw[0] and wm[1] > cw[1])):
                return False, f"{prefix}rejected_c2_stale_onchain_watermark"
            if idx == 0:
                final_reason = "accepted_c2_stateful_pq"
            continue

        if utxo_i.script_type == "vault_csv_pq":
            if w_i.route_used == "vault_finalize":
                if utxo_i.vault_stage != "triggered" or utxo_i.triggered_at_height is None:
                    return False, f"{prefix}rejected_c2_vault_not_triggered"
                if chain.block_height < utxo_i.triggered_at_height + utxo_i.vault_delay_blocks:
                    return False, f"{prefix}rejected_c2_vault_delay_not_elapsed"
                if idx == 0:
                    final_reason = "accepted_c2_vault_finalized"
            elif w_i.route_used == "vault_trigger":
                if utxo_i.vault_stage != "armed":
                    return False, f"{prefix}rejected_c2_vault_already_triggered"
                if len(tx.outputs) != 1 or not tx.outputs[0].is_governed_change:
                    return False, f"{prefix}rejected_c2_vault_trigger_must_preserve_vault_output"
                if idx == 0:
                    final_reason = "accepted_c2_vault_triggered"
            else:
                return False, f"{prefix}rejected_invalid_vault_route"

    return True, final_reason
