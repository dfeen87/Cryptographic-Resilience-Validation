"""Paired structural modeling of one actual isolated Regtest wallet observation.

Only privileged fixture setup generates synthetic blocks; the SDK observes read-only.
No live output identifiers, source digests, or wallet-specific receipts are printed.
"""
import argparse
import json
from pathlib import Path
from runpy import run_path

from crv.adapters.bitcoin_core import BitcoinCoreAdapter, BitcoinCoreConfig, RpcCredentials
from crv.dependencies import DependencyEvidenceEngine
from crv.empirical import assess_regtest_wallet
from crv.exposure import ExposureEngine, ThreatModel, project_exposure

BASE = run_path(str(Path(__file__).with_name("bitcoin_core_30_2.py")))
EX = run_path(str(Path(__file__).resolve().parents[2] / "examples/dependency_evidence.py"))
KEY = "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798"


def exercise(binary):
    with BASE["_node"](binary, setup_methods=(*BASE["SETUP"], "generatetodescriptor")) as (port, observer, call):
        call("createwallet", ["miner"])
        call("createwallet", {"wallet_name":"watch", "disable_private_keys":True, "blank":True})
        mining = call("getnewaddress", wallet="miner")
        descriptor = call("getdescriptorinfo", [f"pk({KEY})"])["descriptor"]
        assert all(r["success"] for r in call("importdescriptors", [[{"desc":descriptor,"timestamp":0}]], wallet="watch"))
        call("generatetodescriptor", [1, descriptor])
        call("generatetoaddress", [99, mining])
        adapter = BitcoinCoreAdapter(BitcoinCoreConfig(wallet_name="watch", port=port),
                                     lambda: RpcCredentials(*observer))
        observation, crypto = adapter.observe_wallet_with_evidence()
        tip = call("getblockchaininfo")
        assert tip["blocks"] == 100
        assert tip["bestblockhash"] == observation.to_dict()["content"]["node"]["best_block_hash"]
        threat = ThreatModel("hypothetical_secp256k1_dlp_break")
        inventory = ExposureEngine().assess_utxos(observation, threat_model=threat, evidence=crypto)
        measurement = assess_regtest_wallet(observation, crypto, median_time_past=tip["mediantime"], threat_model=threat)
        observed = inventory.to_dict()["outputs"]
        assert len(observed) == 1
        row = observed[0]
        assert row["value_sats"] == 5_000_000_000 and row["exposure"] == "conditional_exposed"
        points = ((row["txid"],row["vout"]),)
        projected = project_exposure(inventory, outpoints=points).dependency_inventory()
        a,b,p,c = EX["base"]()
        inv = a["inventory"]
        # Replace synthetic settlement with exactly the observed projection.
        inv["graph"]["roots"] = [r for r in inv["graph"]["roots"] if r["id"] != "settlement-root"]
        inv["graph"]["components"] = [r for r in inv["graph"]["components"] if r["id"] != "direct"]
        a["root_categories"] = [r for r in a["root_categories"] if r["root_id"] != "settlement-root"]
        inv["graph"]["roots"].extend(projected["graph"]["roots"])
        inv["graph"]["components"].extend(projected["graph"]["components"])
        a["root_categories"].append({"root_id":"secp256k1-dlp","category":"mathematical"})
        inv["assumption_ids"].extend(projected["assumption_ids"])
        inv["dependency_coverage"] = "incomplete"
        inv["settlement"] = projected["settlement"]
        p["outcomes"][0]["path_ids"] = ["authorize", *[r["id"] for r in inv["settlement"]["paths"]]]
        engine = DependencyEvidenceEngine()
        def assess():
            return engine.assess(architecture=a, evidence=b, uncertainty=p, as_of=5, content=c,
                                 exposure=inventory, outpoints=points, measurement=measurement).to_dict()
        first = assess()
        EX["shared"](a,"common-host","infra","infrastructure")
        second = assess()
        results = []
        for name, report, expected in (("separate-declared-domains",first,2),("shared-declared-host",second,1)):
            gov = EX["result_for"](report,"governance")
            settlement = EX["result_for"](report,"settlement")
            composite = EX["result_for"](report,"common-outcome")
            assert EX["exact_interval"](gov) == (expected,expected)
            assert EX["exact_interval"](settlement) == EX["exact_interval"](composite) == (1,1)
            assert report["operational_assurance"] == "not_established"
            assert report["evaluation"]["evaluations"][0]["verification_status"] == "verification_passed"
            assert report["evaluation"]["evaluations"][0]["claim_status"] == "not_established"
            results.append({"architecture":name,"governance_cut":gov["conditional_interval"]["lower"]["value"],
                            "settlement_cut":settlement["conditional_interval"]["lower"]["value"],
                            "composite_cut":composite["conditional_interval"]["lower"]["value"],
                            "governance_witness":gov["cuts"][0]["cut"]["witness"]})
        assert first["exposure"] == second["exposure"]
        assert EX["result_for"](first,"settlement") == EX["result_for"](second,"settlement")
        temporal = first["exposure"]["phase8c1_outputs"][0]
        assert temporal["eligibility"] == "known_temporal_conditions_satisfied"
        assert temporal["eligible_exposed_route"]
        assert BASE["_http"](port, observer, "sendrawtransaction", [])[0] == 403
        return {"profile":"phase8d3-live-regtest-paired-v1","observed_outputs":len(observed),
                "observed_sats":row["value_sats"],"candidate_height":101,
                "eligibility":temporal["eligibility"],"conditional_exposure":row["exposure"],
                "same_observation_and_settlement":True,"prohibited_rpc_denied":True,
                "architectures":results,"operational_assurance":"not_established",
                "limitations":["synthetic_custody_architectures","isolated_regtest_only","declared_paths_only"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bitcoind",type=Path)
    print(json.dumps(exercise(parser.parse_args().bitcoind.resolve(strict=True)),sort_keys=True,separators=(",",":")))
