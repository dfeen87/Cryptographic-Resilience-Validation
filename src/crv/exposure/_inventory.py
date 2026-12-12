"""Separate committed evidence, route interpretations and observed asset totals."""

from collections import defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
import json

from ..adapters.bitcoin_core import WalletObservation
from ..adapters.bitcoin_core._client import _family
from ..adapters.bitcoin_core._observation import MAX_MONEY
from ..api import SDK_VERSION
from .._contract import Document, Input, canonical, read_document
from ..exceptions import ValidationError
from ._bitcoin import Policy, digest, family, hash160, historical_key, lift_x, policy, sec1, tapleaf, verify_tip_inclusion
from ._evidence import CryptographicEvidence, EXPOSURE_SCHEMA_VERSION, THREAT_QUANTUM, ThreatModel, json_digest

_CLASSES = ("conditional_exposed", "unresolved_exposure", "unsupported_predicate", "exposure_not_established")
_LIMITATIONS = ["observed_inventory_only", "non_atomic_source", "disclosure_history_incomplete",
                "physical_independence_unestablished", "point_in_time_only"]


def _ref(record: dict, status: str) -> dict:
    return {"id": record["id"], "kind": record["kind"], "status": status}


def _route(location: str, parsed: Policy | None, requirements: list[str], ids: list[str],
           *, public: int = 0, keys: int = 0, visibility: str = "not_established") -> dict:
    result = {
        "route": location, "predicate": parsed.name if parsed else "unsupported",
        "signature": parsed.signature if parsed else "unresolved", "threshold": parsed.threshold if parsed else 0,
        "valid_key_count": keys, "public_key_count": public, "visibility": visibility,
        "requirements": sorted(set([*requirements, *(["secp256k1_dlp"] if parsed else [])])),
        "evidence_ids": sorted(set(ids)),
    }
    if parsed and parsed.locktime is not None:
        result["locktime"] = parsed.locktime
    return result


def _known_route(parsed: Policy | None, location: str, requirements: list[str], ids: list[str],
                 separate: list[dict], tip: str, refs: list[dict]) -> dict:
    if not parsed:
        if separate:
            raise ValidationError("Key evidence has no supported hash commitment in this route")
        return _route(location, None, requirements, ids)
    if parsed.key_hash is None:
        if separate:
            raise ValidationError("This route does not accept separate hash-preimage evidence")
        public = len(parsed.keys) if location == "output" else 0
        return _route(location, parsed, requirements, ids, public=public, keys=len(parsed.keys),
                      visibility="output_script_public" if public else "local_committed_script_key")

    statuses = set()
    historical_ids = set()
    for row in separate:
        raw = bytes.fromhex(row["data"])
        if row["kind"] == "local_key":
            key = raw
            status = "local_commitment_match"
        else:
            key, txid = historical_key(raw, row["input_index"])
            marker = (txid, row["input_index"])
            if marker in historical_ids:
                raise ValidationError("Duplicate historical transaction input evidence")
            historical_ids.add(marker)
            status = "historical_publication_unverified"
            if "tip_proof" in row:
                verify_tip_inclusion(txid, row["tip_proof"], tip)
                status = "observed_tip_txid_inclusion"
        if not sec1(key) or (parsed.compressed and len(key) != 33) or hash160(key) != parsed.key_hash:
            raise ValidationError("Public-key evidence does not match the output's supported key commitment")
        statuses.add(status)
        refs.append(_ref(row, status))
        ids.append(row["id"])
    public = "observed_tip_txid_inclusion" in statuses
    visibility = ("observed_tip_txid_inclusion" if public else
                  "local_policy_key" if "local_commitment_match" in statuses else
                  "historical_publication_unverified" if statuses else "not_established")
    return _route(location, parsed, [*requirements, "hash160"], ids,
                  keys=int(bool(statuses)), public=int(public), visibility=visibility)


