"""Authorized disposable Regtest only. The wallet supplies an ordinary valid witness."""
from hashlib import sha256
import hmac
import json
from pathlib import Path
import secrets
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase10"))
from contract import check
from regtest import BASE, METHODS, accept, fresh, spend


def statement(epoch, anchor, payment):
    return json.dumps(["phase11", "regtest", "permit", epoch, anchor, payment],
                      separators=(",", ":")).encode()


def passes(keys, receipts, current):
    # Illustrative off-chain acknowledgments. No claim of independent custody.
    valid = {i for i, mac in receipts if i in keys and
             hmac.compare_digest(mac, hmac.digest(keys[i], current, "sha256"))}
    return len(valid) >= 2


def exercise(binary):
    methods = (*METHODS, "invalidateblock", "getblockhash", "getrawtransaction")
    with BASE["_node"](binary, setup_methods=methods) as (_, _, call):
        mine, dest, prev = fresh(call)
        anchor, = call("generatetoaddress", [1, mine])
        old = [prev["txid"], prev["vout"], False]
        check(call("gettxout", old)["confirmations"] == 100, "initial depth")
        raw, signed, txid = spend(call, prev, dest, "49.99990000")
        payment = sha256(bytes.fromhex(signed)).hexdigest()
        first, later = [statement(epoch, anchor, payment) for epoch in (0, 1)]
        keys = {i: secrets.token_bytes(32) for i in range(3)}
        receipts = [(i, hmac.digest(keys[i], first, "sha256")) for i in (0, 1)]
        check(passes(keys, receipts, first), "current approvals")
        check(not passes(keys, [receipts[0]] * 2, first), "duplicate voter")
        check(not passes(keys, receipts, statement(0, anchor, "different")), "wrong payment")
        check("witness" in accept(call, raw).lower(), "missing witness was not rejected")
        check(accept(call, signed) == "allowed", "ordinary wallet witness")
        check(not passes(keys, receipts, later), "stale epoch")
        check(accept(call, signed) == "allowed", "local epoch changed Core admission")

        def include():
            block = call("generateblock", [mine, [signed]])["hash"]
            check(call("getrawtransaction", [txid, False, block]) == signed,
                  "included bytes differ")
            output = call("gettxout", [txid, 0, False])
            check(output["value"] * 100000000 == 4999990000 and output["confirmations"] == 1
                  and call("gettxout", old) is None, "active-chain balance")
            return block

        block = include()
        call("invalidateblock", [block])
        check(call("getblockchaininfo")["blocks"] == 100, "unexpected fork height")
        for _ in range(2):
            call("generateblock", [mine, []])
        check(call("getblockhash", [101]) != block and call("getblockhash", [100]) == anchor,
              "replacement suffix")
        check(call("gettxout", old)["value"] == 50 and
              call("gettxout", [txid, 0, False]) is None, "predecessor not restored")
        check(not passes(keys, receipts, later), "external watermark rewound")
        check(passes(keys, receipts, first), "simulated paired rollback control")
        check(include() != block, "must be a distinct block")
        info = call("getnetworkinfo")
        check(info["connections"] == 0 and not info["networkactive"] and
              call("getblockchaininfo")["chain"] == "regtest", "isolation")
        result = dict(chain="regtest", version=info["version"], peers=0,
                      ordinary_wallet_witness=True, quantum_operation=False,
                      off_chain_votes=2, duplicate_vote_accepted=False, missing_witness_accepted=False,
                      off_chain_decisions=[True, False, False], rolled_back_policy_control=True,
                      core_mempool_before_after_epoch=[True, True],
                      same_signed_bytes_at_heights=[101, 103], restored_at_height=102,
                      active_successor_sats=4999990000, fee_per_active_path_sats=10000)
    print("PHASE11_REGTEST " + json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    exercise(Path(sys.argv[1]).resolve(strict=True))
