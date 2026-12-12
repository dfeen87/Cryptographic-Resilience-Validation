"""Stable, read-only public SDK interfaces."""

from dataclasses import dataclass
from hashlib import sha256
from importlib.metadata import version
import json
from math import inf
from typing import Protocol

from appendix_bcd_validation_engine import Verdict, compute_self_sha256, kleene_and

from . import _migration, _structure
from ._contract import Document, Input, SCHEMA_VERSION, canonical, normalize, read_document
from .exceptions import AssessmentError, ComputationError, ValidationError

SDK_VERSION = version("cryptographic-resilience-validation")
_ENGINE_COMMIT = "27be36c85e197b404ad38891461cc07306869d08"
_ENGINE_SHA256 = "97e9908c71db5d3e314f36c2ea69d25e73730bfa050770c7d03db47bbe5bc1af"
_CLAIMS = ("structural", "availability", "quorum", "hardware", "uncertainty", "temporal", "recovery", "exposure")
_UNKNOWN = Verdict.UNKNOWN_OR_NOT_ESTABLISHED.value


class AssessmentSource(Protocol):
    """Read-only projection into a wallet-independent dependency inventory."""

    def dependency_inventory(self) -> Document:
        """Return a dependency_inventory contract, including any known gaps."""
        ...


def _invalid_result() -> None:
    raise ValidationError("Assessment result fields are inconsistent")


def _check_cut(cut: dict) -> None:
    kind = cut["kind"]
    completeness = cut.get("completeness")
    bounds = {"lower", "upper"}
    witness = {"witness", "witness_type"}
    present = cut.keys()
    if kind == "unknown":
        if present & (bounds | witness) or completeness != "unresolved" or cut.get("reason") not in {
            "coverage_incomplete", "out_of_scope",
        }:
            _invalid_result()
        return
    if not bounds <= present:
        _invalid_result()
    lo, hi = cut["lower"], cut["upper"]
    if kind == "infinite":
        if (lo != _structure.infinite() or hi != _structure.infinite() or present & witness
                or cut.get("reason") not in {"empty_target_family", "unreachable_targets"}
                or completeness != "complete"):
            _invalid_result()
        return
    if (lo["kind"] != "finite" or hi["kind"] != "finite"
            or "value" not in lo or "value" not in hi or "reason" in cut
            or not witness <= present or len(cut["witness"]) != hi["value"]):
        _invalid_result()
    if kind == "exact":
        if lo != hi or cut["witness_type"] != "minimum_cardinality" or completeness != "complete":
            _invalid_result()
    elif (lo["value"] >= hi["value"] or cut["witness_type"] != "feasible_upper_bound"
          or completeness != "search_budget_reached"):
        _invalid_result()


def _bound_value(bound: dict) -> int | float:
    return inf if bound["kind"] == "infinite" else bound["value"]


def _check_disjunction(cut: dict, alternatives: list[dict]) -> None:
    # Independently budgeted queries need compatible intervals, even with different witnesses.
    if cut["kind"] == "unknown":
        return
    lower = min((_bound_value(item["lower"]) for item in alternatives), default=inf)
    upper = min((_bound_value(item["upper"]) for item in alternatives), default=inf)
    if _bound_value(cut["upper"]) < lower or _bound_value(cut["lower"]) > upper:
        _invalid_result()


def _check_result(document: dict) -> None:
    mandatory = {"declared_model_only", "operational_evidence_unverified",
                 "availability_unevaluated", "physical_independence_unestablished"}
    if mandatory.difference(document["limitations"]):
        _invalid_result()
    evidence = _structure.unique_rows(document["evidence"], "claim")
    combined = kleene_and(Verdict(evidence.get(claim, {}).get("supplied_status", _UNKNOWN)) for claim in _CLAIMS)
    if combined.value != document["supplied_evidence_conjunction"]:
        _invalid_result()
    if document["assessment_type"] == "structural_resilience":
        if "structure" not in document or "migration" in document:
            _invalid_result()
        if document["engine"]["profile"] != "crv-structural-1":
            _invalid_result()
        structure = document["structure"]
        cut = structure["composite"]
        all_cuts = [cut]
        scope_unknown = False
        for name in ("governance", "settlement"):
            boundary = structure[name]
            all_cuts.extend([boundary["cut"], boundary["declared_cut"]])
            paths = _structure.unique_rows(boundary["paths"], "id")
            all_cuts.extend(row["cut"] for row in paths.values())
            if boundary["coverage"] == "out_of_scope":
                if paths or boundary["cut"] != _structure.unknown("out_of_scope") or boundary["cut"] != boundary["declared_cut"]:
                    _invalid_result()
            elif any(row["cut"]["kind"] == "unknown" for row in paths.values()) or boundary["declared_cut"]["kind"] == "unknown":
                _invalid_result()
            if boundary["cut"]["kind"] == "unknown":
                scope_unknown = True
            elif boundary["coverage"] != "declared_complete" or boundary["cut"] != boundary["declared_cut"]:
                _invalid_result()
        if scope_unknown != (cut["kind"] == "unknown"):
            _invalid_result()
        if "uncertainty" in structure:
            bracket = structure["uncertainty"]
            all_cuts.extend([bracket["known"], bracket["augmented"]])
            if any(bracket[field]["kind"] == "unknown" for field in ("known", "augmented")):
                _invalid_result()
            if scope_unknown:
                if bracket["status"] != "unknown" or {"lower", "upper", "single_root_excluded"} & bracket.keys():
                    _invalid_result()
            elif (bracket["status"] != "bounded"
                  or bracket.get("lower") != bracket["augmented"].get("lower")
                  or bracket.get("upper") != bracket["known"].get("upper")
                  or "single_root_excluded" not in bracket or bracket["known"] != cut):
                _invalid_result()
        for item in all_cuts:
            _check_cut(item)
        for name in ("governance", "settlement"):
            boundary = structure[name]
            _check_disjunction(boundary["declared_cut"], [row["cut"] for row in boundary["paths"]])
        _check_disjunction(cut, [structure[name]["cut"] for name in ("governance", "settlement")])
        if "uncertainty" in structure and not scope_unknown:
            if _bound_value(bracket["lower"]) > _bound_value(bracket["upper"]):
                _invalid_result()
        expected = ("unresolved" if scope_unknown else
                    "bounded" if any(item["kind"] == "bounded" for item in all_cuts) else "complete")
    else:
        if "migration" not in document or "structure" in document:
            _invalid_result()
        if document["engine"]["profile"] != "crv-migration-1":
            _invalid_result()
        if {"fixed_schedule_only", "financial_loss_unevaluated"}.difference(document["limitations"]):
            _invalid_result()
        data = document["migration"]
        horizon = len(data["unresolved_sats_by_stage"])
        if len(data["dwell_hours_by_stage"]) != horizon or not any(data["dwell_hours_by_stage"]):
            _invalid_result()
        unknown_count = 0
        for name, unit in _migration.METRICS.items():
            metric = data[name]
            kind = metric["kind"]
            if (metric["unit"] != unit or (kind == "exact") != ("value" in metric)
                    or (kind == "unknown") == ("witness" in metric)
                    or (kind == "infinite" and name != "J1")
                    or ("witness" in metric and len(metric["witness"]) != horizon)):
                _invalid_result()
            if kind == "exact" and name in ("J1", "J2"):
                maximum = 8 if name == "J1" else sum(data["dwell_hours_by_stage"])
                if metric["value"] > maximum:
                    _invalid_result()
            unknown_count += kind == "unknown"
        if unknown_count not in (0, 3):
            _invalid_result()
        if not unknown_count and (not data["admissible_state_count"] or any(data["unresolved_sats_by_stage"])):
            _invalid_result()
        expected = "unresolved" if unknown_count else "complete"
    if expected != document["completeness"]:
        _invalid_result()


