"""Observe an existing watch-only Bitcoin Core 30.2 Regtest wallet."""

import argparse
from getpass import getpass
import json

from crv import AssessmentError, schema
from crv.adapters.bitcoin_core import BitcoinCoreAdapter, BitcoinCoreConfig, RpcCredentials


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wallet", help="local wallet name")
    parser.add_argument("--alias", default="wallet", help="non-sensitive observation alias")
    parser.add_argument("--port", default=18443, type=int, help="local Regtest RPC port")
    parser.add_argument("--rpc-user", help="dedicated RPC identity")
    parser.add_argument("--local-details", action="store_true", help="include locally sensitive output details")
    parser.add_argument("--check-install", action="store_true", help="check packaged schema without connecting")
    args = parser.parse_args()
    if args.check_install:
        print(schema("bitcoin_core_observation")["title"])
        return 0
    if not args.wallet or not args.rpc_user:
        parser.error("--wallet and --rpc-user are required for a live observation")

    def credential_provider():
        return RpcCredentials(args.rpc_user, getpass("Local RPC password: "))

    try:
        adapter = BitcoinCoreAdapter(
            BitcoinCoreConfig(wallet_name=args.wallet, wallet_alias=args.alias, port=args.port),
            credential_provider=credential_provider,
        )
        observation = adapter.observe_wallet()
        print(observation.to_json() if args.local_details else json.dumps(observation.redacted_summary(), sort_keys=True))
    except AssessmentError as exc:
        parser.exit(1, f"{exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
