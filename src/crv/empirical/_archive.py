"""Aggregate-only census for one pinned, independently checkable mainnet prefix."""

from datetime import date
from hashlib import sha256
from time import monotonic
from typing import Iterable, Literal

from .._contract import Document, read_document
from ..api import SDK_VERSION
from ..exceptions import ResourceLimitError, ValidationError
from ..exposure import ThreatModel
from ..exposure._bitcoin import _Reader, _family, digest, sha256d
from ..exposure._evidence import json_digest
from ._eligibility import ChainContext
from ._measure import _classify, _Totals

ARCHIVAL_TIP_HASH = "000000007bc154e0fa7ea32218a72fe2c1bb9f86cf8c9ebf9a715ed27fdb229a"
ARCHIVAL_TIP_HEIGHT = 100
_GENESIS = "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"
_POW_MAX = 0xFFFF << 208
_MAX_ARCHIVE = 409_600
_MAX_BLOCK = 4096
_SUBSIDY = 5_000_000_000
_LIMITATIONS = [
    "historical_height_100_only", "no_current_utxo_inference", "no_wallet_or_transaction_inference",
    "no_independent_live_chain_validation", "disclosure_history_incomplete",
    "authorization_and_execution_unestablished", "no_sampling_intervals_for_census",
]


def _coinbase(raw: bytes) -> tuple[bytes, list[tuple[int, bytes]]]:
    reader = _Reader(raw)
    reader.take(4)
    if reader.size(1) != 1 or reader.take(36) != b"\x00" * 32 + b"\xff" * 4:
        raise ValidationError("Archival block does not contain a sole canonical coinbase input")
    script_size = reader.size(100)
    if script_size < 2:
        raise ValidationError("Archival coinbase input fails the script length bound")
    reader.take(script_size)
    reader.take(4)
    count = reader.size(16)
    if count == 0:
        raise ValidationError("Archival coinbase has no outputs")
    outputs = []
    total = 0
    for _ in range(count):
        value = int.from_bytes(reader.take(8), "little")
        total += value
        if total > _SUBSIDY:
            raise ValidationError("Archival output amount exceeds the subsidy for a sole coinbase block")
        outputs.append((value, reader.take(reader.size(10_000))))
    reader.take(4)
    if reader.index != len(raw):
        raise ValidationError("Archival block contains data beyond its sole coinbase transaction")
    return sha256d(raw), outputs


def _median(values: list[int]) -> int:
    latest = sorted(values[-11:])
    return latest[len(latest) // 2]


def analyze_archival_prefix(
    blocks: Iterable[bytes], *, acquired_on: str,
    acquisition: Literal["public_https_two_anchor_checks", "local_replay"] = "local_replay",
) -> Document:
    """Verify the registered mainnet prefix and return aggregate data only.

    Blocks 1 through 100 are required in height order. No results are
    returned for out-of-scope, partial or invalid block collections.
    """
    if type(acquired_on) is not str or len(acquired_on) != 10 or acquisition not in (
        "public_https_two_anchor_checks", "local_replay",
    ):
        raise ValidationError("Expected an archival acquisition profile and UTC calendar date")
    try:
        if date.fromisoformat(acquired_on).isoformat() != acquired_on:
            raise ValueError
    except ValueError:
        raise ValidationError("Invalid archival acquisition date") from None
    deadline = monotonic() + 15
    previous = bytes.fromhex(_GENESIS)[::-1]
    timestamps = [1_231_006_505]
    parts = sha256()
    collected = []
    txids = set()
    byte_count = 0
    height = 0
    for block in blocks:
        height += 1
        if monotonic() > deadline:
            raise ResourceLimitError("Archival measurement exceeded its processing deadline")
        if height > ARCHIVAL_TIP_HEIGHT or type(block) is not bytes or len(block) > _MAX_BLOCK:
            raise ResourceLimitError("Archival input exceeds the registered block count or byte size")
        byte_count += len(block)
        if byte_count > _MAX_ARCHIVE or len(block) < 81:
            raise ValidationError("Invalid archival block size")
        header = block[:80]
        block_hash = sha256d(header)
        bits = int.from_bytes(header[72:76], "little")
        timestamp = int.from_bytes(header[68:72], "little")
        if (header[4:36] != previous or bits != 0x1D00FFFF or int.from_bytes(block_hash, "little") > _POW_MAX
                or timestamp <= _median(timestamps) or block[80] != 1):
            raise ValidationError("Archival header linkage, proof of work, timestamp or coinbase count did not match")
        txid, outputs = _coinbase(block[81:])
        if header[36:68] != txid or txid in txids:
            raise ValidationError("Archival block Merkle root or unique coinbase identity did not match")
        txids.add(txid)
        previous = block_hash
        timestamps.append(timestamp)
        parts.update(len(block).to_bytes(4, "big") + block)
        for index, (value, script) in enumerate(outputs):
            if not script.startswith(b"\x6a"):
                collected.append((height, txid[::-1].hex(), index, value, script))
    if height != ARCHIVAL_TIP_HEIGHT or previous[::-1].hex() != ARCHIVAL_TIP_HASH:
        raise ValidationError("The full archival census must end at the registered height-100 mainnet anchor")
    context = ChainContext("main", height, ARCHIVAL_TIP_HASH, _median(timestamps), "archival_pre_cltv")
    quantum, conventional = ThreatModel("hypothetical_secp256k1_dlp_break"), ThreatModel("conventional")
    q_totals, c_totals = _Totals(), _Totals()
    for created, txid, index, value, script in collected:
        confirmations = height + 1 - created
        row = {"txid": txid, "vout": index, "value_sats": value, "confirmations": confirmations,
               "coinbase": True, "state": "immature_coinbase", "script_family": _family(script), "script_digest": digest(script)}
        records = [{"id": "verified-archive-script", "kind": "output_script", "data": script.hex()}]
        q_totals.add(_classify(row, records, context, quantum))
        c_totals.add(_classify(row, records, context, conventional))
    result = {
        "schema_version": "1.0.0", "contract": "empirical_exposure_report", "profile": "aggregate_archival_census",
        "sdk_version": SDK_VERSION, "context": context.to_dict(), "threat_model": quantum.profile,
        "provenance": {"acquired_on_utc": acquired_on, "acquisition": acquisition,
                       "dataset_id": "bitcoin-mainnet-prefix-1-100-v1",
                       "dataset_sha256": "sha256:" + parts.hexdigest(), "bytes_verified": byte_count,
                       "blocks_verified": height, "first_height": 1,
                       "validation": "pinned_anchor_pow_linkage_and_coinbase_merkle",
                       "inclusion": "non_op_return_coinbase_outputs_confirmed_by_height_100",
                       "sampling": "registered_cohort_census", "sampling_intervals": "not_applicable"},
        "limitations": list(_LIMITATIONS), "analysis": q_totals.report(quantum),
        "sensitivity": {"profile": conventional.profile, "analysis": c_totals.report(conventional)},
    }
    result["content_digest"] = json_digest(result)
    return read_document(result, "empirical_exposure_report")
