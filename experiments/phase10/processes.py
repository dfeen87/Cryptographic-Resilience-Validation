"""10E. Synthetic approval services confined to one disconnected Regtest trial."""
from contextlib import ExitStack
import hmac
import json
import multiprocessing
from pathlib import Path
import secrets
import sys

from contract import check
from regtest import BASE


def tag(key, kind, body):
    return hmac.digest(key, b"crv-10e/1/" + kind + b"/" + body, "sha256")


def request(i, challenge, now):
    return f"{i}|{challenge}|{now}|regtest|epoch1|proposal1".encode("ascii")


def worker(pipe, keys):
    try:
        while True:
            packet = pipe.recv_bytes(256)
            if not packet:
                return
            mac, body = packet[:32], packet[32:]
            identity = int(body.split(b"|")[0])
            key = keys[identity]
            if hmac.compare_digest(mac, tag(key, b"request", body)):
                reply = b"approve|" + body
                pipe.send_bytes(tag(key, b"reply", reply) + reply)
            else:
                pipe.send_bytes(b"denied")
    except EOFError:
        return
    finally:
        pipe.close()


def stop(proc, pipe):
    try:
        if proc.is_alive():
            pipe.send_bytes(b"")
            proc.join(3)
    finally:
        if proc.is_alive():
            proc.kill()
        proc.join(3)
        pipe.close()
        check(not proc.is_alive(), "worker cleanup")


def trial(groups, fault, proposal="proposal1"):
    ctx = multiprocessing.get_context("spawn")
    keys = [secrets.token_bytes(32) for _ in range(3)]
    challenge = secrets.token_hex(16) + ":" + proposal
    live = {}
    with ExitStack() as stack:
        for group in groups:
            parent, child = ctx.Pipe()
            proc = ctx.Process(target=worker, args=(child, {i: keys[i] for i in group}))
            proc.start()
            child.close()
            stack.callback(stop, proc, parent)
            if fault == "common" or (fault == "first" and 0 in group):
                proc.terminate()
                proc.join(5)
                check(not proc.is_alive(), "outage failed")
            else:
                for i in group:
                    live[i] = parent
        votes = set()
        for i, pipe in live.items():
            issued = 0 if fault == "stale" else 10
            msg = request(i, "old" if fault == "replay" else challenge, issued)
            mac = tag(keys[i], b"request", msg)
            if fault == "alter":
                msg += b"X"
            pipe.send_bytes(mac + msg)
            if fault == "queued" and i < 2:
                continue
            check(pipe.poll(5), "service timeout")
            data = pipe.recv_bytes(256)
            if fault == "lost" and i < 2:
                continue
            body = data[32:]
            if (body == b"approve|" + request(i, challenge, issued)
                    and 0 <= 10 - issued <= 2
                    and hmac.compare_digest(data[:32], tag(keys[i], b"reply", body))):
                votes.add(i)
        return len(votes)


def exercise(binary):
    with BASE["_node"](binary) as (_, _, call):
        info = call("getnetworkinfo")
        check(info["version"] == 300200 and not info["networkactive"]
              and call("getblockchaininfo")["blocks"] == 0, "wrong node")
        for name, groups, survivors in (("shared", [(0, 1, 2)], 0),
                                         ("separate", [(0,), (1,), (2,)], 2)):
            counts = {}
            for fault, expected in (("healthy", 3), ("first", survivors), ("common", 0),
                                    ("lost", 1), ("queued", int(name == "separate")),
                                    ("stale", 0), ("replay", 0),
                                    ("alter", 0), ("recovered", 3)):
                counts[fault] = trial(groups, fault)
                check(counts[fault] == expected, name + "/" + fault)
            print("10E", name, json.dumps(counts, sort_keys=True),
                  "quorum", sorted(k for k, v in counts.items() if v >= 2))


if __name__ == "__main__":
    exercise(Path(sys.argv[1]).resolve(strict=True))
