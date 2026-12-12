"""Privileged synthetic Regtest fixtures for phase 8C. Never packaged with CRV."""

import argparse
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from runpy import run_path

from crv import ResilienceEngine
from crv.adapters.bitcoin_core import BitcoinCoreAdapter, BitcoinCoreConfig, RpcCredentials
from crv.exposure import CryptographicEvidence, ExposureEngine, ThreatModel, project_exposure

BASE = run_path(str(Path(__file__).with_name("bitcoin_core_30_2.py")))
KEY_A = "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798"
KEY_B = "02c6047f9441ed7d6d3045406e95c07cd85c778e4b8cef3ca7abac09b95c709ee5"
TAP_INTERNAL = "187791b6f712a8ea41c8ecdd0ee77fab3e85263b37e1ec18a3651926b3a6cf27"
TAP_LEAF_KEY = "d85a959b0290bf19bb89ed43c916be835475d013da4b362117393e25a48229b8"
TAP_CONTROL = "c1" + TAP_INTERNAL


def _descriptor(call, expression):
    return call("getdescriptorinfo", [expression])["descriptor"]


def _address(call, expression):
    address, = call("deriveaddresses", [_descriptor(call, expression)])
    return address


def _branch(txids, index):
    level = [bytes.fromhex(item)[::-1] for item in txids]
    branch = []
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        branch.append(level[index ^ 1][::-1].hex())
        level = [sha256(sha256(a + b).digest()).digest() for a, b in zip(level[::2], level[1::2])]
        index //= 2
    return branch


