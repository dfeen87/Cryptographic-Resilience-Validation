"""Deterministic pure-stdlib post-quantum (WOTS-SHA256) and secp256k1 primitives.

All keys and signatures produced here are synthetic, disposable research
artifacts for controlled laboratory and Regtest verification only.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from typing import Tuple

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


def wots_domain_tag(strand: str, epoch: int, lane_id: str, version: int) -> bytes:
    """Explicit domain-separation prefix binding strand, epoch, lane, and version."""
    return f"CRV17-WOTS-v1|{strand}|{epoch}|{lane_id}|{version}|".encode("utf-8")


@dataclass(frozen=True)
class WotsKeypair:
    strand: str
    epoch: int
    lane_id: str
    version: int
    secret_seed: bytes
    public_key_hash: bytes  # SHA256 of concatenated 67 chain endpoints

    @property
    def domain(self) -> bytes:
        return wots_domain_tag(self.strand, self.epoch, self.lane_id, self.version)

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
    ) -> "WotsKeypair":
        dom = wots_domain_tag(strand, epoch, lane_id, version)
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
        )


@dataclass(frozen=True)
class WotsSignature:
    strand: str
    epoch: int
    lane_id: str
    version: int
    public_key_hash: bytes
    nodes: Tuple[bytes, ...]

    def verify(
        self,
        message_digest32: bytes,
        *,
        expected_strand: str,
        expected_epoch: int,
        expected_lane_id: str,
        expected_version: int,
        expected_pk_hash: bytes,
    ) -> bool:
        if (
            self.strand != expected_strand
            or self.epoch != expected_epoch
            or self.lane_id != expected_lane_id
            or self.version != expected_version
            or self.public_key_hash != expected_pk_hash
            or len(self.nodes) != TOTAL_CHAINS
        ):
            return False
        dom = wots_domain_tag(expected_strand, expected_epoch, expected_lane_id, expected_version)
        msg_bound = sha256(dom + b"MSG|" + message_digest32)
        digits = _digest_to_digits(msg_bound)
        endpoints = [
            _hash_chain_from(self.nodes[i], digits[i], W_BASE - 1, dom, i)
            for i in range(TOTAL_CHAINS)
        ]
        recomputed_pk = sha256(dom + b"PK|" + b"".join(endpoints))
        return recomputed_pk == expected_pk_hash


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

