"""Known vectors, independent accounting and adverse exposure fixtures."""

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import unittest
from unittest.mock import patch

from crv import ResourceLimitError, ResilienceEngine, UnsupportedSchemaVersion, ValidationError, schema
from crv.adapters.bitcoin_core import BitcoinCoreAdapter, BitcoinCoreConfig
from crv.adapters.bitcoin_core._rpc import _RpcClient
from crv.exposure import CryptographicEvidence, ExposureEngine, ExposureInventory, ThreatModel, project_exposure
from crv.exposure._bitcoin import hash160, historical_key, sec1, sha256d, tapleaf
from test_bitcoin_core import FakeRpc, credentials

SOURCE = run_path(str(Path(__file__).resolve().parents[2] / "examples/utxo_exposure.py"))
OBS = SOURCE["make_observation"]
G = SOURCE["KEY"]
G2 = bytes.fromhex("02c6047f9441ed7d6d3045406e95c07cd85c778e4b8cef3ca7abac09b95c709ee5")
# BIP341 wallet-test-vectors.json, first two-leaf case, leaf 0.
TAP_OUTPUT = bytes.fromhex("5120712447206d7a5238acc7ff53fbe94a3b64539ad291c7cdbc490b7577e4b17df5")
LEAF = bytes.fromhex("20387671353e273264c495656e27e39ba899ea8fee3bb69fb2a680e22093447d48ac")
CONTROL = bytes.fromhex(
    "c0ee4fe085983462a184015d1f782d6a5f8b9c2b60130aff050ce221ecf3786592"
    "f224a923cd0021ab202ab139cc56802ddb92dcfc172b9212261a539df79a112a"
)
P2PK = b"\x21" + G + b"\xac"
P2PKH = b"\x76\xa9\x14" + hash160(G) + b"\x88\xac"
P2WPKH = b"\x00\x14" + hash160(G)
MULTI = b"\x52\x21" + G + b"\x21" + G2 + b"\x52\xae"
QUANTUM = ThreatModel("hypothetical_secp256k1_dlp_break")
ENGINE = ExposureEngine()


def add(bundle, idx, kind, payload, **other):
    bundle["records"].append({"id": f"record-{len(bundle['records']) + 1}", "txid": f"{idx:064x}", "vout": 0,
                              "kind": kind, "data": payload.hex(), **other})


def assess(obs, evidence=None, model=QUANTUM):
    return ENGINE.assess_utxos(obs, threat_model=model,
        evidence=CryptographicEvidence(evidence) if evidence is not None else None)


def historical_fixture(key=G, *, odd=False, witness=False):
    # Synthetic parser fixture, with an explicitly manufactured observed header.
    script = b"\x01\x30" + bytes([len(key)]) + key
    left = b"\x02\x00\x00\x00"
    base = b"\x01" + b"\x42" * 36 + bytes([len(script)]) + script + b"\xff" * 4
    base += b"\x01" + b"\x01\x00\x00\x00\x00\x00\x00\x00\x01\x51"
    right = b"\x00" * 4
    digest = sha256(sha256(left + base + right).digest()).digest()
    raw = left + (b"\x00\x01" if witness else b"") + base + (b"\x01\x01\x01" if witness else b"") + right
    if odd:
        a = b"\xa1" * 32
        b = b"\xb1" * 32
        root = sha256d(sha256d(a + b) + sha256d(digest + digest))
        path = [digest[::-1].hex(), sha256d(a + b)[::-1].hex()]
        index, count = 2, 3
    else:
        root, path, index, count = digest, [], 0, 1
    header = b"\x00" * 36 + root + b"\x00" * 12
    return raw, sha256d(header)[::-1].hex(), {"header": header.hex(), "branch": path, "tx_count": count, "tx_index": index}


