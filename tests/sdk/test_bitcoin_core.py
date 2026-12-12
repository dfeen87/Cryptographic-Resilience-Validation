"""Adversarial fixtures for the installed read-only Bitcoin Core adapter."""

from collections import Counter
from copy import deepcopy
from decimal import Decimal
from email.message import Message
from hashlib import sha256
import json
import unittest
from unittest.mock import patch

from crv import ResourceLimitError, ResilienceEngine, UnsupportedSchemaVersion, ValidationError, schema
from crv.adapters.bitcoin_core import (
    AuthenticationError, BitcoinCoreAdapter, BitcoinCoreConfig, OutputBinding, RpcCredentials,
    RpcError, RpcProtocolError, RpcTransportError, SnapshotConsistencyError, UnsupportedNodeError,
    UnsupportedWalletError, WalletObservation, project_dependency_inventory,
)
from crv.adapters.bitcoin_core._client import _family, _to_sats
from crv.adapters.bitcoin_core._rpc import _LIST_PARAMS, _RpcClient

TIP = "a" * 64
TXID = "b" * 64
SCRIPT = "0014" + "bb" * 20
WALLET = "test-watch"
SUPPLIED_SECRET = "synthetic-rpc-test-credential"
CONFIG = BitcoinCoreConfig(wallet_name=WALLET, wallet_alias="observed-wallet")


def credentials():
    return RpcCredentials("observer-fixture", SUPPLIED_SECRET)


def response(result, request_id=1):
    return json.dumps({"jsonrpc": "2.0", "id": request_id, "result": result}).encode()


def chain(tip=TIP, *, network="regtest", ibd=False, height=200, headers=None):
    return {"chain": network, "blocks": height, "headers": height if headers is None else headers,
            "bestblockhash": tip, "initialblockdownload": ibd}


def wallet(**changes):
    row = {"walletname": WALLET, "private_keys_enabled": False, "descriptors": True,
           "external_signer": False, "scanning": False, "lastprocessedblock": {"height": 200, "hash": TIP}}
    return {**row, **changes}


def listing(**changes):
    return {"txid": TXID, "vout": 1, "confirmations": 1, "scriptPubKey": SCRIPT,
            "amount": 1e-8, "safe": False, "solvable": True, "spendable": True,
            "address": "example-address-discarded", "desc": "example-descriptor-discarded", **changes}


def node_output(**changes):
    return {"value": 1e-8, "confirmations": 1, "coinbase": False, "bestblock": TIP,
            "scriptPubKey": {"hex": SCRIPT, "address": "discarded-node-address"}, **changes}


class FakeRpc:
    def __init__(self, overrides=None):
        self.overrides = overrides or {}
        self.calls = Counter()
        self.requests = []

    def exchange(self, target, body):
        request = json.loads(body)
        name = request["method"]
        index = self.calls[name]
        self.calls[name] += 1
        self.requests.append((name, target, request["params"], request["id"]))
        defaults = {
            "getblockchaininfo": chain(), "getnetworkinfo": {"version": 300200, "networkactive": False},
            "getwalletinfo": wallet(), "listunspent": [listing()], "gettxout": node_output(),
        }
        value = self.overrides.get(name, lambda _: defaults[name])(index)
        return response(value, request["id"])


def observe(overrides=None):
    fake = FakeRpc(overrides)
    with patch.object(_RpcClient, "_exchange", side_effect=fake.exchange):
        value = BitcoinCoreAdapter(CONFIG, credentials).observe_wallet()
    return value, fake


def declaration():
    return {
        "schema_version": "1.0.0", "contract": "dependency_inventory", "scope_id": "observed-example",
        "assumption_ids": ["caller-family"],
        "graph": {"roots": [{"id": "shared-math", "stratum": "math"}],
                  "components": [{"id": "control-a", "roots": ["shared-math"]},
                                 {"id": "control-b", "roots": ["shared-math"]}]},
        "dependency_coverage": "declared_complete",
        "governance": {"coverage": "incomplete", "paths": []},
        "settlement": {"coverage": "declared_complete",
                       "paths": [{"id": "route-a", "targets": [["control-a", "control-b"]]}]},
    }


