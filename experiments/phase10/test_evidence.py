from copy import deepcopy
from dataclasses import replace
from runpy import run_path
import unittest

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from contract import ROOT
from evidence import Anchor, Window, DOMAIN, digest, encode

fixtures = run_path(str(ROOT / "examples/dependency_evidence.py"))
OBSERVED = frozenset({("domain-a", "signer-a"), ("domain-b", "signer-b"),
                      ("settlement-root", "direct")})


class Inventory(unittest.TestCase):
    def setUp(self):
        self.key = Ed25519PrivateKey.generate()
        self.software = {"agent": b"fixture-v1", "library": b"fixture-dependency"}
        self.prepare(fixtures["base"]())

    def prepare(self, data):
        arch, records, policy, self.payloads = data
        self.row = dict(version="1.0.0", source="fixture", epoch=2, serial=1,
                        issued=1, expires=10, architecture=arch, records=records, policy=policy,
                        software={k: digest(v) for k, v in self.software.items()})
        self.a = Anchor("fixture", 2, self.key.public_key().public_bytes_raw(),
                        "synthetic-architecture", digest(encode([arch, policy])), 0, 500)
        self.w = Window(self.a, 0, 0)

    def submit(self, now=5, edges=OBSERVED, window=None, raw=None, signature=None):
        data = encode(self.row) if raw is None else raw
        return (window or self.w).verify(data, self.key.sign(DOMAIN + data)
                                         if signature is None else signature, now,
                                         payloads=self.payloads, software=self.software,
                                         observed_edges=edges)

    def test_architectures(self):
        for name, data, expected in fixtures["cases"]():
            with self.subTest(name=name):
                self.prepare(data)
                edges = OBSERVED
                if name.startswith("shared-"):
                    shared = data[0]["inventory"]["graph"]["roots"][-1]["id"]
                    edges |= {(shared, "signer-a"), (shared, "signer-b")}
                if name.startswith("stronger"):
                    edges |= {("domain-c", "signer-c")}
                result = self.submit(edges=edges)
                self.assertEqual(result["authentication"], "satisfied")
                self.assertEqual(result["E"], "unknown")
                self.assertEqual(result["consistency"], "unknown" if name.startswith("incomplete")
                                 else "satisfied")
                report = result["receipt"]
                for outcome in report["outcomes"]:
                    bounds = fixtures["exact_interval"](outcome)
                    self.assertEqual(bounds, expected if outcome["id"] == "governance" else (1, 1))
                    self.assertTrue(all(c["reference_check"] == "matched_exact"
                                        for c in outcome["cuts"]))

    def test_authentication(self):
        other = Ed25519PrivateKey.generate().public_key().public_bytes_raw()
        for change in (dict(public=other), dict(enabled=False), dict(scope="wrong"),
                       dict(epoch=1), dict(source="other"), dict(end=4), dict(model="bad")):
            self.assertEqual(self.submit(window=Window(replace(self.a, **change), 0, 0))["E"],
                             "violated")
        raw = encode(self.row)
        sig = self.key.sign(DOMAIN + raw)
        self.assertEqual(self.submit(raw=raw + b" ", signature=sig)["E"], "violated")
        for malformed in (raw + b" ", b'{"epoch":2,' + raw[1:], b"[]", b"x"*1048577):
            self.assertEqual(self.submit(raw=malformed)["E"], "violated")
        self.row["architecture"]["inventory"]["graph"]["components"][0]["id"] = "new"
        self.assertEqual(self.submit()["E"], "violated")

    def test_time(self):
        for now in (0, 11, True, -1):
            self.assertEqual(self.submit(now, window=Window(self.a, 0, 0))["E"], "violated")
        self.assertEqual(self.submit(1)["consistency"], "satisfied")
        self.assertEqual(self.submit()["E"], "violated")
        self.row["serial"] = 2
        self.assertEqual(self.submit(10)["consistency"], "satisfied")
        self.row["serial"] = 3
        self.assertEqual(self.submit(9)["E"], "violated")
        self.row["expires"] = 400
        self.assertEqual(self.submit(10)["E"], "violated")

    def test_watermarks_change_only_after_authenticated_admission(self):
        self.assertEqual(self.submit(10, signature=bytes(64))["E"], "violated")
        self.assertEqual((self.w.serial, self.w.clock), (0, 0))
        self.assertEqual(self.submit(11)["E"], "violated")
        self.assertEqual((self.w.serial, self.w.clock), (0, 0))
        self.assertEqual(self.submit(5, edges=frozenset())["E"], "violated")
        self.assertEqual((self.w.serial, self.w.clock), (1, 5))
        self.assertEqual(self.submit(10)["E"], "violated")
        self.assertEqual((self.w.serial, self.w.clock), (1, 5))
        self.row["serial"] = 2
        self.assertEqual(self.submit(6)["consistency"], "satisfied")

    def test_false_inventory(self):
        # Two observers repeating the same omission pass agreement despite a hidden host.
        first = self.submit()
        self.assertEqual(first["consistency"], "satisfied")
        self.assertEqual(first["truth"], "unknown")
        self.row["serial"] = 2
        second = self.submit(edges=OBSERVED | {("host", "signer-a"), ("host", "signer-b")})
        self.assertEqual((second["authentication"], second["E"]), ("satisfied", "violated"))
        self.assertEqual(self.submit(window=Window(self.a, 0, 0), edges=None)["E"], "unknown")

    def test_conflict(self):
        a, b, p, c = fixtures["base"]()
        r = deepcopy(b["records"][0])
        r.update(id="contrary", claim="absent")
        b["records"].append(r)
        a["evidence_references"].append("contrary")
        c["contrary"] = c["synthetic-evidence"]
        self.prepare((a, b, p, c))
        result = self.submit()
        self.assertTrue(result["receipt"]["evaluation"]["conflicts"])
        self.assertEqual(result["E"], "violated")

    def test_provenance(self):
        for change in ("missing", "altered", "payload", "stale", "unsupported"):
            self.prepare(fixtures["base"]())
            if change == "payload":
                self.payloads["synthetic-evidence"] = b"changed"
            elif change == "stale":
                self.row["records"]["records"][0]["valid_until"] = 4
            elif change == "unsupported":
                self.row["records"]["records"][0]["verification_method"] = "attestation"
            elif change == "missing":
                del self.row["software"]["library"]
            else:
                self.row["software"]["library"] = "a" * 64
            self.assertEqual(self.submit()["E"], "violated")