@dataclass(frozen=True, init=False)
class AssessmentResult:
    """An immutable, validated receipt. Deserialization checks consistency only."""

    _json: str

    def __init__(self, value: Input):
        document = read_document(value, "assessment_result")
        _check_result(document)
        object.__setattr__(self, "_json", canonical(document))

    @property
    def input_digest(self) -> str:
        return str(self.to_dict()["input_digest"])

    def to_dict(self) -> Document:
        """Return a detached JSON object."""
        return json.loads(self._json)

    def to_json(self) -> str:
        """Return deterministic JSON with no runtime or elapsed-time metadata."""
        return self._json

    @classmethod
    def from_json(cls, value: str | bytes) -> "AssessmentResult":
        """Parse a receipt without vouching for its origin, freshness or inputs."""
        return cls(value)


class ResilienceEngine:
    """Evaluate declared finite models locally using schema version 1.0.0."""

    def assess_structure(self, specification: Input) -> AssessmentResult:
        """Measure per-path, boundary and composite residual cuts."""
        return self._assess(specification, "dependency_inventory")

    def assess_migration(self, specification: Input, trajectory: Input) -> AssessmentResult:
        """Measure J1, J2 and J3 across an explicitly declared fixed schedule."""
        adversary = normalize(read_document(trajectory, "adversarial_trajectory"))
        return self._assess(specification, "asset_migration", adversary)

    def _assess(self, specification: Input, contract: str, trajectory=None) -> AssessmentResult:
        document = normalize(read_document(specification, contract))
        claims = _structure.unique_rows(document.get("evidence", []), "claim")
        evidence = []
        for claim, row in sorted(claims.items()):
            summary = {"claim": claim, "supplied_status": row["status"], "verified_status": _UNKNOWN}
            if "observation_id" in row:
                summary["observation_id"] = row["observation_id"]
            evidence.append(summary)
        supplied = kleene_and(Verdict(claims.get(claim, {}).get("status", _UNKNOWN)) for claim in _CLAIMS)
        if compute_self_sha256() != _ENGINE_SHA256:
            raise ComputationError("Installed research engine differs from the pinned source identity")
        structural = contract == "dependency_inventory"
        try:
            if structural:
                model, completeness, limits = _structure.assess(document)
            else:
                model, completeness, limits = _migration.assess(document, trajectory)
        except AssessmentError:
            raise
        except Exception:
            raise ComputationError("Assessment computation did not produce a usable result") from None
        digest_inputs = {"specification": document, "trajectory": trajectory}
        return AssessmentResult({
            "schema_version": SCHEMA_VERSION,
            "contract": "assessment_result",
            "assessment_type": "structural_resilience" if structural else "migration_exposure",
            "scope_id": document["scope_id"], "assumption_ids": document["assumption_ids"],
            "input_digest": "sha256:" + sha256(canonical(digest_inputs).encode("ascii")).hexdigest(),
            "sdk_version": SDK_VERSION,
            "engine": {"profile": "crv-structural-1" if structural else "crv-migration-1",
                       "source_commit": _ENGINE_COMMIT, "source_sha256": _ENGINE_SHA256},
            "evidence_classification": "modeled", "evidence": evidence,
            "evidence_conjunction": _UNKNOWN, "supplied_evidence_conjunction": supplied.value,
            "completeness": completeness,
            "limitations": sorted({"declared_model_only", "operational_evidence_unverified", *limits}),
            ("structure" if structural else "migration"): model,
        })
