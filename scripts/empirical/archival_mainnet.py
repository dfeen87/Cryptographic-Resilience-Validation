"""Explicit, bounded acquisition and aggregate-only replay of the registered census."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import time
import urllib.error
import urllib.request

from crv.empirical import ARCHIVAL_TIP_HASH, analyze_archival_prefix

BLOCKSTREAM = "https://blockstream.info/api"
MEMPOOL = "https://mempool.space/api"
_MAX_LINE = 8193
_DEADLINE_SECONDS = 210


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise RuntimeError("Redirects are outside the registered archival acquisition plan")


def _fetch(opener, host, route, bound, deadline):
    req = urllib.request.Request(host + route, headers={"User-Agent": "CRV-registered-height100-census/1.0"})
    for attempt in range(3):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Archival HTTP acquisition deadline exceeded")
        try:
            with opener.open(req, timeout=min(8, remaining)) as response:
                data = response.read(bound + 1)
            if len(data) > bound or time.monotonic() >= deadline:
                raise ValueError("Archival response exceeded the registered size or time bound")
            return data
        except urllib.error.HTTPError as exc:
            exc.close()
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                raise RuntimeError(f"Archival source returned HTTP {exc.code}") from None
        except (TimeoutError, urllib.error.URLError):
            if attempt == 2:
                raise RuntimeError("Archival HTTPS request did not complete") from None
        time.sleep(0.7 * (attempt + 1))
    raise AssertionError("Acquisition retry loop exited unexpectedly")


def _online():
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect())
    deadline = time.monotonic() + _DEADLINE_SECONDS
    for host in (BLOCKSTREAM, MEMPOOL):
        anchor = _fetch(opener, host, "/block-height/100", 65, deadline).decode("ascii").strip()
        if anchor != ARCHIVAL_TIP_HASH:
            raise ValueError("Independent explorer did not match the registered mainnet anchor")
    previous = ARCHIVAL_TIP_HASH
    descending = []
    for _ in range(100, 0, -1):
        block = _fetch(opener, BLOCKSTREAM, "/block/" + previous + "/raw", 4096, deadline)
        if len(block) < 81 or sha256(sha256(block[:80]).digest()).digest()[::-1].hex() != previous:
            raise ValueError("Archival source returned an unexpected block")
        descending.append(block)
        previous = block[4:36][::-1].hex()
        time.sleep(0.20)
    return list(reversed(descending))


def _local(path):
    with path.open("rb") as stream:
        for _ in range(101):
            line = stream.readline(_MAX_LINE + 1)
            if not line:
                return
            if len(line) > _MAX_LINE or not re.fullmatch(rb"(?:[0-9a-f]{2})+\n", line):
                raise ValueError("Invalid bounded archival hex record")
            yield bytes.fromhex(line[:-1].decode("ascii"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--acquire-registered-prefix", action="store_true",
                        help="explicitly contact the two registered public HTTPS sources")
    source.add_argument("--replay", type=Path, help="local per-block hex, heights 1–100, newline delimited")
    parser.add_argument("--local-blocks", type=Path, help="optional local-only replay export for validated acquisition")
    parser.add_argument("--acquired-on", help="original UTC acquisition date for replay")
    args = parser.parse_args()
    if args.acquire_registered_prefix and args.acquired_on or args.replay and (not args.acquired_on or args.local_blocks):
        parser.error("Replay requires --acquired-on, and --local-blocks is only for online acquisition")
    if args.acquire_registered_prefix:
        day = datetime.now(timezone.utc).date().isoformat()
        blocks = _online()
        summary = analyze_archival_prefix(blocks, acquired_on=day, acquisition="public_https_two_anchor_checks")
        if args.local_blocks:
            with args.local_blocks.open("xb") as f:
                for block in blocks:
                    f.write(block.hex().encode("ascii") + b"\n")
    else:
        summary = analyze_archival_prefix(_local(args.replay), acquired_on=args.acquired_on)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
