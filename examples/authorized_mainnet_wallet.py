"""Opt-in local analysis of an authorized watch-only Bitcoin Core 30.2 wallet."""

import argparse
from getpass import getpass
import json

from crv import schema
from crv.adapters.bitcoin_core import RpcCredentials
from crv.empirical import AuthorizedMainnetWalletAdapter, AuthorizedMainnetWalletConfig
from crv.exposure import ThreatModel


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wallet")
    parser.add_argument("--rpc-user")
    parser.add_argument("--port", type=int, default=8332)
    parser.add_argument("--enable-mainnet", action="store_true")
    parser.add_argument("--owner-authorized", action="store_true")
    parser.add_argument("--dedicated-restricted-identity", action="store_true")
    parser.add_argument("--check-install", action="store_true")
    args = parser.parse_args()
    if args.check_install:
        print(schema("empirical_exposure_report")["properties"]["contract"]["const"])
        return
    if not args.wallet or not args.rpc_user:
        parser.error("Choose an already loaded wallet and the dedicated restricted RPC identity")
    config = AuthorizedMainnetWalletConfig(
        wallet_name=args.wallet, port=args.port, mainnet_opt_in=args.enable_mainnet,
        owner_authorized=args.owner_authorized, dedicated_restricted_identity=args.dedicated_restricted_identity,
    )
    adapter = AuthorizedMainnetWalletAdapter(config, lambda: RpcCredentials(args.rpc_user, getpass("Local RPC password: ")))
    observed = adapter.observe_wallet(include_script_evidence=True)
    result = observed.assess(threat_model=ThreatModel("hypothetical_secp256k1_dlp_break"))
    print(json.dumps(result.redacted_summary(), sort_keys=True))


if __name__ == "__main__":
    main()
