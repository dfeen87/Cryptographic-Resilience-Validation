"""Privileged, synthetic Regtest fixture for exposed keys and independent eligibility."""

import argparse
from pathlib import Path
from runpy import run_path

from crv.adapters.bitcoin_core import BitcoinCoreAdapter, BitcoinCoreConfig, RpcCredentials, UnsupportedNodeError
from crv.empirical import AuthorizedMainnetWalletAdapter, AuthorizedMainnetWalletConfig, assess_regtest_wallet
from crv.exposure import ThreatModel

BASE = run_path(str(Path(__file__).with_name("bitcoin_core_30_2.py")))
KEY = "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798"
KEY_SCRIPT = "21" + KEY + "ac"
LOCK_SCRIPT = "0165b175" + KEY_SCRIPT  # Minimal ScriptNum 101, CLTV, DROP.


def _descriptor(call, expression):
    return call("getdescriptorinfo", [expression])["descriptor"]


def exercise(binary):
    with BASE["_node"](binary, setup_methods=(*BASE["SETUP"], "generatetodescriptor")) as (port, observer, call):
        call("createwallet", ["miner"])
        call("createwallet", {"wallet_name": "watch", "disable_private_keys": True, "blank": True})
        mining = call("getnewaddress", wallet="miner")
        hashed = call("getnewaddress", ["", "bech32"], wallet="miner")
        ordered = [f"raw({LOCK_SCRIPT})", f"pk({KEY})", f"addr({hashed})", "raw(51)"]
        descs = [_descriptor(call, expression) for expression in ordered]
        assert all(row["success"] for row in call(
            "importdescriptors", [[{"desc": desc, "timestamp": 0} for desc in descs]], wallet="watch"))
        names = ("absolute_lock", "plain_key", "undisclosed_hash", "unresolved_script")
        outpoints = {}
        known_amounts = {}
        for name, desc in zip(names, descs):
            block_hash, = call("generatetodescriptor", [1, desc])
            coinbase = call("getblock", [block_hash, 2])["tx"][0]
            output, = [row for row in coinbase["vout"] if row["value"] == 50]
            outpoints[name] = coinbase["txid"], output["n"]
            known_amounts[name] = 5_000_000_000
        call("generatetoaddress", [95, mining])
        adapter = BitcoinCoreAdapter(BitcoinCoreConfig(wallet_name="watch", port=port),
                                     lambda: RpcCredentials(*observer))
        model = ThreatModel("hypothetical_secp256k1_dlp_break")

        def observe(expected_tip):
            observation, evidence = adapter.observe_wallet_with_evidence()
            tip = call("getblockchaininfo")
            assert tip["blocks"] == expected_tip
            assert tip["bestblockhash"] == observation.to_dict()["content"]["node"]["best_block_hash"]
            assessment = assess_regtest_wallet(observation, evidence, median_time_past=tip["mediantime"], threat_model=model)
            result = assessment.to_local_dict()
            standard = {(row["txid"], row["vout"]): row for row in result["outputs"]}
            assert set(standard) == set(outpoints.values())
            rows = {name: standard[outpoint] for name, outpoint in outpoints.items()}
            assert {name: row["value_sats"] for name, row in rows.items()} == known_amounts
            assert result["analysis"]["denominators"] == {"observed_outputs": 4, "observed_sats": 20_000_000_000}
            assert sum(row["sats"] for row in result["analysis"]["joint"]) == 20_000_000_000
            assert result["analysis"]["conditional"]["lower_sats"] == 10_000_000_000
            return result, rows, observation

        result, rows, _ = observe(99)
        assert rows["absolute_lock"]["exposure"] == "conditional_exposed"
        assert rows["absolute_lock"]["eligibility"] == "coinbase_maturity_pending"
        assert result["analysis"]["conditional"]["same_route_known_temporal_sats"] == 0
        call("generatetoaddress", [1, mining])
        result, rows, observation = observe(100)
        raw = { (row["txid"], row["vout"]): row for row in observation.to_dict()["content"]["outputs"]}
        assert raw[outpoints["absolute_lock"]]["state"] == "immature_coinbase"
        assert rows["absolute_lock"]["confirmations"] == 100
        assert rows["absolute_lock"]["eligibility"] == "known_temporal_condition_unsatisfied"
        assert rows["absolute_lock"]["routes"][0]["locktime"] == result["context"]["candidate_height"] == 101
        assert rows["plain_key"]["eligibility"] == "coinbase_maturity_pending"
        call("generatetoaddress", [1, mining])
        result, rows, _ = observe(101)
        assert rows["absolute_lock"]["eligibility"] == "known_temporal_conditions_satisfied"
        assert rows["plain_key"]["confirmations"] == 100
        assert rows["plain_key"]["eligibility"] == "known_temporal_conditions_satisfied"
        assert result["analysis"]["conditional"]["same_route_known_temporal_sats"] == 10_000_000_000
        call("generatetoaddress", [2, mining])
        _, rows, _ = observe(103)
        assert rows["undisclosed_hash"]["exposure"] == "unresolved_exposure"
        assert rows["unresolved_script"]["eligibility"] == "unsupported_predicate"
        status, _ = BASE["_http"](port, observer, "sendrawtransaction", [])
        assert status == 403
        config = AuthorizedMainnetWalletConfig(wallet_name="watch", port=port, mainnet_opt_in=True,
                                               owner_authorized=True, dedicated_restricted_identity=True)
        try:
            AuthorizedMainnetWalletAdapter(config, lambda: RpcCredentials(*observer)).observe_wallet()
        except UnsupportedNodeError:
            pass
        else:
            raise AssertionError("Mainnet profile accepted isolated Regtest")
        print("Verified live 99/100-confirmation maturity boundary and strict height-lock boundary")
        print("Reconciled four synthetic outpoints and 20000000000 sats; retained unresolved routes")
        print("Regtest rejected by authorized mainnet profile; prohibited RPC denied by server")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bitcoind", type=Path)
    exercise(parser.parse_args().bitcoind.resolve(strict=True))
