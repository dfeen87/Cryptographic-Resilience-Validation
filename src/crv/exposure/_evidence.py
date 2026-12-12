"""Explicit, locally sensitive exposure evidence and versioned threat assumptions."""

from dataclasses import dataclass, field
from hashlib import sha256
import json
from typing import Literal

from .._contract import Document, Input, canonical, read_document
from ..exceptions import ResourceLimitError, ValidationError

THREAT_CONVENTIONAL = "conventional"
THREAT_QUANTUM = "hypothetical_secp256k1_dlp_break"
EXPOSURE_SCHEMA_VERSION = "1.0.0"
_MAX_EVIDENCE_BYTES = 262_144
_MAX_HISTORY = 32
_MAX_TAP_LEAVES = 16
_DATA_LIMIT = {"output_script": 10000, "redeem_script": 520, "witness_script": 10000,
               "taproot_leaf": 10000, "local_key": 65, "historical_transaction": 16384}


def json_digest(value: Document) -> str:
    return "sha256:" + sha256(canonical(value).encode("ascii")).hexdigest()


@dataclass(frozen=True)
class ThreatModel:
    """Named assumptions used in a conditional point-in-time measurement."""

    profile: Literal["conventional", "hypothetical_secp256k1_dlp_break"] = THREAT_CONVENTIONAL

    def __post_init__(self):
        read_document(self.to_dict(), "cryptographic_threat_model")

    def to_dict(self) -> Document:
        return {"schema_version": EXPOSURE_SCHEMA_VERSION, "contract": "cryptographic_threat_model",
                "profile": self.profile}

    @classmethod
    def from_json(cls, value: str | bytes) -> "ThreatModel":
        return cls(read_document(value, "cryptographic_threat_model")["profile"])


@dataclass(frozen=True, init=False)
class CryptographicEvidence:
    """Public-data evidence bound to one observation. Raw export is explicit and local."""

    _local_json: str = field(repr=False)

    def __init__(self, source: Input):
        self._initialize(source, "cryptographic_evidence")

    def _initialize(self, source: Input, contract: str) -> None:
        data = read_document(source, contract)
        rows = sorted(data["records"], key=lambda row: row["id"])
        identifiers = set()
        subjects = set()
        historical = 0
        byte_count = 0
        leaves: dict[tuple[str, int], int] = {}
        for row in rows:
            kind = row["kind"]
            expected = {"id", "txid", "vout", "kind", "data"}
            if kind == "taproot_leaf":
                expected.add("control")
            elif kind == "historical_transaction":
                expected.add("input_index")
                if "tip_proof" in row:
                    expected.add("tip_proof")
                historical += 1
            if row.keys() != expected:
                raise ValidationError("Evidence fields do not match the declared evidence kind")
            if row["id"] in identifiers:
                raise ValidationError("Duplicate cryptographic evidence identifier")
            identifiers.add(row["id"])
            outpoint = row["txid"], row["vout"]
            # Each script or local key has one assertion. Multiple leaves and transactions
            # are independently authenticated against their corresponding commitments.
            subject = (*outpoint, kind)
            if kind in ("taproot_leaf", "historical_transaction"):
                subject += (row["data"], row.get("control"), row.get("input_index"))
            if subject in subjects:
                raise ValidationError("Conflicting or duplicate cryptographic evidence for an outpoint")
            subjects.add(subject)
            if kind == "taproot_leaf":
                leaves[outpoint] = leaves.get(outpoint, 0) + 1
                if leaves[outpoint] > _MAX_TAP_LEAVES:
                    raise ResourceLimitError("Taproot leaf evidence exceeds the per-output limit")
            length = len(row["data"]) // 2
            if length > _DATA_LIMIT[kind]:
                raise ResourceLimitError("Cryptographic evidence exceeds its per-record byte limit")
            byte_count += length + len(row.get("control", "")) // 2
            if "tip_proof" in row:
                byte_count += 80 + 32 * len(row["tip_proof"]["branch"])
        if historical > _MAX_HISTORY or byte_count > _MAX_EVIDENCE_BYTES:
            raise ResourceLimitError("Cryptographic evidence exceeds the historical or total byte limit")
        object.__setattr__(self, "_local_json", canonical({**data, "records": rows}))

    @property
    def content_digest(self) -> str:
        return json_digest(self.to_local_dict())

    def to_local_dict(self) -> Document:
        """Return sensitive source evidence for local retention or explicit augmentation."""
        return json.loads(self._local_json)

    def to_local_json(self) -> str:
        return self._local_json
