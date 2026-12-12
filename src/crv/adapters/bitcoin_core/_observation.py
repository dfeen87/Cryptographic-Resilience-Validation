"""Versioned wallet observation, deterministic content and minimized export."""

from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
import json

from ..._contract import Document, Input, canonical, read_document
from ...exceptions import ValidationError

OBSERVATION_SCHEMA_VERSION = "1.0.0"
MAX_MONEY = 2_100_000_000_000_000
COINBASE_MATURITY = 100
LIMITATIONS = (
    "bounded_wallet_rpc_view",
    "independent_source_authenticity_unverified",
    "non_atomic_wallet_and_mempool_view",
    "omitted_wallet_outputs_possible",
    "reorganizations_possible",
    "spending_predicates_unestablished",
)


def _digest(document: dict) -> str:
    stable = {key: value for key, value in document.items() if key not in ("collected_at", "content_digest")}
    return "sha256:" + sha256(canonical(stable).encode("ascii")).hexdigest()


def _state(coinbase: bool, confirmations: int) -> str:
    if not confirmations:
        return "unconfirmed"
    if coinbase and confirmations <= COINBASE_MATURITY:
        return "immature_coinbase"
    return "confirmed"


def _validate_observation(document: dict) -> None:
    try:
        datetime.strptime(document["collected_at"], "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        raise ValidationError("Invalid Bitcoin Core observation timestamp") from None
    content = document["content"]
    node, wallet = content["node"], content["wallet"]
    if (node["height"] != node["headers"] or wallet["last_processed_height"] != node["height"]
            or wallet["last_processed_hash"] != node["best_block_hash"]):
        raise ValidationError("Bitcoin Core observation contains inconsistent chain markers")
    outputs = content["outputs"]
    outpoints = [(output["txid"], output["vout"]) for output in outputs]
    if len(outpoints) != len(set(outpoints)) or outpoints != sorted(outpoints):
        raise ValidationError("Bitcoin Core observation outpoints must be unique and sorted")
    for item in outputs:
        confirmations = item["confirmations"]
        if (item["state"] != _state(item["coinbase"], confirmations)
                or confirmations > node["height"] + 1 or (item["coinbase"] and not confirmations)):
            raise ValidationError("Bitcoin Core observation output state is inconsistent")
    total = sum(output["value_sats"] for output in outputs)
    if total != content["observed_total_sats"] or total > MAX_MONEY:
        raise ValidationError("Bitcoin Core observation total disagrees with its outputs")
    if content["limitations"] != list(LIMITATIONS) or document["content_digest"] != _digest(document):
        raise ValidationError("Bitcoin Core observation digest or limitations did not match")


@dataclass(frozen=True, init=False)
class WalletObservation:
    """Locally sensitive observation. Use redacted_summary for minimized sharing."""

    _json: str = field(repr=False)

    def __init__(self, source: Input):
        document = read_document(source, "bitcoin_core_observation")
        _validate_observation(document)
        object.__setattr__(self, "_json", canonical(document))

    @classmethod
    def _collect(cls, content: dict) -> "WalletObservation":
        document = {
            "schema_version": OBSERVATION_SCHEMA_VERSION,
            "contract": "bitcoin_core_observation",
            "network": "regtest",
            "source_type": "bitcoin_core_rpc",
            "content": content,
            "collected_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        document["content_digest"] = _digest(document)
        return cls(document)

    @property
    def content_digest(self) -> str:
        return self.to_dict()["content_digest"]

    @classmethod
    def from_json(cls, source: str | bytes) -> "WalletObservation":
        """Validate format and content integrity. Provenance is a source claim."""
        return cls(source)

    def to_json(self) -> str:
        """Return the locally sensitive versioned observation as JSON."""
        return self._json

    def to_dict(self) -> Document:
        """Return a detached observation."""
        return json.loads(self._json)

    def redacted_summary(self) -> Document:
        """Omit identifiers, balances, script data, digests and collection metadata."""
        content = self.to_dict()["content"]
        return {
            "network": "regtest",
            "rpc_profile": content["rpc_profile"],
            "inventory_coverage": content["inventory_coverage"],
            "outputs_by_state": dict(sorted(Counter(output["state"] for output in content["outputs"]).items())),
            "limitations": list(LIMITATIONS),
        }
