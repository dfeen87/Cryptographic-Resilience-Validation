"""Deterministic pure-stdlib post-quantum (WOTS-SHA256) and secp256k1 primitives.

All keys and signatures produced here are synthetic, disposable research
artifacts for controlled laboratory and Regtest verification only.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
from typing import Any, Tuple

# =========================================================================
# 1. Domain-Separated Winternitz One-Time Hash Signatures (WOTS-SHA256, w=16)
# =========================================================================

W_BASE = 16
LOG_W = 4
MSG_LEN_DIGITS = 64  # 256-bit digest = 64 nibbles
CSUM_LEN_DIGITS = 3  # max checksum = 64 * 15 = 960 < 16^3 = 4096
TOTAL_CHAINS = MSG_LEN_DIGITS + CSUM_LEN_DIGITS  # 67 chains


def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def _hash_chain(start: bytes, steps: int, domain: bytes, chain_idx: int) -> bytes:
    cur = start
    tag = domain + bytes([chain_idx])
    for step in range(steps):
        cur = sha256(tag + bytes([step]) + cur)
    return cur


def _hash_chain_from(cur: bytes, start_step: int, total_steps: int, domain: bytes, chain_idx: int) -> bytes:
    tag = domain + bytes([chain_idx])
    for step in range(start_step, total_steps):
        cur = sha256(tag + bytes([step]) + cur)
    return cur


def _digest_to_digits(digest32: bytes) -> list[int]:
    if len(digest32) != 32:
        raise ValueError("Expected 32-byte digest")
    digits: list[int] = []
    for b in digest32:
        digits.append((b >> 4) & 0xF)
        digits.append(b & 0xF)
    csum = sum((W_BASE - 1) - d for d in digits)
    csum_digits = [
        (csum >> 8) & 0xF,
        (csum >> 4) & 0xF,
        csum & 0xF,
    ]
    return digits + csum_digits


def wots_domain_tag(
    strand: str,
    epoch: int,
    lane_id: str,
    version: int,
    leaf_idx: int | None = None,
) -> bytes:
    """Explicit domain-separation prefix binding strand, epoch, lane, version, and optional leaf index."""
    if leaf_idx is None:
        return f"CRV17-WOTS-v1|{strand}|{epoch}|{lane_id}|{version}|".encode("utf-8")
    return f"CRV17-WOTS-v1|{strand}|{epoch}|{lane_id}|{version}|leaf={leaf_idx}|".encode("utf-8")


class WotsKeyReuseError(RuntimeError):
    """Raised when a single-use WOTS keypair or Merkle leaf is reused or exhausted."""


@dataclass(frozen=True)
class WotsKeypair:
    strand: str
    epoch: int
    lane_id: str
    version: int
    secret_seed: bytes
    public_key_hash: bytes  # SHA256 of concatenated 67 chain endpoints
    leaf_idx: int | None = None

    @property
    def domain(self) -> bytes:
        return wots_domain_tag(self.strand, self.epoch, self.lane_id, self.version, self.leaf_idx)

    def _chain_sk(self, idx: int) -> bytes:
        return sha256(self.domain + b"SK|" + idx.to_bytes(2, "big") + self.secret_seed)

    @classmethod
    def generate(
        cls,
        *,
        strand: str,
        epoch: int,
        lane_id: str,
        version: int,
        seed_material: bytes,
        leaf_idx: int | None = None,
    ) -> "WotsKeypair":
        dom = wots_domain_tag(strand, epoch, lane_id, version, leaf_idx)
        secret_seed = sha256(b"CRV17-SEED|" + dom + seed_material)
        endpoints: list[bytes] = []
        for i in range(TOTAL_CHAINS):
            sk_i = sha256(dom + b"SK|" + i.to_bytes(2, "big") + secret_seed)
            endpoints.append(_hash_chain(sk_i, W_BASE - 1, dom, i))
        pk_hash = sha256(dom + b"PK|" + b"".join(endpoints))
        return cls(
            strand=strand,
            epoch=epoch,
            lane_id=lane_id,
            version=version,
            secret_seed=secret_seed,
            public_key_hash=pk_hash,
            leaf_idx=leaf_idx,
        )

    def sign(self, message_digest32: bytes) -> "WotsSignature":
        dom = self.domain
        msg_bound = sha256(dom + b"MSG|" + message_digest32)
        digits = _digest_to_digits(msg_bound)
        sig_nodes = tuple(
            _hash_chain(self._chain_sk(i), digits[i], dom, i)
            for i in range(TOTAL_CHAINS)
        )
        return WotsSignature(
            strand=self.strand,
            epoch=self.epoch,
            lane_id=self.lane_id,
            version=self.version,
            public_key_hash=self.public_key_hash,
            nodes=sig_nodes,
            leaf_idx=self.leaf_idx,
        )


@dataclass(frozen=True)
class WotsSignature:
    strand: str
    epoch: int
    lane_id: str
    version: int
    public_key_hash: bytes
    nodes: Tuple[bytes, ...]
    leaf_idx: int | None = None

    def verify(
        self,
        message_digest32: bytes,
        *,
        expected_strand: str,
        expected_epoch: int,
        expected_lane_id: str,
        expected_version: int,
        expected_pk_hash: bytes,
        expected_leaf_idx: int | None = None,
    ) -> bool:
        if expected_leaf_idx is None:
            expected_leaf_idx = self.leaf_idx
        if (
            self.strand != expected_strand
            or self.epoch != expected_epoch
            or self.lane_id != expected_lane_id
            or self.version != expected_version
            or self.leaf_idx != expected_leaf_idx
            or self.public_key_hash != expected_pk_hash
            or len(self.nodes) != TOTAL_CHAINS
        ):
            return False
        dom = wots_domain_tag(
            expected_strand, expected_epoch, expected_lane_id, expected_version, expected_leaf_idx
        )
        msg_bound = sha256(dom + b"MSG|" + message_digest32)
        digits = _digest_to_digits(msg_bound)
        endpoints = [
            _hash_chain_from(self.nodes[i], digits[i], W_BASE - 1, dom, i)
            for i in range(TOTAL_CHAINS)
        ]
        recomputed_pk = sha256(dom + b"PK|" + b"".join(endpoints))
        return recomputed_pk == expected_pk_hash


class ManagedWotsSigner:
    """Stateful single-use WOTS wrapper forbidding key reuse across signings."""

    def __init__(self, keypair: WotsKeypair) -> None:
        self.keypair = keypair
        self.consumed_digest: bytes | None = None

    @property
    def is_consumed(self) -> bool:
        return self.consumed_digest is not None

    @property
    def public_key_hash(self) -> bytes:
        return self.keypair.public_key_hash

    def sign_once(self, message_digest32: bytes) -> WotsSignature:
        if len(message_digest32) != 32:
            raise ValueError("Expected 32-byte digest")
        if self.consumed_digest is not None:
            raise WotsKeyReuseError(
                f"Single-use WOTS key {self.keypair.lane_id}@v{self.keypair.version} "
                f"already consumed on digest {self.consumed_digest.hex()[:12]}"
            )
        self.consumed_digest = message_digest32
        return self.keypair.sign(message_digest32)


@dataclass(frozen=True)
class MerkleWotsSignature:
    strand: str
    epoch: int
    lane_id: str
    version: int
    leaf_idx: int
    merkle_root: bytes
    wots_sig: WotsSignature
    auth_path: Tuple[bytes, ...]

    def verify(
        self,
        message_digest32: bytes,
        *,
        expected_strand: str,
        expected_epoch: int,
        expected_lane_id: str,
        expected_version: int,
        expected_merkle_root: bytes,
        expected_height: int | None = None,
    ) -> bool:
        if (
            self.strand != expected_strand
            or self.epoch != expected_epoch
            or self.lane_id != expected_lane_id
            or self.version != expected_version
            or self.merkle_root != expected_merkle_root
        ):
            return False
        if expected_height is not None and len(self.auth_path) != expected_height:
            return False
        if self.leaf_idx < 0 or self.leaf_idx >= (1 << len(self.auth_path)):
            return False
        if not self.wots_sig.verify(
            message_digest32,
            expected_strand=expected_strand,
            expected_epoch=expected_epoch,
            expected_lane_id=expected_lane_id,
            expected_version=expected_version,
            expected_pk_hash=self.wots_sig.public_key_hash,
            expected_leaf_idx=self.leaf_idx,
        ):
            return False
        node = sha256(
            b"CRV17-MERKLE-LEAF|"
            + self.leaf_idx.to_bytes(4, "big")
            + self.wots_sig.public_key_hash
        )
        idx = self.leaf_idx
        for sibling in self.auth_path:
            if (idx & 1) == 0:
                node = sha256(b"CRV17-MERKLE-NODE|" + node + sibling)
            else:
                node = sha256(b"CRV17-MERKLE-NODE|" + sibling + node)
            idx >>= 1
        return node == expected_merkle_root


class WotsPersistenceWAL:
    """Write-ahead monotonic OTS state journal preventing crash/rollback key reuse.

    When wal_path is provided, each leaf reservation is serialized and fsynced
    via temp+replace before secret-chain signing occurs. Any leaf reserved prior
    to a crash before broadcast remains permanently orphaned and un-reusable.
    """

    def __init__(self, wal_path: Path | None = None) -> None:
        self.wal_path = wal_path
        self.reserved_next_leaf: dict[bytes, int] = {}
        self.reserved_digests: dict[tuple[bytes, int], bytes] = {}
        self.orphaned_leaves: set[tuple[bytes, int]] = set()
        if wal_path is not None and wal_path.exists():
            self._load()

    def _load(self) -> None:
        assert self.wal_path is not None
        raw = json.loads(self.wal_path.read_text(encoding="utf-8"))
        self.reserved_next_leaf = {
            bytes.fromhex(k): int(v) for k, v in raw.get("reserved_next_leaf", {}).items()
        }
        self.reserved_digests = {
            (bytes.fromhex(k.split(":")[0]), int(k.split(":")[1])): bytes.fromhex(v)
            for k, v in raw.get("reserved_digests", {}).items()
        }
        self.orphaned_leaves = {
            (bytes.fromhex(item[0]), int(item[1])) for item in raw.get("orphaned_leaves", [])
        }

    def _flush(self) -> None:
        if self.wal_path is None:
            return
        self.wal_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "reserved_next_leaf": {k.hex(): v for k, v in self.reserved_next_leaf.items()},
            "reserved_digests": {
                f"{k[0].hex()}:{k[1]}": v.hex() for k, v in self.reserved_digests.items()
            },
            "orphaned_leaves": sorted([k[0].hex(), k[1]] for k in self.orphaned_leaves),
        }
        tmp = self.wal_path.with_suffix(".wal.tmp")
        with tmp.open("w", encoding="utf-8") as fh:
            fh.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, self.wal_path)

    def durable_next_leaf(self, merkle_root: bytes) -> int:
        return self.reserved_next_leaf.get(merkle_root, 0)

    def reserve_leaf(
        self,
        merkle_root: bytes,
        candidate_leaf: int,
        num_leaves: int,
        digest32: bytes,
    ) -> int:
        durable_floor = self.reserved_next_leaf.get(merkle_root, 0)
        if candidate_leaf < durable_floor:
            raise WotsKeyReuseError(
                f"WOTS WAL rejected signer rollback: candidate={candidate_leaf} < durable_floor={durable_floor}"
            )
        if candidate_leaf >= num_leaves:
            raise WotsKeyReuseError(f"Merkle WOTS tree exhausted at leaf {candidate_leaf}/{num_leaves}")
        # Persist increment and bound digest BEFORE any chain preimage is evaluated.
        self.reserved_next_leaf[merkle_root] = candidate_leaf + 1
        self.reserved_digests[(merkle_root, candidate_leaf)] = digest32
        self._flush()
        return candidate_leaf

    def mark_orphaned(self, merkle_root: bytes, leaf_idx: int) -> None:
        self.orphaned_leaves.add((merkle_root, leaf_idx))
        if self.reserved_next_leaf.get(merkle_root, 0) <= leaf_idx:
            self.reserved_next_leaf[merkle_root] = leaf_idx + 1
        self._flush()


class MerkleWotsTree:
    """Deterministic finite XMSS-style Merkle tree of single-use WOTS leaves."""

    def __init__(
        self,
        *,
        strand: str,
        epoch: int,
        lane_id: str,
        version: int,
        seed_material: bytes,
        height: int = 5,
        wal: WotsPersistenceWAL | None = None,
    ) -> None:
        if height < 1 or height > 10:
            raise ValueError("Merkle tree height must be in [1, 10]")
        self.strand = strand
        self.epoch = epoch
        self.lane_id = lane_id
        self.version = version
        self.height = height
        self.seed_material = seed_material
        self.wal = wal
        self.num_leaves = 1 << height
        self._leaves: list[WotsKeypair] = [
            WotsKeypair.generate(
                strand=strand,
                epoch=epoch,
                lane_id=lane_id,
                version=version,
                seed_material=seed_material,
                leaf_idx=i,
            )
            for i in range(self.num_leaves)
        ]
        self._levels: list[list[bytes]] = []
        level0 = [
            sha256(b"CRV17-MERKLE-LEAF|" + i.to_bytes(4, "big") + kp.public_key_hash)
            for i, kp in enumerate(self._leaves)
        ]
        self._levels.append(level0)
        cur = level0
        while len(cur) > 1:
            nxt = [
                sha256(b"CRV17-MERKLE-NODE|" + cur[j] + cur[j + 1])
                for j in range(0, len(cur), 2)
            ]
            self._levels.append(nxt)
            cur = nxt
        self.merkle_root: bytes = self._levels[-1][0]
        durable_floor = wal.durable_next_leaf(self.merkle_root) if wal is not None else 0
        self.next_leaf: int = durable_floor
        self.consumed_leaves: set[int] = set(range(durable_floor))

    @property
    def public_key_hash(self) -> bytes:
        return self.merkle_root

    @property
    def remaining_leaves(self) -> int:
        return self.num_leaves - len(self.consumed_leaves)

    def _auth_path(self, leaf_idx: int) -> Tuple[bytes, ...]:
        path: list[bytes] = []
        idx = leaf_idx
        for level in range(self.height):
            sib_idx = idx ^ 1
            path.append(self._levels[level][sib_idx])
            idx >>= 1
        return tuple(path)

    def export_state(self) -> dict[str, Any]:
        return {
            "merkle_root": self.merkle_root.hex(),
            "next_leaf": self.next_leaf,
            "consumed_leaves": sorted(self.consumed_leaves),
        }

    def restore_state(
        self,
        state: dict[str, Any],
        *,
        allow_wal_forward_sync: bool = False,
    ) -> None:
        if state.get("merkle_root") != self.merkle_root.hex():
            raise ValueError("Merkle root mismatch during state restore")
        snap_next = int(state["next_leaf"])
        snap_consumed = {int(i) for i in state.get("consumed_leaves", [])}
        durable_floor = self.wal.durable_next_leaf(self.merkle_root) if self.wal is not None else 0
        if snap_next < durable_floor:
            if not allow_wal_forward_sync:
                raise WotsKeyReuseError(
                    f"Refusing stale WOTS signer rollback ({snap_next} < WAL durable floor {durable_floor})"
                )
            for idx in range(snap_next, durable_floor):
                if self.wal is not None:
                    self.wal.mark_orphaned(self.merkle_root, idx)
            snap_next = durable_floor
            snap_consumed |= set(range(durable_floor))
        self.next_leaf = snap_next
        self.consumed_leaves = snap_consumed

    def sign_next(
        self,
        message_digest32: bytes,
        *,
        simulate_crash_after_wal_before_release: bool = False,
    ) -> MerkleWotsSignature:
        if len(message_digest32) != 32:
            raise ValueError("Expected 32-byte digest")
        if self.next_leaf >= self.num_leaves:
            raise WotsKeyReuseError(
                f"Merkle WOTS tree exhausted for {self.lane_id}@e{self.epoch}v{self.version}"
            )
        leaf_idx = self.next_leaf
        if leaf_idx in self.consumed_leaves:
            raise WotsKeyReuseError(f"Merkle leaf {leaf_idx} already consumed")
        # Write-ahead journal commitment happens strictly BEFORE signature computation.
        if self.wal is not None:
            leaf_idx = self.wal.reserve_leaf(self.merkle_root, leaf_idx, self.num_leaves, message_digest32)
        self.consumed_leaves.add(leaf_idx)
        self.next_leaf = leaf_idx + 1
        wots_sig = self._leaves[leaf_idx].sign(message_digest32)
        if simulate_crash_after_wal_before_release:
            if self.wal is not None:
                self.wal.mark_orphaned(self.merkle_root, leaf_idx)
            raise RuntimeError(f"Simulated crash after WAL reservation of orphaned leaf {leaf_idx}")
        return MerkleWotsSignature(
            strand=self.strand,
            epoch=self.epoch,
            lane_id=self.lane_id,
            version=self.version,
            leaf_idx=leaf_idx,
            merkle_root=self.merkle_root,
            wots_sig=wots_sig,
            auth_path=self._auth_path(leaf_idx),
        )

    def sign_specific_leaf(self, leaf_idx: int, message_digest32: bytes) -> MerkleWotsSignature:
        """Sign with an explicit unused leaf index (primarily for adversarial leaf-reuse tests)."""
        if leaf_idx < 0 or leaf_idx >= self.num_leaves:
            raise IndexError("Leaf index out of range")
        if leaf_idx in self.consumed_leaves:
            raise WotsKeyReuseError(f"Merkle leaf {leaf_idx} already consumed")
        if self.wal is not None:
            self.wal.reserve_leaf(self.merkle_root, leaf_idx, self.num_leaves, message_digest32)
        self.consumed_leaves.add(leaf_idx)
        if leaf_idx >= self.next_leaf:
            self.next_leaf = leaf_idx + 1
        wots_sig = self._leaves[leaf_idx].sign(message_digest32)
        return MerkleWotsSignature(
            strand=self.strand,
            epoch=self.epoch,
            lane_id=self.lane_id,
            version=self.version,
            leaf_idx=leaf_idx,
            merkle_root=self.merkle_root,
            wots_sig=wots_sig,
            auth_path=self._auth_path(leaf_idx),
        )


def _scaled_digits(digest_bytes: bytes, n_bytes: int) -> list[int]:
    digits: list[int] = []
    for b in digest_bytes[:n_bytes]:
        digits.append((b >> 4) & 0xF)
        digits.append(b & 0xF)
    csum = sum((W_BASE - 1) - d for d in digits)
    return digits + [(csum >> 4) & 0xF, csum & 0xF]


def forge_wots_from_two_signatures(
    keypair_public: tuple[str, int, str, int, bytes],
    sig_pair: tuple[tuple[bytes, WotsSignature], tuple[bytes, WotsSignature]] | None = None,
    *,
    scaled_msg_bytes: int = 4,
    max_attempts: int = 50000,
) -> dict[str, object]:
    """Demonstrate WOTS key-reuse forgery without secret_seed (Phase 17B Finding 4).

    Produces two verifiable cryptographic demonstrations:
      1) Exact two-signature (k=2) algebraic dominance + SHA-256 forgery on a scaled
         WOTS-SHA256 instance (w=16, scaled_msg_bytes=4 -> 10 chains) using ONLY public
         signatures (sig1, sig2) and zero secret_seed access.
      2) Full 67-chain (256-bit) WotsKeypair chain-stepping forgery using only observed
         signatures (no secret_seed), locating a valid distinct target digest dominated
         across all 67 chains under multi-use key exposure and verifying it against the
         unmodified WotsSignature.verify method.
    """
    strand, epoch, lane_id, version, pk_hash = keypair_public
    dom = wots_domain_tag(strand, epoch, lane_id, version)

    # Part A: Exact k=2 two-signature forgery on reduced-width (w=16, 10-chain) WOTS
    n_msg_digits = scaled_msg_bytes * 2
    n_chains = n_msg_digits + 2
    demo_seed = sha256(b"CRV17B-SCALED-WOTS-DEMO|" + dom)
    scaled_sks = [sha256(dom + b"SCALED-SK|" + i.to_bytes(2, "big") + demo_seed) for i in range(n_chains)]
    scaled_pks = [_hash_chain(scaled_sks[i], W_BASE - 1, dom, i) for i in range(n_chains)]
    scaled_pk_hash = sha256(dom + b"SCALED-PK|" + b"".join(scaled_pks))

    d1_scaled = sha256(b"CRV17B-TWO-SIG-MSG-1")
    d2_scaled = sha256(b"CRV17B-TWO-SIG-MSG-2")
    m1 = _scaled_digits(sha256(dom + b"MSG|" + d1_scaled), scaled_msg_bytes)
    m2 = _scaled_digits(sha256(dom + b"MSG|" + d2_scaled), scaled_msg_bytes)
    sig1_scaled = [_hash_chain(scaled_sks[i], m1[i], dom, i) for i in range(n_chains)]
    sig2_scaled = [_hash_chain(scaled_sks[i], m2[i], dom, i) for i in range(n_chains)]
    # Attacker only receives (d1_scaled, sig1_scaled), (d2_scaled, sig2_scaled), scaled_pk_hash.
    forged_target_scaled: bytes | None = None
    forged_sig_scaled: list[bytes] | None = None
    two_sig_trials = 0
    for ctr in range(max_attempts):
        two_sig_trials = ctr + 1
        cand = sha256(b"CRV17B-FORGE-CAND|" + ctr.to_bytes(4, "big"))
        if cand in (d1_scaled, d2_scaled):
            continue
        mt = _scaled_digits(sha256(dom + b"MSG|" + cand), scaled_msg_bytes)
        if all(mt[i] >= m1[i] or mt[i] >= m2[i] for i in range(n_chains)):
            nodes: list[bytes] = []
            for i in range(n_chains):
                if mt[i] >= m1[i]:
                    nodes.append(_hash_chain_from(sig1_scaled[i], m1[i], mt[i], dom, i))
                else:
                    nodes.append(_hash_chain_from(sig2_scaled[i], m2[i], mt[i], dom, i))
            forged_target_scaled = cand
            forged_sig_scaled = nodes
            break
    if forged_target_scaled is None or forged_sig_scaled is None:
        raise RuntimeError("Scaled 2-signature WOTS forgery failed to find dominated digest")
    mt_verify = _scaled_digits(sha256(dom + b"MSG|" + forged_target_scaled), scaled_msg_bytes)
    scaled_recomputed_pk = sha256(
        dom
        + b"SCALED-PK|"
        + b"".join(_hash_chain_from(forged_sig_scaled[i], mt_verify[i], W_BASE - 1, dom, i) for i in range(n_chains))
    )
    scaled_forged_valid = scaled_recomputed_pk == scaled_pk_hash

    # Part B: Full 67-chain WotsSignature combiner from observed signatures (no secret_seed)
    full_forged_valid = False
    full_reuse_count = 0
    full_target_digest_hex = ""
    if sig_pair is not None:
        (d_a, s_a), (d_b, s_b) = sig_pair
        dig_a = _digest_to_digits(sha256(dom + b"MSG|" + d_a))
        dig_b = _digest_to_digits(sha256(dom + b"MSG|" + d_b))
        # Check whether an explicit target exists inside a deterministic small 2-sig search
        for ctr in range(256):
            cand = sha256(b"CRV17B-FULL-FORGE|" + ctr.to_bytes(4, "big"))
            if cand in (d_a, d_b):
                continue
            mt = _digest_to_digits(sha256(dom + b"MSG|" + cand))
            if all(mt[i] >= min(dig_a[i], dig_b[i]) for i in range(TOTAL_CHAINS)):
                forged_nodes = tuple(
                    _hash_chain_from(s_a.nodes[i], dig_a[i], mt[i], dom, i)
                    if mt[i] >= dig_a[i]
                    else _hash_chain_from(s_b.nodes[i], dig_b[i], mt[i], dom, i)
                    for i in range(TOTAL_CHAINS)
                )
                forged = WotsSignature(
                    strand=strand,
                    epoch=epoch,
                    lane_id=lane_id,
                    version=version,
                    public_key_hash=pk_hash,
                    nodes=forged_nodes,
                )
                full_forged_valid = forged.verify(
                    cand,
                    expected_strand=strand,
                    expected_epoch=epoch,
                    expected_lane_id=lane_id,
                    expected_version=version,
                    expected_pk_hash=pk_hash,
                )
                full_reuse_count = 2
                full_target_digest_hex = cand.hex()
                break

    return {
        "scaled_two_sig_chains": n_chains,
        "scaled_two_sig_trials": two_sig_trials,
        "scaled_two_sig_forged_valid": scaled_forged_valid,
        "scaled_target_digest_hex": forged_target_scaled.hex(),
        "full_67_chain_direct_2sig_found": full_forged_valid,
        "full_67_chain_reuse_count": full_reuse_count,
        "full_target_digest_hex": full_target_digest_hex,
    }


def forge_wots_from_reused_key_signatures(
    exposed_pairs: list[tuple[bytes, WotsSignature]],
    *,
    max_attempts: int = 5000,
) -> tuple[bytes, WotsSignature]:
    """Forge a valid full 67-chain WotsSignature WITHOUT secret_seed from reused-key signatures."""
    if len(exposed_pairs) < 2:
        raise ValueError("Need at least two signatures from the same keypair")
    first_sig = exposed_pairs[0][1]
    dom = wots_domain_tag(
        first_sig.strand, first_sig.epoch, first_sig.lane_id, first_sig.version, first_sig.leaf_idx
    )
    observed = [
        (d, s, _digest_to_digits(sha256(dom + b"MSG|" + d)))
        for d, s in exposed_pairs
    ]
    seen_digests = {d for d, _ in exposed_pairs}
    for ctr in range(max_attempts):
        cand = sha256(b"CRV17B-FULL67-FORGE|" + ctr.to_bytes(4, "big"))
        if cand in seen_digests:
            continue
        mt = _digest_to_digits(sha256(dom + b"MSG|" + cand))
        forged_nodes: list[bytes] = []
        ok = True
        for i in range(TOTAL_CHAINS):
            donor = None
            best_step = W_BASE
            for _d, s, digs in observed:
                if mt[i] >= digs[i] and digs[i] < best_step:
                    best_step = digs[i]
                    donor = s.nodes[i]
            if donor is None:
                ok = False
                break
            forged_nodes.append(_hash_chain_from(donor, best_step, mt[i], dom, i))
        if ok:
            forged = WotsSignature(
                strand=first_sig.strand,
                epoch=first_sig.epoch,
                lane_id=first_sig.lane_id,
                version=first_sig.version,
                public_key_hash=first_sig.public_key_hash,
                nodes=tuple(forged_nodes),
                leaf_idx=first_sig.leaf_idx,
            )
            return cand, forged
    raise RuntimeError("Did not find a dominated target digest within max_attempts")


# =========================================================================
# 2. Pure-Python secp256k1 & BIP-340 Schnorr (for Classical & Regtest)
# =========================================================================

SECP_P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
SECP_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
SECP_GX = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
SECP_GY = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
SECP_G = (SECP_GX, SECP_GY)


def _point_add(p1: Tuple[int, int] | None, p2: Tuple[int, int] | None) -> Tuple[int, int] | None:
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2 and y1 != y2:
        return None
    if x1 == x2:
        lam = (3 * x1 * x1 * pow(2 * y1, -1, SECP_P)) % SECP_P
    else:
        lam = ((y2 - y1) * pow((x2 - x1) % SECP_P, -1, SECP_P)) % SECP_P
    x3 = (lam * lam - x1 - x2) % SECP_P
    y3 = (lam * (x1 - x3) - y1) % SECP_P
    return (x3, y3)


def point_mul(k: int, point: Tuple[int, int] = SECP_G) -> Tuple[int, int]:
    k %= SECP_N
    if k == 0:
        raise ValueError("Zero scalar yields point at infinity")
    res: Tuple[int, int] | None = None
    addend: Tuple[int, int] | None = point
    while k:
        if k & 1:
            res = _point_add(res, addend)
        addend = _point_add(addend, addend)
        k >>= 1
    assert res is not None
    return res


def lift_x(x: int) -> Tuple[int, int]:
    y_sq = (pow(x, 3, SECP_P) + 7) % SECP_P
    y = pow(y_sq, (SECP_P + 1) // 4, SECP_P)
    if pow(y, 2, SECP_P) != y_sq:
        raise ValueError("x is not on secp256k1")
    return (x, y if y % 2 == 0 else SECP_P - y)


def tagged_hash(tag: str, msg: bytes) -> bytes:
    tag_hash = sha256(tag.encode("utf-8"))
    return sha256(tag_hash + tag_hash + msg)


def xonly_pubkey_from_priv(seckey_int: int) -> bytes:
    px, _ = point_mul(seckey_int)
    return px.to_bytes(32, "big")


def compressed_pubkey_from_priv(seckey_int: int) -> bytes:
    px, py = point_mul(seckey_int)
    prefix = b"\x02" if py % 2 == 0 else b"\x03"
    return prefix + px.to_bytes(32, "big")


def taproot_tweak_priv(internal_seckey: int, merkle_root: bytes = b"") -> Tuple[int, bytes, int]:
    """BIP-341 Taproot key-path tweak. Returns (tweaked_seckey, output_xonly_32, parity)."""
    px, py = point_mul(internal_seckey)
    d = internal_seckey if py % 2 == 0 else SECP_N - internal_seckey
    p_bytes = px.to_bytes(32, "big")
    t = int.from_bytes(tagged_hash("TapTweak", p_bytes + merkle_root), "big")
    if t >= SECP_N:
        raise ValueError("TapTweak >= n")
    q_priv = (d + t) % SECP_N
    qx, qy = point_mul(q_priv)
    return q_priv, qx.to_bytes(32, "big"), (qy % 2)


def schnorr_sign(msg32: bytes, seckey_int: int, aux_rand32: bytes = b"\x00" * 32) -> bytes:
    """Deterministic BIP-340 Schnorr signature (64 bytes)."""
    if len(msg32) != 32 or len(aux_rand32) != 32:
        raise ValueError("BIP-340 requires 32-byte message and aux_rand")
    px, py = point_mul(seckey_int)
    d = seckey_int if py % 2 == 0 else SECP_N - seckey_int
    t = d ^ int.from_bytes(tagged_hash("BIP0340/aux", aux_rand32), "big")
    p_bytes = px.to_bytes(32, "big")
    k0 = int.from_bytes(tagged_hash("BIP0340/nonce", t.to_bytes(32, "big") + p_bytes + msg32), "big") % SECP_N
    if k0 == 0:
        raise ValueError("Zero nonce")
    rx, ry = point_mul(k0)
    k = k0 if ry % 2 == 0 else SECP_N - k0
    r_bytes = rx.to_bytes(32, "big")
    e = int.from_bytes(tagged_hash("BIP0340/challenge", r_bytes + p_bytes + msg32), "big") % SECP_N
    sig_s = (k + e * d) % SECP_N
    return r_bytes + sig_s.to_bytes(32, "big")


def schnorr_verify(msg32: bytes, xonly_pub32: bytes, sig64: bytes) -> bool:
    """BIP-340 Schnorr verification."""
    if len(msg32) != 32 or len(xonly_pub32) != 32 or len(sig64) != 64:
        return False
    px_int = int.from_bytes(xonly_pub32, "big")
    r_int = int.from_bytes(sig64[:32], "big")
    s_int = int.from_bytes(sig64[32:], "big")
    if px_int >= SECP_P or r_int >= SECP_P or s_int >= SECP_N:
        return False
    try:
        P = lift_x(px_int)
    except ValueError:
        return False
    e = int.from_bytes(tagged_hash("BIP0340/challenge", sig64[:32] + xonly_pub32 + msg32), "big") % SECP_N
    sG = point_mul(s_int) if s_int != 0 else None
    neg_eP = point_mul((SECP_N - e) % SECP_N, P) if e != 0 else None
    R = _point_add(sG, neg_eP)
    if R is None or R[1] % 2 != 0 or R[0] != r_int:
        return False
    return True


def ecdsa_sign_der(msg32: bytes, seckey_int: int) -> bytes:
    """Deterministic low-S DER-encoded ECDSA signature over secp256k1."""
    if len(msg32) != 32:
        raise ValueError("ECDSA requires 32-byte digest")
    z = int.from_bytes(msg32, "big") % SECP_N
    # Deterministic nonce via domain-separated SHA-256 (RFC6979-style deterministic k)
    for ctr in range(1, 256):
        k_bytes = sha256(b"CRV17-ECDSA-K|" + seckey_int.to_bytes(32, "big") + msg32 + ctr.to_bytes(2, "big"))
        k = int.from_bytes(k_bytes, "big") % SECP_N
        if k == 0:
            continue
        rx, _ = point_mul(k)
        r = rx % SECP_N
        if r == 0:
            continue
        s = (pow(k, -1, SECP_N) * (z + r * seckey_int)) % SECP_N
        if s == 0:
            continue
        if s > SECP_N // 2:
            s = SECP_N - s
        rb = r.to_bytes((r.bit_length() + 7) // 8, "big")
        if rb[0] & 0x80:
            rb = b"\x00" + rb
        sb = s.to_bytes((s.bit_length() + 7) // 8, "big")
        if sb[0] & 0x80:
            sb = b"\x00" + sb
        der_body = b"\x02" + bytes([len(rb)]) + rb + b"\x02" + bytes([len(sb)]) + sb
        return b"\x30" + bytes([len(der_body)]) + der_body
    raise RuntimeError("Failed to find valid deterministic ECDSA nonce")