def _interpret(raw: bytes, records: list[dict], tip: str, refs: list[dict]) -> tuple[list[dict], list[str]]:
    by_kind = {row["kind"]: row for row in records if row["kind"] not in ("taproot_leaf", "historical_transaction")}
    ids = [by_kind["output_script"]["id"]]
    location = "output"
    requirements = []
    name = family(raw)
    remaining = set(by_kind) - {"output_script"}
    separate = [row for row in records if row["kind"] in ("local_key", "historical_transaction")]
    leaves = [row for row in records if row["kind"] == "taproot_leaf"]
    if name == "p2tr":
        if remaining or separate:
            raise ValidationError("Non-Taproot evidence was attached to a Taproot output")
        key = raw[2:]
        parsed = Policy("single_signature", 1, "schnorr", (key,)) if lift_x(key) else None
        routes = [_route("taproot_key", parsed, [], ids, public=int(parsed is not None),
                         keys=int(parsed is not None), visibility="output_script_public" if parsed else "not_established")]
        seen = set()
        for leaf in leaves:
            script = bytes.fromhex(leaf["data"])
            version, identity = tapleaf(key, script, bytes.fromhex(leaf["control"]))
            if identity in seen:
                raise ValidationError("Duplicate Taproot leaf in exposure evidence")
            seen.add(identity)
            predicate = policy(script, tapscript=True) if version == 0xC0 else None
            routes.append(_route("taproot_leaf", predicate, ["taproot_tagged_hash"],
                                 [*ids, leaf["id"]], keys=len(predicate.keys) if predicate else 0,
                                 visibility="local_committed_script_key" if predicate else "not_established"))
            refs.append(_ref(leaf, "commitment_verified"))
        return routes, ["alternative_paths_unresolved"]
    if leaves:
        raise ValidationError("Taproot control block evidence requires a Taproot output")

    if name == "p2sh":
        requirements.append("hash160")
        record = by_kind.get("redeem_script")
        if not record:
            if remaining or separate:
                raise ValidationError("Nested evidence requires the committed P2SH redeem script")
            return [], ["committed_script_unavailable", "alternative_paths_unresolved"]
        redeem = bytes.fromhex(record["data"])
        if hash160(redeem) != raw[2:22]:
            raise ValidationError("Redeem script does not match the observed P2SH commitment")
        refs.append(_ref(record, "commitment_verified"))
        remaining.remove("redeem_script")
        ids.append(record["id"])
        raw, location = redeem, "redeem"
    witness = family(raw) == "p2wsh"
    if witness:
        requirements.append("sha256")
        record = by_kind.get("witness_script")
        if not record:
            if remaining or separate:
                raise ValidationError("Nested evidence requires the committed P2WSH witness script")
            return [], ["committed_script_unavailable", "alternative_paths_unresolved"]
        script = bytes.fromhex(record["data"])
        if sha256(script).digest() != raw[2:]:
            raise ValidationError("Witness script does not match the observed P2WSH commitment")
        refs.append(_ref(record, "commitment_verified"))
        remaining.remove("witness_script")
        ids.append(record["id"])
        raw, location = script, "witness"
    if remaining - {"local_key"}:
        raise ValidationError("Supplied script evidence is inapplicable to the observed output")
    parsed = policy(raw, witness=witness)
    route = _known_route(parsed, location, requirements, ids, separate, tip, refs)
    return [route], [] if parsed else ["alternative_paths_unresolved"]


def _exposure(routes: list[dict], threat: str) -> str:
    usable = [route for route in routes if route["predicate"] != "unsupported"]
    if not usable:
        return "unsupported_predicate" if routes else "unresolved_exposure"
    if threat != THREAT_QUANTUM:
        return "exposure_not_established"
    if any(route["public_key_count"] >= route["threshold"] and "locktime" not in route for route in usable):
        return "conditional_exposed"
    if any(route["visibility"] in ("local_policy_key", "local_committed_script_key",
                                  "historical_publication_unverified") and "locktime" not in route for route in usable):
        return "exposure_not_established"
    return "unresolved_exposure"