def exercise(binary):
    methods = (*BASE["SETUP"], "deriveaddresses", "generatetodescriptor", "getblockheader")
    with BASE["_node"](binary, setup_methods=methods) as (port, observer, call):
        call("createwallet", ["miner"])
        call("createwallet", ["receiver"])
        call("createwallet", {"wallet_name": "watch", "disable_private_keys": True, "blank": True})
        mining = call("getnewaddress", wallet="miner")
        reused = call("getnewaddress", ["", "legacy"], wallet="receiver")
        fresh = call("getnewaddress", ["", "bech32"], wallet="receiver")
        multi = _address(call, f"wsh(multi(2,{KEY_A},{KEY_B}))")
        unsupported = _address(call, f"wsh(or_i(pk({KEY_A}),pk({KEY_B})))")
        tap = _address(call, f"tr({TAP_INTERNAL},pk({TAP_LEAF_KEY}))")
        expressions = [f"addr({address})" for address in (reused, fresh, multi, unsupported, tap)]
        expressions.append(f"pk({KEY_A})")
        imports = [{"desc": _descriptor(call, expression), "timestamp": 0} for expression in expressions]
        assert all(row["success"] for row in call("importdescriptors", [imports], wallet="watch"))
        call("generatetoaddress", [102, mining])
        call("sendtoaddress", [reused, "0.15000000"], wallet="miner")
        call("generatetoaddress", [1, mining])
        history = call("sendtoaddress", [mining, "0.05000000"], wallet="receiver")
        history_tx = call("gettransaction", [history, False, True], wallet="receiver")
        assert len(history_tx["decoded"]["vin"]) == 1

        fixtures = [(reused, "0.12345678", "p2pkh", "conditional_exposed"),
                    (fresh, "0.00004567", "p2wpkh", "unresolved_exposure"),
                    (multi, "0.02000000", "p2wsh", "exposure_not_established"),
                    (unsupported, "0.03000000", "p2wsh", "unsupported_predicate"),
                    (tap, "0.04000000", "p2tr", "conditional_exposed")]
        expected = {}
        ids = {}
        for address, amount, family, exposure in fixtures:
            txid = call("sendtoaddress", [address, amount], wallet="miner")
            point = (txid, BASE["_vout"](call, txid, address))
            ids[address] = point
            expected[point] = (int(Decimal(amount) * 100_000_000), family, exposure)
        blockhash, = call("generatetodescriptor", [1, _descriptor(call, f"pk({KEY_A})")])
        block = call("getblock", [blockhash, 2])
        coinbase = block["tx"][0]
        script = "21" + KEY_A + "ac"
        coin, = [row for row in coinbase["vout"] if row["scriptPubKey"]["hex"] == script]
        expected[(coinbase["txid"], coin["n"])] = (int(coin["value"] * 100_000_000), "p2pk", "conditional_exposed")

        txids = [row["txid"] for row in block["tx"]]
        index = txids.index(history)
        tip_proof = {"header": call("getblockheader", [blockhash, False]),
                     "tx_count": len(txids), "tx_index": index, "branch": _branch(txids, index)}
        adapter = BitcoinCoreAdapter(BitcoinCoreConfig(wallet_name="watch", port=port),
                                     lambda: RpcCredentials(*observer))
        observation, raw = adapter.observe_wallet_with_evidence()
        assert observation.to_dict()["content"]["node"]["best_block_hash"] == blockhash
        data = raw.to_local_dict()
        extra = [
            (reused, {"id": "confirmed-disclosure", "kind": "historical_transaction",
                      "data": history_tx["hex"], "input_index": 0, "tip_proof": tip_proof}),
            (multi, {"id": "multisig-witness", "kind": "witness_script", "data": "5221" + KEY_A + "21" + KEY_B + "52ae"}),
            (unsupported, {"id": "alternative-witness", "kind": "witness_script",
                           "data": "6321" + KEY_A + "ac6721" + KEY_B + "ac68"}),
            (tap, {"id": "verified-tapleaf", "kind": "taproot_leaf", "data": "20" + TAP_LEAF_KEY + "ac",
                   "control": TAP_CONTROL}),
        ]
        for address, record in extra:
            txid, vout = ids[address]
            data["records"].append(dict(record, txid=txid, vout=vout))
        engine = ExposureEngine()
        threat = ThreatModel("hypothetical_secp256k1_dlp_break")
        result = engine.assess_utxos(observation, evidence=CryptographicEvidence(data), threat_model=threat)
        value = result.to_dict()
        rows = {(row["txid"], row["vout"]): row for row in value["outputs"]}
        assert {key: (row["value_sats"], row["script_family"], row["exposure"]) for key, row in rows.items()} == expected
        assert rows[ids[reused]]["routes"][0]["visibility"] == "observed_tip_txid_inclusion"
        assert rows[ids[multi]]["routes"][0]["threshold"] == 2
        assert rows[ids[tap]]["alternative_paths"] == "unresolved"
        assert rows[ids[tap]]["routes"][1]["signature"] == "schnorr"
        assert rows[ids[fresh]]["routes"][0]["public_key_count"] == 0
        total = sum(row[0] for row in expected.values())
        lower = sum(row[0] for row in expected.values() if row[2] == "conditional_exposed")
        aggregate = value["aggregate"]
        assert aggregate["observed_sats"] == total
        assert aggregate["conditional_bounds"] == {"lower_sats": lower, "upper_sats": total}
        assert sum(item["sats"] for item in aggregate["exposure_classes"].values()) == total
        assert sum(item["outputs"] for item in aggregate["exposure_classes"].values()) == 6
        restricted = BASE["_http"](port, observer, "getblockheader", [blockhash, False])[0]
        assert restricted == 403
        project = project_exposure(result, outpoints=tuple(expected))
        assessment = ResilienceEngine().assess_structure(project.dependency_inventory()).to_dict()
        assert assessment["structure"]["settlement"]["declared_cut"]["witness"] == ["secp256k1-dlp"]
        assert assessment["structure"]["composite"]["kind"] == "unknown"
        assert assessment["evidence_conjunction"] == "UNKNOWN_OR_NOT_ESTABLISHED"
        print(f"Phase 8C matched six live outpoints. Point-in-time sats: total={total} lower={lower} upper={total}")
        print("Verified tip disclosure, local multisig commitment and Taproot control block; preserved unresolved routes")
        print("Shared DLP root and unknown composite verified; additional raw-history RPC denied by server")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bitcoind", type=Path)
    exercise(parser.parse_args().bitcoind.resolve(strict=True))
