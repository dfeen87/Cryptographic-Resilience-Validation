"""10C. Reuse only Phase 8's fresh disconnected Regtest node and disposable wallet."""
import json
from pathlib import Path
from runpy import run_path
import sys

from contract import ROOT, check

BASE = run_path(str(ROOT / "tests/regtest/bitcoin_core_30_2.py"))
METHODS = (*BASE["SETUP"], "createrawtransaction", "signrawtransactionwithwallet",
           "testmempoolaccept", "generateblock", "decoderawtransaction")


def fresh(call):
    info = call("getnetworkinfo")
    chain = call("getblockchaininfo")
    check(info["version"] == 300200 and info["networkactive"] is False
          and info["connections"] == 0 and chain["chain"] == "regtest"
          and chain["blocks"] == 0, "require fresh offline Core 30.2 regtest")
    call("createwallet", ["trial"])
    mine, dest = [call("getnewaddress", ["", "bech32"], wallet="trial") for _ in range(2)]
    block, = call("generatetoaddress", [1, mine])
    coin = call("getblock", [block, 2])["tx"][0]
    output, = [o for o in coin["vout"] if o["value"] == 50]
    check(output["scriptPubKey"]["type"] == "witness_v0_keyhash", "wrong script")
    call("generatetoaddress", [98, mine])
    return mine, dest, {"txid": coin["txid"], "vout": output["n"], "sequence": 4294967294}


def spend(call, prev, dest, amount="50.00000000", lock=0):
    raw = call("createrawtransaction", [[prev], {dest: amount}, lock])
    signed = call("signrawtransactionwithwallet", [raw], wallet="trial")
    check(signed["complete"], "disposable signer incomplete")
    decoded = call("decoderawtransaction", [signed["hex"]])
    check(len(decoded["vin"]) == len(decoded["vout"]) == 1
          and len(decoded["vin"][0]["txinwitness"]) == 2
          and decoded["vout"][0]["scriptPubKey"]["address"] == dest
          and decoded["locktime"] == lock, "unexpected transaction")
    return raw, signed["hex"], decoded["txid"]


def accept(call, tx):
    result, = call("testmempoolaccept", [[tx]])
    return "allowed" if result["allowed"] else result["reject-reason"]


def exercise(binary):
    with BASE["_node"](binary, setup_methods=METHODS) as (_, _, call):
        mine, dest, prev = fresh(call)
        unsigned, signed, _ = spend(call, prev, dest, "49.99990000")
        _, locked, _ = spend(call, prev, dest, "49.99990000", 101)
        _, free, txid = spend(call, prev, dest)
        obs = {}

        def probe(name, tx, reasons):
            result = accept(call, tx)
            obs[name] = result
            print(name, result, flush=True)
            check(any(r in result.lower() for r in reasons), name)

        probe("99-deep", signed, ["bad-txns-premature-spend-of-coinbase"])
        call("generatetoaddress", [1, mine])
        probe("100-deep", signed, ["allowed"])
        probe("no-witness", unsigned, ["witness program hash mismatch"])
        probe("height-equal", locked, ["non-final"])
        call("generatetoaddress", [1, mine])
        probe("height-past", locked, ["allowed"])
        # The approval flag is external. Neither RPC consumes it.
        for approved in (False, True):
            probe(f"approval-{approved}", signed, ["allowed"])
        probe("zero-fee", free, ["min relay fee not met", "mempool min fee not met"])
        block = call("generateblock", [mine, [free]])["hash"]
        check(txid in call("getblock", [block, 1])["tx"]
              and call("gettxout", [txid, 0])["confirmations"] == 1, "not included")
        print("10C", json.dumps(dict(obs, included=True), sort_keys=True))


if __name__ == "__main__":
    exercise(Path(sys.argv[1]).resolve(strict=True))
