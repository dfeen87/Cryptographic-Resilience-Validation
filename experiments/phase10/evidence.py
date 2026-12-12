"""10B. Detached inventory verification, no network, persistent writes or signing."""
from dataclasses import dataclass
from hashlib import sha256
import re
from threading import Lock

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from crv._contract import _decode, canonical
from crv.dependencies import DependencyEvidenceEngine, MAX_TIME
from crv.exceptions import AssessmentError, ResourceLimitError

DOMAIN = b"CRV:inventory:Ed25519:1\x00"
FIELDS = {"version", "source", "epoch", "serial", "issued", "expires",
          "architecture", "records", "policy", "software"}


def digest(data):
    return sha256(data).hexdigest()


def encode(obj):
    return canonical(obj).encode("ascii")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def integer(x):
    return type(x) is int and 0 <= x <= MAX_TIME


@dataclass(frozen=True)
class Anchor:
    source: str
    epoch: int
    public: bytes
    scope: str
    model: str  # hash of canonical [architecture, policy]
    start: int
    end: int
    enabled: bool = True


class Window:
    """One serialized, externally provisioned anchor and prior watermark per stream."""
    def __init__(self, anchor, serial, clock):
        require(integer(serial) and integer(clock), "checkpoint")
        self.anchor, self.serial, self.clock = anchor, serial, clock
        self.lock = Lock()

    def verify(self, raw, signature, now, *, payloads, software, observed_edges):
        with self.lock:
            result = dict(authentication="unknown", consistency="unknown",
                          truth="unknown", independence="unknown", membership="unknown",
                          hardware="unsupported", E="unknown")
            try:
                self._verify(result, raw, signature, now, payloads, software, observed_edges)
            except ResourceLimitError:
                result["reason"] = "resource_limit"
            except (InvalidSignature, AssessmentError, ValueError, TypeError, KeyError,
                    AttributeError, OverflowError, RecursionError) as exc:
                result.update(E="violated", reason=type(exc).__name__)
            return result

    def _verify(self, out, raw, signature, now, payloads, software, observed_edges):
        a = self.anchor
        require(type(raw) is bytes and len(raw) <= 1048576, "size")
        require(type(signature) is bytes and len(signature) == 64, "signature")
        require(a.enabled is True and integer(a.epoch) and integer(a.start)
                and integer(a.end) and integer(now) and a.start <= now <= a.end
                and now >= self.clock, "anchor or clock")
        Ed25519PublicKey.from_public_bytes(a.public).verify(signature, DOMAIN + raw)
        row = _decode(raw)
        require(type(row) is dict and row.keys() == FIELDS and raw == encode(row), "canonical")
        arch, bundle, policy = row["architecture"], row["records"], row["policy"]
        require(row["version"] == "1.0.0" and row["source"] == a.source
                and integer(row["epoch"]) and row["epoch"] == a.epoch
                and arch["inventory"]["scope_id"] == a.scope
                and digest(encode([arch, policy])) == a.model, "identity")
        out.update(authentication="satisfied", record_sha256=digest(raw), model=a.model)
        i, e, n = row["issued"], row["expires"], row["serial"]
        require(all(map(integer, (i, e, n))) and a.start <= i <= now <= e <= a.end
                and e - i <= 300 and n > self.serial, "expired or replay")
        # Commit both watermarks after authenticated stream admission. The
        # claims can still fail appraisal, but the envelope cannot be replayed.
        self.serial, self.clock = n, now
        receipt = DependencyEvidenceEngine().assess(
            architecture=arch, evidence=bundle, uncertainty=policy,
            as_of=now, content=payloads).to_dict()
        out["receipt"] = receipt
        ev = receipt["evaluation"]
        require(bundle["records"] and all(
            r["source_id"] == a.source and r["observed_at"] <= i
            and now - r["observed_at"] <= 300 for r in bundle["records"]), "source or age")
        require(not ev["conflicts"] and all(
            not r["model_discrepancy"] and r["freshness"] == "within_declared_window"
            and r["verification_status"] == "verification_passed"
            for r in ev["evaluations"]), "record failure")
        manifest = row["software"]
        require(type(manifest) is dict and 0 < len(manifest) <= 128 and all(
            re.fullmatch(r"[a-zA-Z0-9._-]{1,96}", k) and re.fullmatch("[0-9a-f]{64}", v)
            for k, v in manifest.items()), "software manifest")
        if software is None or observed_edges is None:
            out["reason"] = "missing_observer"
            return
        require(type(software) is dict and software.keys() == manifest.keys()
                and all(type(v) is bytes for v in software.values())
                and sum(map(len, software.values())) <= 1048576
                and all(digest(v) == manifest[k] for k, v in software.items()), "provenance")
        components = arch["inventory"]["graph"]["components"]
        edges = {(r, c["id"]) for c in components for r in c["roots"]}
        require(type(observed_edges) is frozenset and observed_edges == edges and edges,
                "omission or conflicting incidence")
        if (ev["projected_coverage"] != "declared_complete"
                or any(arch["inventory"][k]["coverage"] != "declared_complete"
                       for k in ("governance", "settlement"))):
            out["reason"] = "incomplete"
            return
        out["consistency"] = "satisfied"