class InterpretationTests(unittest.TestCase):
    def test_direct_and_unknown_commitments(self):
        obs, data = OBS([(P2PK, 1, "p2pk"), (P2PKH, 3, "p2pkh"), (P2WPKH, 4, "p2wpkh"),
                         (MULTI, 5, "unknown"), (b"\x51", 6, "unknown")])
        rows = assess(obs, data).to_dict()["outputs"]
        self.assertEqual([row["exposure"] for row in rows], [
            "conditional_exposed", "unresolved_exposure", "unresolved_exposure",
            "conditional_exposed", "unsupported_predicate",
        ])
        self.assertEqual(rows[3]["script_family"], "bare_multisig")
        self.assertEqual(rows[3]["routes"][0]["threshold"], 2)
        self.assertEqual(rows[3]["routes"][0]["requirements"], ["secp256k1_dlp"])
        self.assertEqual(sec1(G)[0].to_bytes(32, "big"), G[1:])
        self.assertIsNone(sec1(b"\x02" + b"\xff" * 32))

    def test_witness_and_p2sh_commitments(self):
        witness = b"\x00\x20" + sha256(MULTI).digest()
        nested = b"\xa9\x14" + hash160(witness) + b"\x87"
        obs, data = OBS([(nested, 11, "p2sh"), (witness, 12, "p2wsh")])
        add(data, 1, "redeem_script", witness)
        add(data, 1, "witness_script", MULTI)
        add(data, 2, "witness_script", MULTI)
        rows = assess(obs, data).to_dict()["outputs"]
        self.assertEqual(rows[0]["routes"][0]["requirements"], ["hash160", "secp256k1_dlp", "sha256"])
        self.assertEqual(rows[1]["routes"][0]["threshold"], 2)
        self.assertEqual(rows[0]["routes"][0]["visibility"], "local_committed_script_key")
        self.assertEqual(rows[0]["exposure"], "exposure_not_established")
        for kind in ("redeem_script", "witness_script"):
            changed = deepcopy(data)
            target = next(row for row in changed["records"] if row["kind"] == kind)
            target["data"] += "51"
            with self.subTest(kind=kind), self.assertRaises(ValidationError):
                assess(obs, changed)

    def test_p2sh_nested_key_hash_and_local_key_scope(self):
        nested = b"\xa9\x14" + hash160(P2WPKH) + b"\x87"
        obs, data = OBS([(nested, 8, "p2sh")])
        self.assertEqual(assess(obs, data).to_dict()["outputs"][0]["exposure"], "unresolved_exposure")
        add(data, 1, "redeem_script", P2WPKH)
        add(data, 1, "local_key", G)
        route = assess(obs, data).to_dict()["outputs"][0]["routes"][0]
        self.assertEqual(route["visibility"], "local_policy_key")
        self.assertEqual(route["public_key_count"], 0)
        data["records"][-1]["data"] = G2.hex()
        with self.assertRaises(ValidationError):
            assess(obs, data)

    def test_invalid_point_and_ambiguous_multisig_unresolved(self):
        bad_point = b"\x21\x02" + b"\xff" * 32 + b"\xac"
        duplicates = b"\x52\x21" + G + b"\x21" + G + b"\x52\xae"
        bogus_count = b"\x51\x21" + G + b"\x52\xae"
        obs, data = OBS([(bad_point, 1, "p2pk"), (duplicates, 2, "unknown"), (bogus_count, 3, "unknown")])
        self.assertTrue(all(row["exposure"] == "unsupported_predicate"
                            for row in assess(obs, data).to_dict()["outputs"]))

    def test_bip341_vector_and_unresolved_alternatives(self):
        self.assertEqual(tapleaf(TAP_OUTPUT[2:], LEAF, CONTROL)[0], 0xC0)
        obs, data = OBS([(TAP_OUTPUT, 15, "p2tr")])
        add(data, 1, "taproot_leaf", LEAF, control=CONTROL.hex())
        row = assess(obs, data).to_dict()["outputs"][0]
        self.assertEqual(row["alternative_paths"], "unresolved")
        self.assertEqual(row["exposure"], "conditional_exposed")
        self.assertEqual([r["signature"] for r in row["routes"]], ["schnorr", "schnorr"])
        self.assertEqual([r["public_key_count"] for r in row["routes"]], [1, 0])
        for control in (bytes([CONTROL[0] ^ 1]) + CONTROL[1:], CONTROL[:-1], CONTROL[:-1] + b"\x01"):
            with self.subTest(control=control), self.assertRaises(ValidationError):
                tapleaf(TAP_OUTPUT[2:], LEAF, control)

    def test_committed_timelock_is_not_counted_as_exposed_route(self):
        locked = b"\x01\x64\xb1\x75" + P2PK
        obs, data = OBS([(locked, 4, "unknown")])
        row = assess(obs, data).to_dict()["outputs"][0]
        self.assertEqual(row["routes"][0]["locktime"], 100)
        self.assertEqual(row["routes"][0]["public_key_count"], 1)
        self.assertEqual(row["exposure"], "unresolved_exposure")
        self.assertIn("timelock_not_evaluated", row["limitations"])