def _output(observed: dict, records: list[dict], tip: str, threat: str) -> dict:
    script_ref = next((row for row in records if row["kind"] == "output_script"), None)
    family_name = observed["script_family"]
    refs, routes = [], []
    limitations = ["historical_coverage_incomplete"]
    if script_ref is None:
        if records:
            raise ValidationError("Evidence requires the output script matching the observation fingerprint")
        limitations.extend(["output_script_unavailable", "alternative_paths_unresolved"])
    else:
        raw = bytes.fromhex(script_ref["data"])
        if digest(raw) != observed["script_digest"] or _family(raw) != family_name:
            raise ValidationError("Output script does not match the observed fingerprint or family")
        family_name = family(raw)
        refs.append(_ref(script_ref, "observed_fingerprint"))
        routes, additional = _interpret(raw, records, tip, refs)
        limitations.extend(additional)
        if any(route["predicate"] == "unsupported" for route in routes):
            limitations.append("predicate_unsupported")
        if any("locktime" in route for route in routes):
            limitations.append("timelock_not_evaluated")
    result = {key: observed[key] for key in ("txid", "vout", "value_sats", "confirmations", "state")}
    return {
        **result, "script_family": family_name,
        "alternative_paths": "unresolved" if "alternative_paths_unresolved" in limitations else "supported_template",
        "routes": routes, "history": "incomplete",
        "exposure": _exposure(routes, threat), "evidence_refs": sorted(refs, key=lambda row: row["id"]),
        "limitations": sorted(set(limitations)),
    }


def _aggregate(outputs: list[dict], threat: str) -> dict:
    def measure(rows) -> dict:
        count, sats = 0, 0
        for row in rows:
            count += 1
            sats += row["value_sats"]
        return {"outputs": count, "sats": sats}

    total = sum(row["value_sats"] for row in outputs)
    buckets = {key: measure(row for row in outputs if row["exposure"] == key) for key in _CLASSES}
    attributes = {
        signature: measure(row for row in outputs if any(route["signature"] == signature for route in row["routes"]))
        for signature in ("ecdsa", "schnorr")
    }
    attributes["public_key_material"] = measure(
        row for row in outputs if any(route["public_key_count"] for route in row["routes"])
    )
    exposed = buckets["conditional_exposed"]["sats"]
    aggregate = {"observed_sats": total, "observed_count": len(outputs), "unresolved_observed_sats": total - exposed,
                 "exposure_classes": buckets, "overlapping_attributes": attributes}
    if threat == THREAT_QUANTUM:
        aggregate["conditional_bounds"] = {"lower_sats": exposed, "upper_sats": total}
        if total:
            aggregate["conditional_share"] = {
                "lower_numerator_sats": exposed, "upper_numerator_sats": total,
                "denominator_observed_sats": total,
            }
    return aggregate


