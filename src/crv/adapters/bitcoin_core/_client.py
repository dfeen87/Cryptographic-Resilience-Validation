"""Collect and cross-check a bounded observable Bitcoin Core wallet view."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from hashlib import sha256
import re
from typing import TYPE_CHECKING

from ...api import SDK_VERSION
from ...exceptions import ResourceLimitError, ValidationError
from ._config import BitcoinCoreConfig, CredentialProvider
from ._errors import RpcError, RpcProtocolError, SnapshotConsistencyError, UnsupportedNodeError, UnsupportedWalletError
from ._observation import LIMITATIONS, MAX_MONEY, WalletObservation, _state
from ._rpc import CORE_VERSION, HEX_32, MAX_CONFIRMATIONS, MAX_OUTPUTS, MAX_VOUT, RPC_PROFILE, _RpcClient

if TYPE_CHECKING:
    from ...exposure import CryptographicEvidence

_SCRIPT = re.compile(r"(?:[0-9a-f]{2}){0,10000}")


def _object(value: object) -> dict:
    if type(value) is not dict:
        raise RpcProtocolError("Expected an object in the Bitcoin Core response")
    return value


def _uint(value: object, maximum: int = MAX_CONFIRMATIONS) -> int:
    if type(value) is not int or not 0 <= value <= maximum:
        raise RpcProtocolError("Bitcoin Core returned an invalid integer field")
    return value


def _boolean(value: object) -> bool:
    if type(value) is not bool:
        raise RpcProtocolError("Bitcoin Core returned an invalid boolean field")
    return value


def _hash(value: object) -> str:
    if type(value) is not str or not HEX_32.fullmatch(value):
        raise RpcProtocolError("Bitcoin Core returned an invalid hash or transaction ID")
    return value


def _script(value: object) -> str:
    if type(value) is not str or len(value) > 20_000 or not _SCRIPT.fullmatch(value):
        raise RpcProtocolError("Bitcoin Core returned an invalid output script encoding")
    return value


def _to_sats(value: object) -> int:
    if type(value) is int:
        value = Decimal(value)
    if type(value) is not Decimal or not value.is_finite() or value.is_signed() or abs(value.as_tuple().exponent) > 128:
        raise RpcProtocolError("Bitcoin Core returned an invalid monetary amount")
    numerator, denominator = value.as_integer_ratio()
    sats, fraction = divmod(numerator * 100_000_000, denominator)
    if fraction or sats > MAX_MONEY:
        raise RpcProtocolError("Bitcoin Core amount is outside the integer-satoshi domain")
    return sats


def _family(script: bytes) -> str:
    if ((len(script) == 35 and script[:2] in (b"\x21\x02", b"\x21\x03"))
            or (len(script) == 67 and script[:2] == b"\x41\x04")) and script[-1] == 0xAC:
        return "p2pk"
    if len(script) == 25 and script[:3] == b"\x76\xa9\x14" and script[-2:] == b"\x88\xac":
        return "p2pkh"
    if len(script) == 23 and script[:2] == b"\xa9\x14" and script[-1] == 0x87:
        return "p2sh"
    if len(script) == 22 and script[:2] == b"\x00\x14":
        return "p2wpkh"
    if len(script) == 34 and script[:2] == b"\x00\x20":
        return "p2wsh"
    if len(script) == 34 and script[:2] == b"\x51\x20":
        return "p2tr"
    return "unknown"


@dataclass(frozen=True)
class _Tip:
    height: int
    headers: int
    block_hash: str
    median_time_past: int | None


def _chain(rpc: _RpcClient, expected_network: str) -> _Tip:
    row = _object(rpc.call("getblockchaininfo"))
    if row.get("chain") != expected_network:
        raise UnsupportedNodeError("Bitcoin Core did not report the network required by the observation profile")
    median = row.get("mediantime")
    if expected_network == "main" or median is not None:
        median = _uint(median, MAX_VOUT)
    tip = _Tip(_uint(row.get("blocks")), _uint(row.get("headers")), _hash(row.get("bestblockhash")), median)
    if expected_network == "main" and tip.height < 709_632:
        raise UnsupportedNodeError("The authorized mainnet profile requires a modern chain tip")
    if _boolean(row.get("initialblockdownload")) or tip.height != tip.headers:
        raise SnapshotConsistencyError("chain_sync_incomplete")
    return tip


def _wallet(rpc: _RpcClient, expected_name: str) -> tuple[int, str]:
    try:
        wallet = _object(rpc.call("getwalletinfo"))
    except RpcError as exc:
        if exc.code in (-18, -19):
            raise UnsupportedWalletError("The selected Bitcoin Core wallet is unavailable") from None
        raise
    if (wallet.get("walletname") != expected_name or wallet.get("private_keys_enabled") is not False
            or wallet.get("descriptors") is not True or wallet.get("external_signer") is not False):
        raise UnsupportedWalletError("A dedicated watch-only descriptor wallet could not be established")
    scanning = wallet.get("scanning")
    if type(scanning) is dict:
        raise SnapshotConsistencyError("wallet_scanning")
    if scanning is not False:
        raise UnsupportedWalletError("Wallet scanning status could not be established")
    marker = wallet.get("lastprocessedblock")
    if type(marker) is not dict:
        raise UnsupportedWalletError("Wallet synchronization marker could not be established")
    return _uint(marker.get("height")), _hash(marker.get("hash"))


@dataclass(frozen=True)
class _Listed:
    value_sats: int
    confirmations: int
    wallet_safe: bool
    wallet_solvable: bool
    script: str = field(repr=False)


def _list(rpc: _RpcClient, tip: _Tip) -> dict[tuple[str, int], _Listed]:
    outputs = rpc.unspent()
    if type(outputs) is not list:
        raise RpcProtocolError("Bitcoin Core listunspent returned an invalid result")
    if len(outputs) > MAX_OUTPUTS:
        raise ResourceLimitError("Bitcoin Core wallet view exceeded 64 outputs")
    seen = {}
    for item in outputs:
        row = _object(item)
        outpoint = _hash(row.get("txid")), _uint(row.get("vout"), MAX_VOUT)
        if outpoint in seen:
            raise RpcProtocolError("Bitcoin Core listunspent returned a duplicate outpoint")
        row = _Listed(_to_sats(row.get("amount")), _uint(row.get("confirmations")),
                      _boolean(row.get("safe")), _boolean(row.get("solvable")), _script(row.get("scriptPubKey")))
        if row.confirmations > tip.height + 1:
            raise SnapshotConsistencyError("output_confirmation_conflict")
        seen[outpoint] = row
    if sum(row.value_sats for row in seen.values()) > MAX_MONEY:
        raise RpcProtocolError("Bitcoin Core wallet aggregate exceeds the monetary domain")
    return seen


def _cross_check(rpc: _RpcClient, tip: _Tip, outpoint: tuple[str, int], listed: _Listed) -> dict:
    txid, vout = outpoint
    result = rpc.call("gettxout", [txid, vout, True])
    if result is None:
        raise SnapshotConsistencyError("output_unavailable")
    row = _object(result)
    if _hash(row.get("bestblock")) != tip.block_hash:
        raise SnapshotConsistencyError("chain_tip_changed")
    script = _script(_object(row.get("scriptPubKey")).get("hex"))
    coinbase = _boolean(row.get("coinbase"))
    if (_to_sats(row.get("value")) != listed.value_sats or script != listed.script
            or _uint(row.get("confirmations")) != listed.confirmations or (coinbase and not listed.confirmations)):
        raise SnapshotConsistencyError("output_conflict")
    raw_script = bytes.fromhex(script)
    return {
        "txid": txid, "vout": vout, "value_sats": listed.value_sats, "confirmations": listed.confirmations,
        "coinbase": coinbase, "state": _state(coinbase, listed.confirmations),
        "wallet_safe": listed.wallet_safe, "wallet_solvable": listed.wallet_solvable,
        "script_family": _family(raw_script), "script_digest": "sha256:" + sha256(raw_script).hexdigest(),
        "spending_predicate": "unestablished",
    }


class BitcoinCoreAdapter:
    """Use the fixed local 30.2 Regtest profile to collect read-only observations."""

    def __init__(self, config: BitcoinCoreConfig, credential_provider: CredentialProvider):
        if type(config) is not BitcoinCoreConfig or not callable(credential_provider):
            raise ValidationError("A BitcoinCoreConfig and explicit credential provider are required")
        self._config = config
        self._credentials = credential_provider

    def observe_wallet(self) -> WalletObservation:
        """Collect a repeated, cross-checked view or raise with an explicit failure reason."""
        observation, _ = self._collect()
        return observation

    def observe_wallet_with_evidence(self) -> tuple[WalletObservation, CryptographicEvidence]:
        """Return the same observation and an explicit local bundle of cross-checked output scripts."""
        from ...exposure import CryptographicEvidence

        observation, listed = self._collect()
        evidence = CryptographicEvidence({
            "schema_version": "1.0.0", "contract": "cryptographic_evidence", "network": "regtest",
            "observation_digest": observation.content_digest, "records": _script_records(listed),
        })
        return observation, evidence

    def _collect(self) -> tuple[WalletObservation, dict[tuple[str, int], _Listed]]:
        content, listed, _ = _collect_wallet(self._config, self._credentials)
        return WalletObservation._collect(content), listed


def _script_records(listed: dict[tuple[str, int], _Listed]) -> list[dict]:
    return [
        {"id": f"observed-script-{index}", "txid": txid, "vout": vout,
         "kind": "output_script", "data": row.script}
        for index, ((txid, vout), row) in enumerate(sorted(listed.items()), 1)
    ]


def _collect_wallet(config: BitcoinCoreConfig, credentials: CredentialProvider) -> tuple[dict, dict, _Tip]:
    rpc = _RpcClient(config, credentials)
    for attempt in range(2):
        try:
            return _observe(rpc, config)
        except SnapshotConsistencyError:
            if attempt:
                raise
    raise AssertionError("Snapshot retry loop exited unexpectedly")


def _observe(rpc: _RpcClient, config: BitcoinCoreConfig) -> tuple[dict, dict, _Tip]:
    before = _chain(rpc, config.network)
    info = _object(rpc.call("getnetworkinfo"))
    if _uint(info.get("version")) != CORE_VERSION:
        raise UnsupportedNodeError("Only Bitcoin Core 30.2.0 is supported by this RPC profile")
    p2p_network_active = _boolean(info.get("networkactive"))
    wallet_before = _wallet(rpc, config.wallet_name)
    if wallet_before != (before.height, before.block_hash):
        raise SnapshotConsistencyError("wallet_sync_incomplete")
    first = _list(rpc, before)
    outputs = [_cross_check(rpc, before, outpoint, row) for outpoint, row in sorted(first.items())]
    if _list(rpc, before) != first:
        raise SnapshotConsistencyError("wallet_output_view_changed")
    wallet_after = _wallet(rpc, config.wallet_name)
    after = _chain(rpc, config.network)
    if before != after:
        raise SnapshotConsistencyError("chain_tip_changed")
    if wallet_before != wallet_after:
        raise SnapshotConsistencyError("wallet_sync_incomplete")
    content = {
        "adapter_version": SDK_VERSION, "rpc_profile": RPC_PROFILE, "endpoint_scope": "loopback",
        "consistency": "repeated_agreement_non_atomic", "inventory_coverage": "partial_wallet_rpc",
        "node": {"core_version": CORE_VERSION, "height": after.height, "headers": after.headers,
                 "best_block_hash": after.block_hash, "initial_block_download": False,
                 "p2p_network_active": p2p_network_active},
        "wallet": {"alias": config.wallet_alias, "type": "watch_only_descriptor",
                   "private_keys_enabled": False, "descriptors": True, "external_signer": False,
                   "scanning": False, "last_processed_height": wallet_after[0],
                   "last_processed_hash": wallet_after[1]},
        "outputs": outputs, "observed_total_sats": sum(output["value_sats"] for output in outputs),
        "limitations": list(LIMITATIONS),
    }
    return content, first, after