class HistoricalTests(unittest.TestCase):
    def test_history_bound_to_base_legacy_bytes_and_current_tip(self):
        for witness in (False, True):
            tx, tip, proof = historical_fixture(odd=True, witness=witness)
            self.assertEqual(historical_key(tx, 0)[0], G)
            obs, data = OBS([(P2PKH, 7, "p2pkh"), (P2WPKH, 9, "p2wpkh")], tip)
            add(data, 1, "historical_transaction", tx, input_index=0, tip_proof=proof)
            add(data, 2, "historical_transaction", tx, input_index=0, tip_proof=proof)
            result = assess(obs, data).to_dict()
            self.assertEqual(result["aggregate"]["conditional_bounds"], {"lower_sats":16,"upper_sats":16})
            self.assertTrue(all(row["history"] == "incomplete" for row in result["outputs"]))
            for row in result["outputs"]:
                self.assertEqual(row["routes"][0]["visibility"], "observed_tip_txid_inclusion")

    def test_unanchored_stale_or_conflicting_history(self):
        tx, tip, proof = historical_fixture(odd=True)
        obs, data = OBS([(P2PKH, 14, "p2pkh")], tip)
        add(data, 1, "historical_transaction", tx, input_index=0)
        route = assess(obs, data).to_dict()["outputs"][0]["routes"][0]
        self.assertEqual(route["visibility"], "historical_publication_unverified")
        self.assertEqual(route["public_key_count"], 0)
        for changed in (
            {**proof, "header": "01"+proof["header"][2:]},
            {**proof, "branch": ["44"*32, proof["branch"][1]]},
            {**proof, "tx_index": proof["tx_count"]},
        ):
            data["records"][-1]["tip_proof"] = changed
            with self.subTest(changed=changed), self.assertRaises(ValidationError):
                assess(obs, data)
        for bad in (tx[:-1], tx+b"\x00", tx[:4]+b"\xfd\x01\x00"+tx[5:]):
            with self.assertRaises(ValidationError):
                historical_key(bad, 0)
        other, _, _ = historical_fixture(G2)
        data["records"][-1].pop("tip_proof")
        data["records"][-1]["data"] = other.hex()
        with self.assertRaises(ValidationError):
            assess(obs, data)

    def test_wrong_outpoint_identity_and_no_raw_script(self):
        obs, data = OBS([(P2WPKH, 1, "p2wpkh")])
        changed = deepcopy(data)
        changed["observation_digest"] = "sha256:"+"0"*64
        with self.assertRaises(ValidationError):
            assess(obs, changed)
        altered = deepcopy(data)
        altered["records"][0]["vout"] = 1
        with self.assertRaises(ValidationError):
            assess(obs, altered)
        data["records"][0]["data"] = P2PK.hex()
        with self.assertRaises(ValidationError):
            assess(obs, data)
        row = assess(obs).to_dict()["outputs"][0]
        self.assertEqual(row["exposure"], "unresolved_exposure")
        self.assertIn("output_script_unavailable", row["limitations"])


