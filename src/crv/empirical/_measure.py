"""Joint point-in-time accounting without authorization or transaction inference."""

from collections import Counter, defaultdict
from dataclasses import dataclass, field
import json

from .._contract import Document, Input, canonical, read_document
from ..adapters.bitcoin_core import WalletObservation
from ..adapters.bitcoin_core._observation import MAX_MONEY
from ..api import SDK_VERSION
from ..exceptions import ValidationError
from ..exposure import CryptographicEvidence, ThreatModel
from ..exposure._evidence import THREAT_QUANTUM, json_digest
from ..exposure._inventory import _output
from ._eligibility import ChainContext, evaluate

_WALLET_LIMITS = (
    "partial_wallet_rpc", "non_atomic_observation", "disclosure_history_incomplete",
    "authorization_and_execution_unestablished", "wallet_availability_unestablished",
)


def _publication(route: dict, confirmations: int) -> str:
    visible = route["visibility"]
    if visible == "observed_tip_txid_inclusion":
        return "confirmed_tip_history"
    if visible == "output_script_public":
        return "confirmed_chain_material" if confirmations else "node_local_material"
    if visible in ("local_policy_key", "local_committed_script_key"):
        return "local_policy_only"
    if visible == "historical_publication_unverified":
        return "unanchored_history"
    return "not_established"


def _classify(row: dict, records: list[dict], context: ChainContext, threat: ThreatModel) -> dict:
    measured = _output(row, records, context.tip_hash, threat.profile)
    routes = measured["routes"]
    eligibility, temporal, created = evaluate(row, routes, measured["alternative_paths"], context)
    confirmed = row["confirmations"]
    qualified = []
    for route, status in zip(routes, temporal):
        publication = _publication(route, confirmed)
        public = publication in ("confirmed_tip_history", "confirmed_chain_material")
        exposed = bool(threat.profile == THREAT_QUANTUM and public and route["threshold"]
                       and route["public_key_count"] >= route["threshold"])
        route.update(publication=publication, conditional_crypto_exposure=exposed, observable_temporal_gate=status)
        qualified.append(exposed)
    if any(qualified):
        exposure = "conditional_exposed"
    elif routes and all(route["predicate"] == "unsupported" for route in routes):
        exposure = "unsupported_predicate"
    elif not routes or (threat.profile == THREAT_QUANTUM and any(
        route["publication"] in ("not_established", "node_local_material") for route in routes
    )):
        exposure = "unresolved_exposure"
    else:
        exposure = "exposure_not_established"
    order = ("confirmed_chain_material", "confirmed_tip_history", "node_local_material",
             "local_policy_only", "unanchored_history", "not_established")
    versions = {route["publication"] for route in routes}
    result = {**measured, "exposure": exposure, "eligibility": eligibility, "coinbase": row["coinbase"],
              "disclosure": next((label for label in order if label in versions), "not_established"),
              "eligible_exposed_route": any(exposed and status == "satisfied" for exposed, status in zip(qualified, temporal))}
    if created is not None:
        result["creation_height"] = created
    if "wallet_safe" in row:
        result.update(wallet_safe=row["wallet_safe"], wallet_solvable=row["wallet_solvable"])
    return result


class _Totals:
    """Add exactly one contribution per unique outpoint checked by the source."""

    def __init__(self):
        self.count = self.sats = 0
        self.joint_counts: Counter = Counter()
        self.joint_sats: Counter = Counter()
        self.dimensions = {name: [Counter(), Counter()] for name in (
            "script_family", "disclosure", "exposure", "eligibility", "coinbase_state",
        )}
        self.established = self.eligible = self.unknown_eligibility = 0

    def add(self, result: dict) -> None:
        value = result["value_sats"]
        joint = result["exposure"], result["eligibility"]
        self.count += 1
        self.sats += value
        if self.sats > MAX_MONEY:
            raise ValidationError("Observed aggregate exceeds the monetary domain")
        self.joint_counts[joint] += 1
        self.joint_sats[joint] += value
        for name, (counts, amounts) in self.dimensions.items():
            if name == "coinbase_state":
                label = ("ordinary" if not result["coinbase"] else
                         "maturity_pending" if result["eligibility"] == "coinbase_maturity_pending" else
                         "maturity_satisfied")
            else:
                label = result[name]
            counts[label] += 1
            amounts[label] += value
        if joint[0] == "conditional_exposed":
            self.established += value
            if result["eligible_exposed_route"]:
                self.eligible += value
            if joint[1] in ("eligibility_unresolved", "unsupported_predicate", "unconfirmed_dependency"):
                self.unknown_eligibility += value
            elif joint[1] == "known_temporal_conditions_satisfied" and not result["eligible_exposed_route"]:
                if any(route["conditional_crypto_exposure"] and route["observable_temporal_gate"] == "unresolved"
                       for route in result["routes"]):
                    self.unknown_eligibility += value

    def report(self, threat: ThreatModel) -> Document:
        dimensions = {
            name: [{"category": key, "outputs": counts[key], "sats": amounts[key]} for key in sorted(counts)]
            for name, (counts, amounts) in self.dimensions.items()
        }
        joint = [{"exposure": ex, "eligibility": el, "outputs": self.joint_counts[ex, el],
                  "sats": self.joint_sats[ex, el]} for ex, el in sorted(self.joint_counts)]
        assert sum(item["outputs"] for item in joint) == self.count and sum(item["sats"] for item in joint) == self.sats
        result = {"denominators": {"observed_outputs": self.count, "observed_sats": self.sats},
                  "distributions": dimensions, "joint": joint}
        if threat.profile == THREAT_QUANTUM:
            exposed_counts, _ = self.dimensions["exposure"]
            included = exposed_counts["conditional_exposed"]
            result["conditional"] = {
                "lower_sats": self.established, "upper_sats": self.sats,
                "unresolved_additional_sats": self.sats - self.established,
                "same_route_known_temporal_sats": self.eligible,
                "established_exposure_unknown_eligibility_sats": self.unknown_eligibility,
            }
            if self.count:
                result["conditional"]["output_weighted"] = {"numerator": included, "denominator": self.count}
            if self.sats:
                result["conditional"]["value_weighted"] = {"numerator": self.established, "denominator": self.sats}
        return result