@dataclass(frozen=True, init=False)
class ExposureInventory:
    """An immutable, sensitive point-in-time asset inventory and redacted views."""

    _json: str = field(repr=False)

    def __init__(self, value: Input):
        document = read_document(value, "utxo_exposure_inventory")
        content = {key: item for key, item in document.items() if key != "content_digest"}
        if json_digest(content) != document["content_digest"] or document["limitations"] != _LIMITATIONS:
            raise ValidationError("Exposure receipt digest or limitations did not match")
        model = ThreatModel(document["threat_model"])
        if document["threat_model_digest"] != json_digest(model.to_dict()):
            raise ValidationError("Exposure receipt threat model identity did not match")
        outpoints, evidence_ids = [], set()
        for row in document["outputs"]:
            outpoints.append((row["txid"], row["vout"]))
            refs = {item["id"] for item in row["evidence_refs"]}
            if len(refs) != len(row["evidence_refs"]) or evidence_ids.intersection(refs):
                raise ValidationError("Exposure receipt contains duplicate evidence identifiers")
            evidence_ids.update(refs)
            if row["exposure"] != _exposure(row["routes"], model.profile):
                raise ValidationError("Exposure receipt classification did not match its routes")
            for route in row["routes"]:
                signature = route["signature"] != "unresolved"
                if (route["threshold"] > 0) != signature or (route["predicate"] != "unsupported") != signature:
                    raise ValidationError("Exposure receipt contains inconsistent route semantics")
                if (route["public_key_count"] > route["valid_key_count"] or set(route["evidence_ids"]) - refs
                        or signature != ("secp256k1_dlp" in route["requirements"])
                        or ("locktime" in route) != (route["predicate"] == "timelocked_single_signature")
                        or (bool(route["public_key_count"]) != (
                            route["visibility"] in ("output_script_public", "observed_tip_txid_inclusion")
                        ))):
                    raise ValidationError("Exposure receipt contains inconsistent key or assumption fields")
        if sorted(set(outpoints)) != outpoints:
            raise ValidationError("Exposure receipt outpoints must be sorted and unique")
        aggregate = _aggregate(document["outputs"], model.profile)
        if document["aggregate"] != aggregate or aggregate["observed_sats"] > MAX_MONEY:
            raise ValidationError("Exposure receipt asset totals do not reconcile")
        object.__setattr__(self, "_json", canonical(document))

    @classmethod
    def from_json(cls, value: str | bytes) -> "ExposureInventory":
        return cls(value)

    def to_json(self) -> str:
        return self._json

    def to_dict(self) -> Document:
        return json.loads(self._json)

    def redacted_summary(self) -> Document:
        """Return mutually exclusive counts with all financial and identity fields omitted."""
        data = self.to_dict()
        return {
            "network": data["network"], "threat_model": data["threat_model"],
            "inventory_coverage": data["inventory_coverage"],
            "outputs_by_exposure": {key: row["outputs"] for key, row in data["aggregate"]["exposure_classes"].items()},
            "limitations": list(_LIMITATIONS),
        }


class ExposureEngine:
    """Analyze a bounded observed UTXO set under one explicit threat profile."""

    def assess_utxos(self, observation: WalletObservation, *, threat_model: ThreatModel,
                     evidence: CryptographicEvidence | None = None) -> ExposureInventory:
        if type(observation) is not WalletObservation or type(threat_model) is not ThreatModel:
            raise ValidationError("Exposure analysis requires a wallet observation and an explicit threat model")
        if evidence is None:
            evidence = CryptographicEvidence({"schema_version": EXPOSURE_SCHEMA_VERSION,
                "contract": "cryptographic_evidence", "network": "regtest",
                "observation_digest": observation.content_digest, "records": []})
        if type(evidence) is not CryptographicEvidence:
            raise ValidationError("Expected validated cryptographic evidence")
        era = evidence.to_local_dict()
        if era["observation_digest"] != observation.content_digest:
            raise ValidationError("Cryptographic evidence does not match the wallet observation identity")
        content = observation.to_dict()["content"]
        grouped = defaultdict(list)
        expected = {(row["txid"], row["vout"]) for row in content["outputs"]}
        for row in era["records"]:
            outpoint = row["txid"], row["vout"]
            if outpoint not in expected:
                raise ValidationError("Cryptographic evidence references an unobserved outpoint")
            grouped[outpoint].append(row)
        outputs = [_output(row, grouped[row["txid"], row["vout"]], content["node"]["best_block_hash"], threat_model.profile)
                   for row in content["outputs"]]
        result = {
            "schema_version": EXPOSURE_SCHEMA_VERSION, "contract": "utxo_exposure_inventory", "network": "regtest",
            "status": "conditional", "inventory_coverage": "partial_wallet_rpc",
            "source_observation_digest": observation.content_digest, "evidence_digest": evidence.content_digest,
            "threat_model": threat_model.profile, "threat_model_digest": json_digest(threat_model.to_dict()),
            "sdk_version": SDK_VERSION, "outputs": outputs, "aggregate": _aggregate(outputs, threat_model.profile),
            "limitations": list(_LIMITATIONS),
        }
        return ExposureInventory({**result, "content_digest": json_digest(result)})
