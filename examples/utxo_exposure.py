"""Synthetic point-in-time exposure, exact accounting and redacted sharing."""

import argparse
import hashlib
import json
from hashlib import sha256

from crv.adapters.bitcoin_core import WalletObservation
from crv.exposure import CryptographicEvidence, ExposureEngine, ThreatModel

KEY = bytes.fromhex("0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798")
TIP = "a" * 64
OBSERVATION_LIMITATIONS = [
    "bounded_wallet_rpc_view", "independent_source_authenticity_unverified",
    "non_atomic_wallet_and_mempool_view", "omitted_wallet_outputs_possible",
    "reorganizations_possible", "spending_predicates_unestablished",
]


def make_observation(fixtures, tip=TIP):
    """Build a synthetic observation with the documented Phase 8B wire format."""
    outputs, evidence = [], []
    for index, (script, value, family) in enumerate(fixtures, 1):
        txid = f"{index:064x}"
        outputs.append({
            "txid": txid, "vout": 0, "value_sats": value, "confirmations": 1,
            "coinbase": False, "state": "confirmed", "wallet_safe": True, "wallet_solvable": False,
            "script_family": family, "script_digest": "sha256:" + sha256(script).hexdigest(),
            "spending_predicate": "unestablished",
        })
        evidence.append({"id": f"script-{index}", "txid": txid, "vout": 0, "kind": "output_script", "data": script.hex()})
    doc = {
        "schema_version": "1.0.0", "contract": "bitcoin_core_observation", "network": "regtest",
        "source_type": "bitcoin_core_rpc",
        "content": {
            "adapter_version": "1.1.0", "rpc_profile": "bitcoin-core-30.2-jsonrpc-2-readonly",
            "endpoint_scope": "loopback", "consistency": "repeated_agreement_non_atomic",
            "inventory_coverage": "partial_wallet_rpc",
            "node": {"core_version": 300200, "height": 222, "headers": 222, "best_block_hash": tip,
                     "initial_block_download": False, "p2p_network_active": False},
            "wallet": {"alias": "synthetic", "type": "watch_only_descriptor", "private_keys_enabled": False,
                       "descriptors": True, "external_signer": False, "scanning": False,
                       "last_processed_height": 222, "last_processed_hash": tip},
            "outputs": outputs, "observed_total_sats": sum(item["value_sats"] for item in outputs),
            "limitations": list(OBSERVATION_LIMITATIONS),
        },
    }
    encoded = json.dumps(doc, sort_keys=True, separators=(",", ":")).encode("ascii")
    doc.update(content_digest="sha256:" + sha256(encoded).hexdigest(), collected_at="2026-01-01T00:00:00Z")
    observation = WalletObservation(doc)
    return observation, {"schema_version": "1.0.0", "contract": "cryptographic_evidence", "network": "regtest",
                         "observation_digest": observation.content_digest, "records": evidence}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit the full machine-readable synthetic inventory")
    args = parser.parse_args()
    key_hash = hashlib.new("ripemd160", sha256(KEY).digest(), usedforsecurity=False).digest()
    sources = [
        (b"\x21" + KEY + b"\xac", 1, "p2pk"),
        (b"\x00\x14" + key_hash, 400, "p2wpkh"),
        (b"\x51", 99, "unknown"),
    ]
    observation, supplied = make_observation(sources)
    supplied["records"].append({"id": "local-key", "txid": f"{2:064x}", "vout": 0,
                                "kind": "local_key", "data": KEY.hex()})
    result = ExposureEngine().assess_utxos(observation, evidence=CryptographicEvidence(supplied),
        threat_model=ThreatModel("hypothetical_secp256k1_dlp_break"))
    aggregate = result.to_dict()["aggregate"]
    assert aggregate["observed_sats"] == 500
    assert aggregate["conditional_bounds"] == {"lower_sats": 1, "upper_sats": 500}
    if args.json:
        print(result.to_json())
    else:
        print("Synthetic observed sats = 500. Conditional point-in-time interval = [1, 500] sats.")
        print(json.dumps(result.redacted_summary(), sort_keys=True))
