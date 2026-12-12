"""Privileged setup for an isolated Bitcoin Core 30.2 live integration test.

This harness is never installed with CRV. The only funding, wallet changes and
block generation take place in the newly created, disconnected Regtest node.
"""

import argparse
from base64 import b64encode
from contextlib import contextmanager
from decimal import Decimal
import hashlib
import hmac
from http.client import HTTPConnection
import json
from pathlib import Path
import secrets
import socket
import subprocess
import tempfile
import time

from crv import ResilienceEngine
from crv.adapters.bitcoin_core import (
    BitcoinCoreAdapter, BitcoinCoreConfig, OutputBinding, RpcCredentials, UnsupportedWalletError,
    project_dependency_inventory,
)

OBSERVER = ("getblockchaininfo", "getnetworkinfo", "getwalletinfo", "listunspent", "gettxout")
SETUP = ("createwallet", "getnewaddress", "generatetoaddress", "getdescriptorinfo",
         "importdescriptors", "sendtoaddress", "gettransaction", "getblock", "stop", *OBSERVER)


def _identity(username, methods):
    password, salt = secrets.token_urlsafe(32), secrets.token_hex(16)
    verifier = hmac.new(salt.encode(), password.encode(), hashlib.sha256).hexdigest()
    return (username, password), (
        f"rpcauth={username}:{salt}${verifier}\n"
        f"rpcwhitelist={username}:{','.join(methods)}\n"
    )


def _http(port, identity, method, params, wallet=None):
    con = HTTPConnection("127.0.0.1", port, timeout=3)
    auth = b64encode(":".join(identity).encode()).decode()
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    try:
        con.request("POST", f"/wallet/{wallet}" if wallet else "/", body,
                    {"Authorization": "Basic " + auth, "Content-Type": "application/json"})
        response = con.getresponse()
        return response.status, response.read()
    finally:
        con.close()


@contextmanager
def _node(binary, *, setup_methods=SETUP):
    setup, setup_config = _identity("fixture-setup", setup_methods)
    observer, observer_config = _identity("crv-observer", OBSERVER)
    with tempfile.TemporaryDirectory(prefix="crv-core-regtest-") as tmp:
        with socket.socket() as candidate:
            candidate.bind(("127.0.0.1", 0))
            port = candidate.getsockname()[1]
        config = Path(tmp, "bitcoin.conf")
        config.touch(mode=0o600, exist_ok=False)
        config.write_text(
            "rpcwhitelistdefault=1\n" + setup_config + observer_config
            + "[regtest]\nrpcbind=127.0.0.1\nrpcallowip=127.0.0.1\n"
            + f"rpcport={port}\n"
        )
        command = [str(binary), f"-datadir={tmp}", f"-conf={config}", "-regtest", "-nosettings",
                   "-server", "-listen=0", "-networkactive=0", "-dnsseed=0", "-discover=0",
                   "-fallbackfee=0.0002", "-printtoconsole=0"]
        proc = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        def call(method, params=None, *, wallet=None):
            status, body = _http(port, setup, method, [] if params is None else params, wallet)
            if status != 200:
                raise AssertionError(f"Regtest setup method {method} returned HTTP {status}")
            envelope = json.loads(body, parse_float=Decimal)
            if "result" not in envelope:
                err = envelope.get("error", {})
                raise AssertionError(f"Regtest setup method {method} returned RPC code {err.get('code')}")
            return envelope["result"]
        try:
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline:
                if proc.poll() is not None:
                    raise AssertionError(f"Isolated bitcoind exited early with code {proc.returncode}")
                try:
                    if call("getblockchaininfo")["chain"] == "regtest":
                        break
                except (OSError, AssertionError):
                    time.sleep(0.15)
            else:
                raise AssertionError("Isolated Regtest RPC did not become ready")
            yield port, observer, call
        finally:
            if proc.poll() is None:
                try:
                    call("stop")
                    proc.wait(timeout=15)
                except (OSError, AssertionError, subprocess.TimeoutExpired):
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait(timeout=5)
        if proc.returncode != 0:
            raise AssertionError("The live Regtest node did not shut down cleanly")
    assert not Path(tmp).exists()
    print("Isolated daemon stopped and fixture directory removed")


def _vout(call, txid, address):
    tx = call("gettransaction", [txid], wallet="miner")
    indexes = {row["vout"] for row in tx["details"] if row.get("address") == address}
    assert len(indexes) == 1
    return indexes.pop()


