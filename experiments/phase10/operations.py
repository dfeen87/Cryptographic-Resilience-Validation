"""10F. Synthetic one-output trial under the Phase 8 disconnected node guard."""
from copy import deepcopy
from hashlib import sha256
import json
import multiprocessing
import os
from pathlib import Path
from runpy import run_path
import sys
from tempfile import TemporaryDirectory

from crv.migration import MigrationReportingEngine
from contract import ROOT, check
from model import advance, balance
from oracle import replay
from processes import trial
from regtest import BASE, METHODS, fresh, spend

SATS = 5_000_000_000
GROUPS = [(0,), (1,), (2,)]


def fingerprint(data):
    return sha256(data).hexdigest()


def write_then_stop(path, data):
    with path.open("xb") as output:
        output.write(data)
        output.flush()
        os.fsync(output.fileno())
    os._exit(17)  # interrupted before acknowledgement, no wallet or chain state here


def recover(path, checkpoint):
    data = path.read_bytes()
    if fingerprint(data) != checkpoint:
        raise ValueError("journal differs from external checkpoint")
    record = json.loads(data)
    stage = advance(0, record["event"], record["serial"], record["sats"], SATS, True)
    return stage, record["proposal"]


def reject(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("unexpected acceptance")


def journal(proposal, value):
    data = json.dumps(dict(event="authorize", serial=1, sats=value, proposal=proposal),
                      sort_keys=True).encode()
    checkpoint = fingerprint(data)
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "journal"
        writer = multiprocessing.get_context("spawn").Process(
            target=write_then_stop, args=(path, data))
        writer.start()
        writer.join(15)
        if writer.is_alive():
            writer.kill()
            writer.join()
        check(writer.exitcode == 17, "writer interruption")
        stage, restored = recover(path, checkpoint)
        check(restored == proposal and stage == 1, "authorization recovery")
        path.write_bytes(b"{}")
        reject(recover, path, checkpoint)
        path.write_bytes(data)
        check(recover(path, checkpoint) == (stage, proposal), "checkpoint restore")
    reject(advance, stage, "authorize", 1, value, value, True)
    reject(advance, stage, "confirm", 2, value, value, False)
    reject(advance, stage, "confirm", 2, value - 10000, value, True)
    return stage


def project(call, prev, txid, inclusion):
    old = call("gettxout", [prev["txid"], prev["vout"], False])
    new = call("gettxout", [txid, 0, False])
    if new is None or old is not None or call("getblockhash", [101]) != inclusion:
        return None
    check(new["value"] * 100000000 == SATS, "value change")
    return new["confirmations"]


def compare(stocks):
    fixture = run_path(str(ROOT / "examples/value_time.py"))
    model = deepcopy(fixture["MODEL"])
    for asset in model["assets"]:
        asset["value_sats"] = SATS
        asset["settlement_targets"] = [["rule-a"]]
    # The second root in the template is unused. No cryptographic improvement.
    report = MigrationReportingEngine().assess(model, fixture["TRAJECTORY"]).to_dict()
    rows = report["timeline"]
    check(len(rows) == len(stocks) == 3, "ledger length")
    for row, (old, pending, new) in zip(rows, stocks):
        check(row["tracked_sats"] == old + new == SATS and row["pending_sats"] == pending
              and row["confirmed_transition_sats"] == new and row["live_output_count"] == 1,
              "lineage mismatch")
    scores = replay(report["assessment"]["migration"], SATS, (0, 3, 1), 2, shared=True, budget=0)
    check(scores == (1, 4, 20000000000), "unexpected profile")
    return scores


def exercise(binary):
    methods = (*METHODS, "invalidateblock", "getblockhash")
    with BASE["_node"](binary, setup_methods=methods) as (_, _, call):
        mine, dest, prev = fresh(call)
        call("generatetoaddress", [1, mine])
        old = [prev["txid"], prev["vout"], False]
        initial = call("gettxout", old)
        check(initial["value"] * 100000000 == SATS and initial["confirmations"] == 100,
              "initial cohort")
        stocks = [balance(0, SATS)]
        raw = call("createrawtransaction", [[prev], {dest: "50.00000000"}, 0])
        proposal = fingerprint(bytes.fromhex(raw))
        check(trial(GROUPS, "common", proposal) < 2, "common outage")
        check(trial(GROUPS, "stale", proposal) < 2, "stale votes")
        check(trial(GROUPS, "first", proposal) == 2, "degraded quorum")
        stage = journal(proposal, SATS)
        unsigned, signed, txid = spend(call, prev, dest)
        check(unsigned == raw and call("decoderawtransaction", [raw])["txid"] == txid,
              "approval binding")
        check(call("gettxout", old) == initial and call("gettxout", [txid, 0, False]) is None,
              "pending lineage")
        stocks.append(balance(stage, SATS))
        block = call("generateblock", [mine, [signed]])["hash"]
        depth = project(call, prev, txid, block)
        check(depth == 1, "first confirmation")
        stage = advance(stage, "confirm", 2, SATS, SATS, depth == 1)
        reject(advance, stage, "confirm", 2, SATS, SATS, True)
        stocks.append(balance(stage, SATS))
        call("generatetoaddress", [1, mine])
        check(project(call, prev, txid, block) == 2, "second confirmation")
        scores = compare(stocks)
        print("10F pre-reorg", json.dumps(dict(stocks=stocks, model=scores,
              recovered=True, stale_rejected=True, duplicate_rejected=True,
              journal_digest_mismatch_rejected=True, fee_excluded=True, depths=[1, 2])), flush=True)
        call("invalidateblock", [block])
        check(call("getblockchaininfo")["blocks"] == 100, "unexpected fork height")
        for _ in range(3):
            call("generateblock", [mine, []])
        check(call("getblockhash", [101]) != block and call("gettxout", old)["value"] == 50
              and call("gettxout", [txid, 0, False]) is None
              and project(call, prev, txid, block) is None, "stale confirmation retained")
        reject(advance, stage, "rollback", 3, SATS, SATS, True)
        print("10F alternate branch: predecessor restored, successor absent, metrics withdrawn")


if __name__ == "__main__":
    exercise(Path(sys.argv[1]).resolve(strict=True))