class LedgerAndBoundaryTests(unittest.TestCase):
    def test_single_accounting_at_monetary_limits_and_redaction(self):
        obs, data = OBS([(P2PK, 1, "p2pk"), (TAP_OUTPUT, 0, "p2tr"),
                         (P2WPKH, 2_100_000_000_000_000-1, "p2wpkh")])
        add(data, 2, "taproot_leaf", LEAF, control=CONTROL.hex())
        inventory = assess(obs, data)
        wire = inventory.to_dict()
        sums = wire["aggregate"]
        self.assertEqual(sums["conditional_bounds"], {"lower_sats":1,"upper_sats":2_100_000_000_000_000})
        self.assertEqual(sums["conditional_share"], {
            "lower_numerator_sats": 1, "upper_numerator_sats": 2_100_000_000_000_000,
            "denominator_observed_sats": 2_100_000_000_000_000,
        })
        self.assertEqual(sum(v["sats"] for v in sums["exposure_classes"].values()), sums["observed_sats"])
        self.assertEqual(sum(v["outputs"] for v in sums["exposure_classes"].values()), 3)
        self.assertEqual(sums["overlapping_attributes"]["schnorr"]["outputs"], 1)
        self.assertEqual(sums["overlapping_attributes"]["public_key_material"]["outputs"], 2)
        self.assertNotIn(CONTROL.hex(), inventory.to_json())
        self.assertNotIn(G.hex(), inventory.to_json())
        redacted = json.dumps(inventory.redacted_summary())
        self.assertNotIn(f"{1:064x}", redacted)
        self.assertNotIn("digest", redacted)
        self.assertNotIn("sats", redacted)
        self.assertEqual(inventory, ExposureInventory.from_json(inventory.to_json()))
        data["records"].reverse()
        self.assertEqual(assess(obs, data), inventory)

    def test_empty_and_conventional_assets(self):
        empty, data = OBS([])
        empty_metrics = assess(empty, data).to_dict()["aggregate"]
        self.assertEqual(empty_metrics["conditional_bounds"], {"lower_sats":0,"upper_sats":0})
        self.assertNotIn("conditional_share", empty_metrics)
        obs, data = OBS([(TAP_OUTPUT, 1, "p2tr")])
        result = assess(obs, data, ThreatModel()).to_dict()
        self.assertEqual(result["outputs"][0]["exposure"], "exposure_not_established")
        self.assertNotIn("conditional_bounds", result["aggregate"])
        for name in ("cryptographic_evidence", "cryptographic_threat_model", "utxo_exposure_inventory"):
            self.assertEqual(schema(name)["properties"]["contract"]["const"], name)
        with self.assertRaises(UnsupportedSchemaVersion):
            ThreatModel.from_json('{"schema_version":"2.0.0","contract":"cryptographic_threat_model","profile":"conventional"}')

    def test_projection_preserves_shared_root_and_unknown_assets(self):
        obs, data = OBS([(P2PK, 9, "p2pk"), (TAP_OUTPUT, 8, "p2tr"), (P2WPKH, 2, "p2wpkh")])
        inventory = assess(obs, data)
        projected = project_exposure(inventory, outpoints=((f"{1:064x}",0),(f"{2:064x}",0),(f"{3:064x}",0)))
        structural = projected.dependency_inventory()
        self.assertEqual(structural["graph"]["roots"], [{"id":"secp256k1-dlp","stratum":"math"}])
        receipt = ResilienceEngine().assess_structure(structural).to_dict()
        self.assertEqual(receipt["structure"]["settlement"]["declared_cut"]["witness"], ["secp256k1-dlp"])
        self.assertEqual(receipt["structure"]["composite"]["kind"], "unknown")
        migration = projected.migration_inventory(dwell_hours=(0,1), target_cut=2)
        self.assertEqual([a["value_sats"] for a in migration["assets"]], [9,8,2])
        self.assertEqual(migration["route_coverage"], "incomplete")
        self.assertEqual(migration["assets"][-1]["settlement_targets"], [])
        with self.assertRaises(ResourceLimitError):
            project_exposure(inventory, outpoints=((f"{1:064x}",0),)*9)

    def test_evidence_and_receipt_consistency_and_limits(self):
        obs, data = OBS([(P2WPKH, 2, "p2wpkh")])
        raw = data["records"][0]
        for altered in ({**raw,"data":"ab1"}, {**raw,"unexpected":1}, {**raw,"control":"00"*33}):
            with self.assertRaises(ValidationError):
                assess(obs, {**data,"records":[altered]})
        with self.assertRaises(ResourceLimitError):
            assess(obs, {**data,"records":[{**raw,"data":"51"*10001}]})
        with self.assertRaises(ValidationError):
            assess(obs, {**data,"records":[raw,{**raw,"id":"alternate-script"}]})
        data["records"][0]["data"] = P2WPKH.hex()
        result = assess(obs, data).to_dict()
        result["aggregate"]["observed_sats"] = 0
        with self.assertRaises(ValidationError):
            ExposureInventory.from_json(json.dumps(result))

    def test_opt_in_raw_evidence_and_total_rpc_deadline(self):
        fake = FakeRpc()
        config = BitcoinCoreConfig(wallet_name="test-watch")
        with patch.object(_RpcClient, "_exchange", side_effect=fake.exchange):
            observation, evidence = BitcoinCoreAdapter(config, credentials).observe_wallet_with_evidence()
        raw, = evidence.to_local_dict()["records"]
        self.assertNotIn(raw["data"], observation.to_json())
        self.assertEqual(assess(observation, evidence.to_local_dict()).to_dict()["outputs"][0]["value_sats"], 1)
        with patch("crv.adapters.bitcoin_core._rpc.monotonic", side_effect=[0, 0.01, 2]), patch.object(
            _RpcClient, "_exchange", side_effect=FakeRpc().exchange
        ):
            with self.assertRaises(ResourceLimitError):
                _RpcClient(BitcoinCoreConfig(wallet_name="test-watch", collection_timeout=0.1),
                           credentials).call("getblockchaininfo")


if __name__ == "__main__":
    unittest.main()