def _premises(watched_output):
    return {
        "schema_version": "1.0.0", "contract": "dependency_inventory", "scope_id": "regtest-fixture",
        "assumption_ids": ["modeled-shared-family"], "dependency_coverage": "declared_complete",
        "graph": {"roots": [{"id": "shared-family", "stratum": "math"}],
                  "components": [{"id": "declared-script-control", "roots": ["shared-family"]}]},
        "governance": {"coverage": "incomplete", "paths": []},
        "settlement": {"coverage": "declared_complete",
                       "paths": [{"id": "declared-output-route", "targets": [["declared-script-control"]]}]},
    }, OutputBinding(watched_output[0], watched_output[1], "declared-output-route", "modeled-shared-family")


def exercise(binary):
    identity = subprocess.check_output([str(binary), "-nosettings", "-version"], text=True).splitlines()[0]
    assert "version v30.2.0" in identity
    print(identity)
    with _node(binary) as (port, observer, call):
        assert call("getnetworkinfo")["networkactive"] is False
        call("createwallet", ["miner"])
        call("createwallet", ["receiver"])
        call("createwallet", {"wallet_name": "watch", "disable_private_keys": True, "blank": True})
        mining_address = call("getnewaddress", wallet="miner")
        fixtures = [call("getnewaddress", ["", "bech32"], wallet="receiver") for _ in range(3)]
        descriptors = [call("getdescriptorinfo", [f"addr({address})"])["descriptor"] for address in fixtures]
        imported = call("importdescriptors", [[{"desc": desc, "timestamp": 0} for desc in descriptors]], wallet="watch")
        assert all(row["success"] for row in imported)
        call("generatetoaddress", [102, mining_address])

        confirmed_tx = call("sendtoaddress", [fixtures[0], "0.12345678"], wallet="miner")
        call("generatetoaddress", [1, mining_address])
        block_hash, = call("generatetoaddress", [1, fixtures[2]])
        block = call("getblock", [block_hash, 2])
        coinbase = block["tx"][0]
        coin_out, = [row for row in coinbase["vout"] if row["scriptPubKey"].get("address") == fixtures[2]]
        assert coin_out["value"] == Decimal("50")
        pending_tx = call("sendtoaddress", [fixtures[1], "0.00004567"], wallet="miner")
        confirmed_outpoint = (confirmed_tx, _vout(call, confirmed_tx, fixtures[0]))
        expected = {
            confirmed_outpoint: (12_345_678, "confirmed", 2),
            (pending_tx, _vout(call, pending_tx, fixtures[1])): (4_567, "unconfirmed", 0),
            (coinbase["txid"], coin_out["n"]): (5_000_000_000, "immature_coinbase", 1),
        }
        adapter = BitcoinCoreAdapter(BitcoinCoreConfig(wallet_name="watch", port=port),
                                     lambda: RpcCredentials(*observer))
        observation = adapter.observe_wallet()
        content = observation.to_dict()["content"]
        observed = {(out["txid"], out["vout"]): (out["value_sats"], out["state"], out["confirmations"])
                    for out in content["outputs"]}
        assert observed == expected
        assert all(row["script_family"] == "p2wpkh" for row in content["outputs"])
        assert content["observed_total_sats"] == sum(value[0] for value in expected.values())
        print("Regtest watch-only: confirmed, unconfirmed, and immature outpoints and satoshis matched")

        try:
            BitcoinCoreAdapter(BitcoinCoreConfig(wallet_name="miner", port=port),
                               lambda: RpcCredentials(*observer)).observe_wallet()
        except UnsupportedWalletError:
            print("Private-key-enabled fixture wallet rejected")
        else:
            raise AssertionError("Private-key-enabled wallet was accepted")
        for method in ("getblockcount", "sendrawtransaction"):
            status, _ = _http(port, observer, method, [])
            assert status == 403, f"{method} returned HTTP {status}"
        print("Server whitelist returned HTTP 403 for two prohibited RPC calls")

        model, binding = _premises(confirmed_outpoint)
        projection = project_dependency_inventory(observation, model, bindings=(binding,))
        receipt = ResilienceEngine().assess_structure(projection.dependency_inventory()).to_dict()
        assert receipt["structure"]["composite"]["kind"] == "unknown"
        assert receipt["evidence_conjunction"] == "UNKNOWN_OR_NOT_ESTABLISHED"
        print("Projected modeled assessment retained unknown composite and operational evidence")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bitcoind", type=Path)
    exercise(parser.parse_args().bitcoind.resolve(strict=True))