def _check_evidence(digest: str, outputs: list[dict], evidence: CryptographicEvidence) -> dict:
    source = evidence.to_local_dict()
    if digest != source["observation_digest"]:
        raise ValidationError("Cryptographic evidence does not match the observed wallet snapshot")
    outpoints = {(row["txid"], row["vout"]) for row in outputs}
    grouped = defaultdict(list)
    for row in source["records"]:
        key = row["txid"], row["vout"]
        if key not in outpoints:
            raise ValidationError("Evidence references an unobserved wallet output")
        grouped[key].append(row)
    return grouped


@dataclass(frozen=True, init=False)
class WalletMeasurement:
    """Sensitive wallet results with an explicit local export and counts-only summary."""

    _local_json: str = field(repr=False)

    @classmethod
    def _create(cls, doc: Document) -> "WalletMeasurement":
        instance = object.__new__(cls)
        object.__setattr__(instance, "_local_json", canonical(doc))
        return instance

    def to_local_dict(self) -> Document:
        return json.loads(self._local_json)

    def to_local_json(self) -> str:
        return self._local_json

    def redacted_summary(self) -> Document:
        doc = self.to_local_dict()
        return {
            "profile": doc["profile"], "network": doc["context"]["network"], "threat_model": doc["threat_model"],
            "joint_counts": [{key: value for key, value in row.items() if key != "sats"} for row in doc["analysis"]["joint"]],
            "limitations": doc["limitations"],
        }


def _measure_wallet(source_digest: str, outputs: list[dict], evidence: CryptographicEvidence,
                    context: ChainContext, threat: ThreatModel, *, profile: str, time_source: str) -> WalletMeasurement:
    if type(threat) is not ThreatModel:
        raise ValidationError("An explicit Phase 8C threat model is required")
    grouped = _check_evidence(source_digest, outputs, evidence)
    rows = []
    totals = _Totals()
    for row in outputs:
        result = _classify(row, grouped.get((row["txid"], row["vout"]), []), context, threat)
        totals.add(result)
        rows.append(result)
    result = {"schema_version": "1.0.0", "contract": "empirical_exposure_report", "profile": profile,
              "sdk_version": SDK_VERSION, "context": context.to_dict(), "threat_model": threat.profile,
              "provenance": {"coverage": "partial_wallet_rpc", "observation_digest": source_digest,
                             "evidence_digest": evidence.content_digest, "median_time_source": time_source},
              "limitations": list(_WALLET_LIMITS), "analysis": totals.report(threat), "outputs": rows}
    result["content_digest"] = json_digest(result)
    return WalletMeasurement._create(read_document(result, "empirical_exposure_report"))


def assess_regtest_wallet(observation: WalletObservation, evidence: CryptographicEvidence, *,
                          median_time_past: int, threat_model: ThreatModel) -> WalletMeasurement:
    """Evaluate a controlled Phase 8C fixture with explicitly provided tip MTP."""
    if type(observation) is not WalletObservation or type(evidence) is not CryptographicEvidence:
        raise ValidationError("Expected Phase 8C Regtest observation and evidence")
    content = observation.to_dict()["content"]
    node = content["node"]
    context = ChainContext("regtest", node["height"], node["best_block_hash"], median_time_past, "modern")
    return _measure_wallet(observation.content_digest, content["outputs"], evidence, context, threat_model,
                           profile="controlled_regtest", time_source="caller_supplied_at_observed_tip")