class RpcTests(unittest.TestCase):
    def test_config_is_regtest_and_literal_loopback_only(self):
        for bad in (
            {"host": "localhost"}, {"host": "192.0.2.1"}, {"host": "https://127.0.0.1"},
            {"host": "http://name:secret@127.0.0.1"}, {"host": "[::1]"},
            {"network": "main"}, {"network": "signet"}, {"port": True}, {"port": 65536},
            {"wallet_name": "a/../b"}, {"wallet_name": "a%2Fb"}, {"wallet_name": "/a"},
            {"wallet_name": "x\n"}, {"wallet_alias": "real wallet"}, {"read_timeout": float("inf")},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValidationError) as caught:
                BitcoinCoreConfig(**({"wallet_name": WALLET} | bad))
            self.assertNotIn("name:secret", str(caught.exception))
        self.assertEqual(BitcoinCoreConfig(wallet_name="other.wallet-1", host="::1").host, "::1")

    def test_unsupported_method_or_params_rejected_before_dispatch(self):
        client = _RpcClient(CONFIG, credentials)
        for method, params in (
            ("sendrawtransaction", []), ("dumpprivkey", []), ("listdescriptors", [False]),
            ("getwalletinfo", [{"wallet": "elsewhere"}]),
            ("gettxout", [TXID, True, True]), ("gettxout", [TXID, -1, True]),
            ("gettxout", [TXID, 1 << 32, True]), ("gettxout", [TXID, 1, 1]),
            ("gettxout", [TXID.upper(), 1, True]), ("gettxout", [TXID, 1, False]),
            ("listunspent", [False, *_LIST_PARAMS[1:]]), ("listunspent", []),
        ):
            with patch.object(client, "_exchange") as exchange:
                with self.subTest(method=method, params=params), self.assertRaises(RpcProtocolError):
                    client.call(method, params)
                exchange.assert_not_called()

    def test_wire_id_error_and_ambiguous_json(self):
        suspicious = [
            b'{"jsonrpc":"2.0","id":1,"id":1,"result":null}',
            b'{"jsonrpc":"2.0","id":2,"result":null}',
            b'{"jsonrpc":"2.0","id":true,"result":null}',
            b'{"jsonrpc":"2.0","id":1.0,"result":null}',
            b'{"id":1,"result":[],"error":null}',
            b'{"jsonrpc":"2.0","id":1,"result":NaN}',
            b'{"jsonrpc":"2.0","id":1,"result":1e999999}',
            b'{"jsonrpc":"2.0","id":1,"result":-0}',
            b'{"jsonrpc":"2.0","id":1,"result":{"x":1,"x":1}}', b'\xff',
        ]
        for raw in suspicious:
            with patch.object(_RpcClient, "_exchange", return_value=raw) as exchange:
                with self.subTest(raw=raw), self.assertRaises(RpcProtocolError):
                    _RpcClient(CONFIG, credentials).call("getblockchaininfo")
                self.assertEqual(exchange.call_count, 1)
        raw = json.dumps({"jsonrpc": "2.0", "id": 1,
                          "error": {"code": -4, "message": SUPPLIED_SECRET, "data": SUPPLIED_SECRET}}).encode()
        with patch.object(_RpcClient, "_exchange", return_value=raw), self.assertRaises(RpcError) as caught:
            _RpcClient(CONFIG, credentials).call("getblockchaininfo")
        self.assertEqual(caught.exception.code, -4)
        self.assertNotIn(SUPPLIED_SECRET, str(caught.exception))

    def test_http_status_size_and_auth_redaction(self):
        for status, lengths, error in (
            (401, [], AuthenticationError), (403, [], AuthenticationError),
            (302, [], RpcProtocolError), (200, ["1048577"], ResourceLimitError),
            (200, ["50", "50"], RpcProtocolError), (200, [], RpcProtocolError),
        ):
            with self.subTest(status=status, lengths=lengths), patch(
                "crv.adapters.bitcoin_core._rpc.http.client.HTTPConnection"
            ) as cls:
                con = cls.return_value
                reply = con.getresponse.return_value
                reply.headers = Message()
                reply.headers["Content-Type"] = "application/json"
                reply.headers["Location"] = "http://192.0.2.1/"
                reply.status = status
                for length in lengths:
                    reply.headers["Content-Length"] = length
                with self.assertRaises(error) as caught:
                    _RpcClient(CONFIG, credentials).call("getblockchaininfo")
                self.assertEqual(cls.call_count, 1)
                reply.read.assert_not_called()
                reply.close.assert_called_once()
                con.close.assert_called_once()
                self.assertNotIn("192.0.2.1", str(caught.exception))
                self.assertNotIn(SUPPLIED_SECRET, str(caught.exception))
        self.assertNotIn(SUPPLIED_SECRET, repr(credentials()))
        self.assertNotIn(WALLET, repr(CONFIG))

    def test_valid_http_exchange_and_bounded_transport_retry(self):
        raw = response({"chain": "regtest"})
        with patch("crv.adapters.bitcoin_core._rpc.http.client.HTTPConnection") as cls:
            con = cls.return_value
            reply = con.getresponse.return_value
            reply.headers = Message()
            reply.headers["Content-Type"] = "application/json"
            reply.headers["Content-Length"] = str(len(raw))
            reply.status = 200
            reply.read.return_value = raw
            result = _RpcClient(CONFIG, credentials).call("getblockchaininfo")
            con.sock.settimeout.assert_called_once_with(CONFIG.read_timeout)
            self.assertEqual(result, {"chain": "regtest"})
        with patch.object(_RpcClient, "_exchange", side_effect=TimeoutError(SUPPLIED_SECRET)) as exchange:
            with self.assertRaises(RpcTransportError) as caught:
                _RpcClient(CONFIG, credentials).call("getblockchaininfo")
            self.assertEqual(exchange.call_count, 2)
            ids = [json.loads(mock.args[1])["id"] for mock in exchange.call_args_list]
            self.assertEqual(ids, [1, 2])
            self.assertNotIn(SUPPLIED_SECRET, str(caught.exception))

    def test_provider_failure(self):
        def broken():
            raise RuntimeError(SUPPLIED_SECRET)
        with self.assertRaises(AuthenticationError) as caught:
            BitcoinCoreAdapter(CONFIG, broken).observe_wallet()
        self.assertNotIn(SUPPLIED_SECRET, str(caught.exception))


