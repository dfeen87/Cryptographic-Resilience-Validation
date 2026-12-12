"""Report redacted exposure for an existing isolated Bitcoin Core 30.2 Regtest wallet."""

import argparse
from getpass import getpass
import json

from crv import schema
from crv.adapters.bitcoin_core import BitcoinCoreAdapter, BitcoinCoreConfig, RpcCredentials
from crv.exposure import ExposureEngine, ThreatModel


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wallet")
    parser.add_argument("--port", type=int, default=18443)
    parser.add_argument("--rpc-user")
    parser.add_argument("--check-install", action="store_true")
    args = parser.parse_args()
    if args.check_install:
        print(schema("utxo_exposure_inventory")["title"])
        return
    if not args.wallet or not args.rpc_user:
        parser.error("--wallet and --rpc-user are required for live Regtest")
    adapter = BitcoinCoreAdapter(BitcoinCoreConfig(wallet_name=args.wallet, port=args.port),
        lambda: RpcCredentials(args.rpc_user, getpass("Local RPC password: ")))
    observation, evidence = adapter.observe_wallet_with_evidence()
    result = ExposureEngine().assess_utxos(observation, evidence=evidence,
        threat_model=ThreatModel("hypothetical_secp256k1_dlp_break"))
    print(json.dumps(result.redacted_summary(), sort_keys=True))


if __name__ == "__main__":
    main()
