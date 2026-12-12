"""Consensus boundaries, restricted observation and aggregate-only accounting."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import unittest
from unittest.mock import patch

from crv import ResourceLimitError, ValidationError, schema
from crv.adapters.bitcoin_core import AuthenticationError, BitcoinCoreAdapter, BitcoinCoreConfig, SnapshotConsistencyError
from crv.adapters.bitcoin_core import UnsupportedNodeError, UnsupportedWalletError
from crv.adapters.bitcoin_core._rpc import _RpcClient
from crv.empirical import (
    ARCHIVAL_TIP_HASH, AuthorizedMainnetWalletAdapter, AuthorizedMainnetWalletConfig,
    AuthorizedWalletObservation, ChainContext, MainnetWalletEvidence, analyze_archival_prefix, assess_regtest_wallet,
)
from crv.empirical._archive import _coinbase
from crv.empirical._eligibility import evaluate
from crv.empirical._measure import _Totals, _classify
from crv.exposure import CryptographicEvidence, ThreatModel
from test_bitcoin_core import FakeRpc, TIP, TXID, chain, credentials, listing, node_output, wallet

SOURCE = run_path(str(Path(__file__).resolve().parents[2] / "examples/utxo_exposure.py"))
KEY = SOURCE["KEY"]
P2PK = b"\x21" + KEY + b"\xac"
HEIGHT = 900_000
MTP = 1_730_000_000
QUANTUM = ThreatModel("hypothetical_secp256k1_dlp_break")
H = "a" * 64


def main_config(**changes):
    return AuthorizedMainnetWalletConfig(**({"wallet_name":"test-watch", "mainnet_opt_in":True,
        "owner_authorized":True,"dedicated_restricted_identity":True} | changes))


def main_rpc(overrides=None):
    return FakeRpc({
        "getblockchaininfo": lambda n: {**chain(network="main", height=HEIGHT), "mediantime": MTP},
        "getwalletinfo": lambda n: wallet(lastprocessedblock={"height":HEIGHT,"hash":TIP}),
        **(overrides or {}),
    })


def rpc_observe(overrides=None, *, raw=False):
    fake = main_rpc(overrides)
    with patch.object(_RpcClient,"_exchange",side_effect=fake.exchange):
        observation = AuthorizedMainnetWalletAdapter(main_config(), credentials).observe_wallet(include_script_evidence=raw)
    return observation, fake


def context(height=200, median=MTP):
    return ChainContext("regtest", height, H, median, "modern")


def fixture(script, confirmations=1, coinbase=False, value=1, family="p2pk"):
    observed = {"txid": TXID, "vout": 0, "value_sats": value, "confirmations": confirmations,
                "coinbase": coinbase, "state": "unconfirmed" if not confirmations else
                ("immature_coinbase" if coinbase and confirmations <= 100 else "confirmed"),
                "script_family": family, "script_digest": "sha256:" + sha256(script).hexdigest()}
    return observed, [{"txid":TXID, "vout":0, "kind":"output_script", "id":"observed", "data":script.hex()}]


def timelock(number):
    raw = number.to_bytes((number.bit_length()+7)//8,"little")
    if raw[-1] & 0x80:
        raw += b"\x00"
    return bytes([len(raw)]) + raw + b"\xb1\x75" + P2PK


class EligibilityTests(unittest.TestCase):
    def test_consensus_maturity_distinct_from_wallet_classification(self):
        output, proof = fixture(P2PK, 99, True, 50)
        a = _classify(output, proof, context(100), QUANTUM)
        self.assertEqual(a["eligibility"], "coinbase_maturity_pending")
        self.assertEqual(a["exposure"], "conditional_exposed")
        self.assertFalse(a["eligible_exposed_route"])
        output["confirmations"] = 100
        b = _classify(output, proof, context(101), QUANTUM)
        self.assertEqual(b["creation_height"], a["creation_height"])
        self.assertEqual(b["state"], "immature_coinbase")
        self.assertEqual(b["eligibility"], "known_temporal_conditions_satisfied")
        self.assertTrue(b["eligible_exposed_route"])

    def test_absolute_height_and_mtp_strict_cutoffs(self):
        for lock, scenarios in ((201, (context(199),context(200),context(201))),
                                (MTP, (context(median=MTP-1),context(),context(median=MTP+1)))):
            output, proof = fixture(timelock(lock), family="unknown")
            readings = [_classify(output, proof, ctx, QUANTUM) for ctx in scenarios]
            self.assertEqual([item["eligibility"] for item in readings],
                ["known_temporal_condition_unsatisfied","known_temporal_condition_unsatisfied",
                 "known_temporal_conditions_satisfied"])
            self.assertTrue(all(item["exposure"]=="conditional_exposed" for item in readings))
            self.assertEqual([item["eligible_exposed_route"] for item in readings],[False,False,True])

    def test_node_local_key_never_establishes_publication(self):
        output, proof = fixture(P2PK, 0)
        data = _classify(output, proof, context(), QUANTUM)
        self.assertEqual(data["disclosure"], "node_local_material")
        self.assertEqual(data["exposure"], "unresolved_exposure")
        self.assertEqual(data["eligibility"], "unconfirmed_dependency")
        with self.assertRaises(ValidationError):
            evaluate({"confirmations":0,"coinbase":True},[],"unresolved",context())
        with self.assertRaises(ValidationError):
            evaluate({"confirmations":999,"coinbase":False},[],"unresolved",context())

    def test_relative_or_unknown_and_alternatives_do_not_imply_availability(self):
        output, proof = fixture(b"\x01\x20\xb2\x75"+P2PK, family="unknown")
        data = _classify(output, proof, context(), QUANTUM)
        self.assertEqual(data["eligibility"], "unsupported_predicate")
        row = {"confirmations":1,"coinbase":False}
        q, routes, _ = evaluate(row, [{"predicate":"single_signature","locktime":201}], "unresolved", context())
        self.assertEqual((q,routes), ("eligibility_unresolved",["unsatisfied"]))
        q, routes, _ = evaluate(row, [{"predicate":"single_signature"},{"predicate":"unsupported"}], "unresolved", context())
        self.assertEqual((q,routes), ("known_temporal_conditions_satisfied",["satisfied","unsupported"]))

    def test_missing_and_unverified_history_not_promoted(self):
        script = b"\x00\x14" + SOURCE["hashlib"].new("ripemd160",sha256(KEY).digest(),usedforsecurity=False).digest()
        output, proof = fixture(script, family="p2wpkh")
        data = _classify(output, proof, context(), QUANTUM)
        self.assertEqual((data["exposure"], data["disclosure"]), ("unresolved_exposure","not_established"))
        local = {"txid":TXID,"vout":0,"kind":"local_key","id":"policy-key","data":KEY.hex()}
        data = _classify(output, [*proof,local], context(), QUANTUM)
        self.assertEqual((data["exposure"], data["disclosure"]), ("exposure_not_established","local_policy_only"))

    def test_archival_context_does_not_apply_modern_temporal_rules(self):
        old = ChainContext("main",100,ARCHIVAL_TIP_HASH,1_231_000_000,"archival_pre_cltv")
        route = {"predicate":"timelocked_single_signature","locktime":1}
        q, times, _ = evaluate({"confirmations":100,"coinbase":True},[route],"supported_template",old)
        self.assertEqual((q,times),("eligibility_unresolved",["unresolved"]))
        with self.assertRaises(ValidationError):
            ChainContext("main",100,ARCHIVAL_TIP_HASH,MTP,"modern")
        with self.assertRaises(ValidationError):
            ChainContext("regtest",100,H,MTP,"archival_pre_cltv")


class ProfileTests(unittest.TestCase):
    def test_explicit_ownership_network_and_identity(self):
        for field in ("mainnet_opt_in","owner_authorized","dedicated_restricted_identity"):
            with self.subTest(field=field),self.assertRaises(ValidationError):
                main_config(**{field: False})
        with self.assertRaises(ValidationError):
            main_config(host="localhost")
        with self.assertRaises(ValidationError):
            main_config(network="regtest")
        with self.assertRaises(ValidationError):
            BitcoinCoreConfig(wallet_name="test-watch",network="main")
        with self.assertRaises(ValidationError):
            BitcoinCoreAdapter(main_config(), credentials)
        from crv.adapters.bitcoin_core import RpcCredentials
        with self.assertRaises(AuthenticationError) as error:
            AuthorizedMainnetWalletAdapter(main_config(),lambda:RpcCredentials("__cookie__","secret-fixture")).observe_wallet()
        self.assertNotIn("secret-fixture",str(error.exception))

    def test_authorized_local_output_and_packaging_contracts(self):
        obs, fake = rpc_observe(raw=True)
        self.assertEqual(obs.to_local_dict()["profile"], "authorized_wallet")
        self.assertEqual(obs.to_local_dict()["server_restriction"], "operator_declared_unverified")
        receipt = obs.assess(threat_model=QUANTUM)
        document = receipt.to_local_dict()
        self.assertEqual(document["context"]["median_time_past"],MTP)
        self.assertEqual(document["profile"],"authorized_wallet")
        self.assertEqual(document["outputs"][0]["wallet_solvable"],True)
        self.assertEqual(document["outputs"][0]["exposure"],"unresolved_exposure")
        self.assertEqual(document["analysis"]["denominators"],{"observed_outputs":1,"observed_sats":1})
        self.assertNotIn("sats",json.dumps(receipt.redacted_summary()))
        self.assertNotIn(TXID,json.dumps(receipt.redacted_summary()))
        self.assertNotIn("test-watch",obs.to_local_json())
        self.assertEqual(set(fake.calls),{"getblockchaininfo","getnetworkinfo","getwalletinfo","gettxout","listunspent"})
        detached = AuthorizedWalletObservation(obs.to_local_json())
        self.assertEqual(detached.content_digest,obs.content_digest)
        self.assertEqual(detached.local_evidence().to_local_dict()["records"],[])
        wrong = obs.local_evidence().to_local_dict()
        wrong["observation_digest"] = "sha256:"+H
        with self.assertRaises(ValidationError):
            obs.assess(threat_model=QUANTUM,evidence=MainnetWalletEvidence(wrong))
        for name in ("mainnet_wallet_observation","empirical_wallet_evidence","empirical_exposure_report",
                     "utxo_temporal_eligibility"):
            self.assertEqual(schema(name)["properties"]["contract"]["const"],name)

    def test_wrong_chain_stale_mtp_and_wallet_capabilities(self):
        fake = main_rpc({"getblockchaininfo":lambda n:chain()})
        with patch.object(_RpcClient,"_exchange",side_effect=fake.exchange), self.assertRaises(UnsupportedNodeError):
            AuthorizedMainnetWalletAdapter(main_config(),credentials).observe_wallet()
        self.assertEqual(dict(fake.calls),{"getblockchaininfo":1})
        with self.assertRaises(UnsupportedNodeError):
            rpc_observe({"getnetworkinfo":lambda n:{"version":310000,"networkactive":True}})
        with self.assertRaises(UnsupportedWalletError):
            rpc_observe({"getwalletinfo":lambda n:wallet(private_keys_enabled=True)})
        with self.assertRaises(SnapshotConsistencyError):
            rpc_observe({"getblockchaininfo":lambda n:{**chain(network="main",height=HEIGHT),"mediantime":MTP+n}})
        with self.assertRaises(SnapshotConsistencyError):
            rpc_observe({"getblockchaininfo":lambda n:{**chain("d"*64 if n%2 else TIP,network="main",height=HEIGHT),
                                                      "mediantime":MTP}})

    def test_regtest_preserves_wire_api_and_distinct_result(self):
        obs, local = SOURCE["make_observation"]([(P2PK,0,"p2pk")])
        note = assess_regtest_wallet(obs,CryptographicEvidence(local),median_time_past=MTP,threat_model=QUANTUM)
        self.assertEqual(note.to_local_dict()["profile"],"controlled_regtest")
        self.assertEqual(note.to_local_dict()["analysis"]["conditional"]["output_weighted"],
                         {"numerator":1,"denominator":1})
        self.assertNotIn("value_weighted",note.to_local_dict()["analysis"]["conditional"])


class AggregateTests(unittest.TestCase):
    def test_weighting_and_joint_categories(self):
        totals = _Totals()
        for script, value, confirmations, family in ((P2PK,1,99,"p2pk"),(P2PK,0,100,"p2pk"),(b"\x51",9,100,"unknown")):
            row, records = fixture(script,confirmations,True,value,family)
            totals.add(_classify(row,records,context(),QUANTUM))
        report = totals.report(QUANTUM)
        self.assertEqual(report["denominators"],{"observed_outputs":3,"observed_sats":10})
        self.assertEqual(report["conditional"]["output_weighted"],{"numerator":2,"denominator":3})
        self.assertEqual(report["conditional"]["value_weighted"],{"numerator":1,"denominator":10})
        self.assertEqual(report["conditional"]["same_route_known_temporal_sats"],0)
        self.assertEqual(report["conditional"]["upper_sats"],10)
        self.assertEqual(sum(bucket["sats"] for bucket in report["joint"]),10)
        self.assertNotIn(TXID,json.dumps(report))

    def test_different_route_marginals_do_not_establish_same_route_intersection(self):
        exposed_locked = {"predicate":"timelocked_single_signature","signature":"ecdsa",
                          "threshold":1,"public_key_count":1,"locktime":201,"visibility":"output_script_public"}
        undisclosed_final = {"predicate":"single_signature","signature":"ecdsa","threshold":1,
                             "public_key_count":0,"visibility":"not_established"}
        row, records = fixture(P2PK, value=7)
        with patch("crv.empirical._measure._output", return_value={"value_sats":7,
            "script_family":"p2pk","alternative_paths":"supported_template","routes":[exposed_locked, undisclosed_final]}):
            classified = _classify(row, records, context(200), QUANTUM)
        self.assertEqual(classified["exposure"],"conditional_exposed")
        self.assertEqual(classified["eligibility"],"known_temporal_conditions_satisfied")
        self.assertFalse(classified["eligible_exposed_route"])
        totals = _Totals()
        totals.add(classified)
        metrics = totals.report(QUANTUM)["conditional"]
        self.assertEqual((metrics["lower_sats"],metrics["same_route_known_temporal_sats"],
                          metrics["established_exposure_unknown_eligibility_sats"]), (7,0,0))

    def test_full_validator_report_with_synthetic_chain_and_changed_pin(self):
        # This models the parser and report path only. PoW and anchor are relaxed
        # solely inside this fixture; production verification uses the fixed mainnet pin.
        previous = b"\x11"*32
        genesis = previous[::-1].hex()
        blocks = []
        for height in range(1,101):
            tx = b"\x01\x00\x00\x00\x01"+b"\x00"*32+b"\xff"*4+bytes([2,1,height])+b"\xff"*4+b"\x01"
            tx += (5_000_000_000).to_bytes(8,"little")+bytes([len(P2PK)])+P2PK+b"\x00"*4
            txid = sha256(sha256(tx).digest()).digest()
            header = b"\x01\x00\x00\x00"+previous+txid+(1_231_006_505+height).to_bytes(4,"little")
            header += bytes.fromhex("ffff001d")+b"\x00"*4
            previous = sha256(sha256(header).digest()).digest()
            blocks.append(header+b"\x01"+tx)
        with patch("crv.empirical._archive._GENESIS",genesis), patch("crv.empirical._archive._POW_MAX",(1<<256)-1), \
             patch("crv.empirical._archive.ARCHIVAL_TIP_HASH",previous[::-1].hex()):
            first = analyze_archival_prefix(iter(blocks),acquired_on="2026-12-12")
            second = analyze_archival_prefix(iter(blocks),acquired_on="2026-12-12")
            with self.assertRaises(ValidationError):
                analyze_archival_prefix(iter(blocks[:-1]),acquired_on="2026-12-12")
            damaged = list(blocks)
            damaged[0] = damaged[0][:-1]+b"\x01"
            with self.assertRaises(ValidationError):
                analyze_archival_prefix(iter(damaged),acquired_on="2026-12-12")
        self.assertEqual(first,second)
        self.assertNotIn("outputs",first)
        self.assertEqual(first["provenance"]["sampling"],"registered_cohort_census")
        self.assertEqual(first["analysis"]["denominators"],{"observed_outputs":100,"observed_sats":500_000_000_000})
        self.assertEqual(first["analysis"]["conditional"]["same_route_known_temporal_sats"],5_000_000_000)
        self.assertEqual(first["sensitivity"]["analysis"]["joint"][0]["exposure"],"exposure_not_established")

    def test_archival_selection_pinned_and_partial_failure(self):
        with self.assertRaises(ValidationError):
            analyze_archival_prefix([],acquired_on="2026-12-12")
        with self.assertRaises(ValidationError):
            analyze_archival_prefix([b"\x00"*81],acquired_on="2026-12-12")
        with self.assertRaises(ResourceLimitError):
            analyze_archival_prefix([b"\x00"*4097],acquired_on="2026-12-12")
        with self.assertRaises(ValidationError):
            analyze_archival_prefix([],acquired_on="20261212")
        with self.assertRaises(ValidationError):
            analyze_archival_prefix([],acquired_on="2026-12-12",acquisition="wallet_weighted_sample")

    def test_coinbase_encoding_and_monetary_limits(self):
        raw = b"\x01\x00\x00\x00\x01"+b"\x00"*32+b"\xff"*4+b"\x02\x01\x01"+b"\xff"*4+b"\x01"
        suffix = bytes([len(P2PK)])+P2PK+b"\x00"*4
        valid = raw + (5_000_000_000).to_bytes(8,"little") + suffix
        txid, outputs = _coinbase(valid)
        self.assertEqual(txid,sha256(sha256(valid).digest()).digest())
        self.assertEqual(outputs,[(5_000_000_000,P2PK)])
        for bad in (valid+b"\x00",valid[:-1],raw+(5_000_000_001).to_bytes(8,"little")+suffix):
            with self.assertRaises(ValidationError):
                _coinbase(bad)


if __name__ == "__main__":
    unittest.main()