class ObservationTests(unittest.TestCase):
    def test_observation_scopes_provenance_and_privacy(self):
        obs, rpc = observe()
        payload = obs.to_dict()
        content = payload["content"]
        item, = content["outputs"]
        self.assertEqual(item["value_sats"], 1)
        self.assertEqual(item["script_family"], "p2wpkh")
        self.assertEqual(item["spending_predicate"], "unestablished")
        self.assertFalse(item["wallet_safe"])
        self.assertTrue(item["wallet_solvable"])
        self.assertEqual(content["inventory_coverage"], "partial_wallet_rpc")
        self.assertEqual(content["consistency"], "repeated_agreement_non_atomic")
        self.assertEqual(content["wallet"]["alias"], "observed-wallet")
        self.assertEqual(rpc.calls["listunspent"], 2)
        for name, target, params, _ in rpc.requests:
            self.assertEqual(target, f"/wallet/{WALLET}" if name in ("getwalletinfo", "listunspent") else "/")
            if name == "listunspent":
                self.assertEqual(params, _LIST_PARAMS)
        for sensitive in (WALLET, SCRIPT, "discarded", SUPPLIED_SECRET, "observer-fixture"):
            self.assertNotIn(sensitive, obs.to_json())
        shareable = json.dumps(obs.redacted_summary())
        for item in (TXID, "observed-wallet", "sats", "digest", TIP):
            self.assertNotIn(item, shareable)
        self.assertEqual(WalletObservation.from_json(obs.to_json()), obs)
        self.assertEqual(schema("bitcoin_core_observation")["properties"]["schema_version"]["const"], "1.0.0")

    def test_digest_order_time_and_conflicts(self):
        a, _ = observe()
        data = a.to_dict()
        projection = {k: v for k, v in data.items() if k not in ("collected_at", "content_digest")}
        canonical = json.dumps(projection, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
        self.assertEqual(a.content_digest, "sha256:" + sha256(canonical.encode("ascii")).hexdigest())
        data["collected_at"] = "2026-01-01T00:00:00Z"
        self.assertEqual(a.content_digest, WalletObservation.from_json(json.dumps(data)).content_digest)
        data["content"]["observed_total_sats"] = 2
        with self.assertRaises(ValidationError):
            WalletObservation.from_json(json.dumps(data))
        data["schema_version"] = "9.0.0"
        with self.assertRaises(UnsupportedSchemaVersion):
            WalletObservation.from_json(json.dumps(data))

    def test_network_mismatch_has_no_wallet_calls(self):
        fake = FakeRpc({"getblockchaininfo": lambda _: chain(network="main")})
        with patch.object(_RpcClient, "_exchange", side_effect=fake.exchange), self.assertRaises(UnsupportedNodeError):
            BitcoinCoreAdapter(CONFIG, credentials).observe_wallet()
        self.assertEqual(fake.calls, {"getblockchaininfo": 1})
        fake = FakeRpc({"getnetworkinfo": lambda _: {"version": 310000, "networkactive": False}})
        with patch.object(_RpcClient, "_exchange", side_effect=fake.exchange), self.assertRaises(UnsupportedNodeError):
            BitcoinCoreAdapter(CONFIG, credentials).observe_wallet()
        self.assertNotIn("getwalletinfo", fake.calls)

    def test_wallet_capabilities_and_selection(self):
        for row in (
            wallet(walletname="some-other-wallet"), wallet(private_keys_enabled=True),
            wallet(descriptors=False), wallet(external_signer=True), wallet(lastprocessedblock=None),
            {k: v for k, v in wallet().items() if k != "private_keys_enabled"},
        ):
            with self.subTest(row=row), self.assertRaises(UnsupportedWalletError):
                observe({"getwalletinfo": lambda _: row})

    def test_mempool_chain_wallet_changes_and_missing_outputs(self):
        cases = (
            ("chain_sync_incomplete", {"getblockchaininfo": lambda _: chain(ibd=True)}),
            ("chain_sync_incomplete", {"getblockchaininfo": lambda _: chain(headers=201)}),
            ("wallet_scanning", {"getwalletinfo": lambda _: wallet(scanning={"progress": 0.5})}),
            ("wallet_sync_incomplete", {"getwalletinfo": lambda _: wallet(
                lastprocessedblock={"height":199,"hash":TIP})}),
            ("chain_tip_changed", {"getblockchaininfo": lambda n: chain("d" * 64 if n % 2 else TIP)}),
            ("chain_tip_changed", {"gettxout": lambda _: node_output(bestblock="d" * 64)}),
            ("output_unavailable", {"gettxout": lambda _: None}),
            ("output_conflict", {"gettxout": lambda _: node_output(value=2e-8)}),
            ("output_conflict", {"gettxout": lambda _: node_output(scriptPubKey={"hex": ""})}),
            ("wallet_output_view_changed", {"listunspent": lambda n: [] if n % 2 else [listing()]}),
        )
        for reason, overrides in cases:
            with self.subTest(reason=reason), self.assertRaises(SnapshotConsistencyError) as caught:
                observe(overrides)
            self.assertEqual(caught.exception.reason, reason)
        value, rpc = observe({"gettxout": lambda n: None if n == 0 else node_output()})
        self.assertEqual(rpc.calls["gettxout"], 2)
        self.assertEqual(value.to_dict()["content"]["observed_total_sats"], 1)

    def test_confirmation_states(self):
        for confirmations, coinbase, state in ((0, False, "unconfirmed"), (100, True, "immature_coinbase"),
                                               (101, True, "confirmed")):
            result, _ = observe({"listunspent": lambda _: [listing(confirmations=confirmations)],
                                 "gettxout": lambda _: node_output(confirmations=confirmations, coinbase=coinbase)})
            self.assertEqual(result.to_dict()["content"]["outputs"][0]["state"], state)

    def test_duplicate_invalid_and_over_limit_outputs(self):
        for rows in ([listing(), listing(amount=2e-8)], [listing(txid="bad")], [listing(vout=-1)],
                     [listing(amount=21_000_000), listing(txid="c" * 64, amount=1e-8)]):
            with self.subTest(rows=rows), self.assertRaises(RpcProtocolError):
                observe({"listunspent": lambda _: rows})
        with self.assertRaises(ResourceLimitError):
            observe({"listunspent": lambda _: [listing(vout=i) for i in range(65)]})

    def test_script_shape_and_exact_satoshis(self):
        scripts = (
            ("2102" + "01" * 32 + "ac", "p2pk"), ("76a914" + "01" * 20 + "88ac", "p2pkh"),
            ("a914" + "01" * 20 + "87", "p2sh"), (SCRIPT, "p2wpkh"),
            ("0020" + "01" * 32, "p2wsh"), ("5120" + "01" * 32, "p2tr"),
            ("6a", "unknown"),
        )
        for raw, family in scripts:
            self.assertEqual(_family(bytes.fromhex(raw)), family)
        self.assertEqual(_to_sats(Decimal("0.00000001")), 1)
        self.assertEqual(_to_sats(Decimal("21000000.00000000")), 2_100_000_000_000_000)
        self.assertEqual(_to_sats(Decimal("18.87654321")), 1_887_654_321)
        for bad in ("0.00000001", True, 1e-8, Decimal("-0.00"), Decimal("-1"), Decimal("Infinity"),
                    Decimal("NaN"), Decimal("0.000000015"), Decimal("21000000.00000001")):
            with self.subTest(bad=bad), self.assertRaises(RpcProtocolError):
                _to_sats(bad)


class ProjectionTests(unittest.TestCase):
    def test_partial_model_keeps_declared_shared_family_and_original_observation(self):
        observed, _ = observe()
        declared = declaration()
        link = OutputBinding(TXID, 1, "route-a", "caller-family")
        projection = project_dependency_inventory(observed, declared, bindings=(link,))
        inventory = projection.dependency_inventory()
        self.assertIs(projection.observation, observed)
        self.assertEqual(projection.bindings, (link,))
        self.assertEqual(projection.observation_digest, observed.content_digest)
        self.assertEqual(inventory["graph"], declared["graph"])
        self.assertEqual(inventory["dependency_coverage"], "incomplete")
        self.assertEqual(inventory["settlement"]["coverage"], "incomplete")
        self.assertEqual(declared["dependency_coverage"], "declared_complete")
        receipt = ResilienceEngine().assess_structure(inventory).to_dict()
        self.assertEqual(receipt["structure"]["composite"]["kind"], "unknown")
        self.assertEqual(receipt["structure"]["settlement"]["declared_cut"]["witness"], ["shared-math"])
        self.assertEqual(receipt["evidence_conjunction"], "UNKNOWN_OR_NOT_ESTABLISHED")

    def test_projection_requires_explicit_observed_routes(self):
        observed, _ = observe()
        base = declaration()
        link = OutputBinding(TXID, 1, "route-a", "caller-family")
        for model, links in (
            (base, ()), (base, (link, link)),
            (base, (OutputBinding("e" * 64, 1, "route-a", "caller-family"),)),
            (base, (OutputBinding(TXID, 1, "route-a", "not-declared"),)),
        ):
            with self.assertRaises(ValidationError):
                project_dependency_inventory(observed, model, bindings=links)
        with self.assertRaises(ResourceLimitError):
            project_dependency_inventory(observed, base, bindings=(link,) * 9)
        other, _ = observe({"listunspent": lambda _: [listing(scriptPubKey="6a")],
                            "gettxout": lambda _: node_output(scriptPubKey={"hex": "6a"})})
        with self.assertRaises(ValidationError):
            project_dependency_inventory(other, base, bindings=(link,))
        empty = deepcopy(base)
        empty["settlement"]["paths"] = []
        data = project_dependency_inventory(other, empty).dependency_inventory()
        self.assertEqual(ResilienceEngine().assess_structure(data).to_dict()["structure"]["composite"]["kind"], "unknown")


if __name__ == "__main__":
    unittest.main()
