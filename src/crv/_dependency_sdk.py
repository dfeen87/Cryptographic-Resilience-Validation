"""Public evidence-conditioned structural assessment (local and non-custodial)."""
from dataclasses import dataclass, field
from hashlib import sha256
import json
from time import monotonic
from typing import Mapping

from ._contract import Document, Input, canonical, normalize, read_document
from .api import SDK_VERSION, ResilienceEngine
from ._dependency_foundations import evaluate_evidence, validate_architecture
from ._dependency_completion import MAX_SECONDS, assess_family, check_deadline, complete_models
from .exceptions import ValidationError
from ._structure import unique_rows, require_refs
from .exposure import ExposureInventory
from .empirical import WalletMeasurement
from ._dependency_exposure import bind_exposure


def _digest(value):
    return "sha256:" + sha256(canonical(value).encode("ascii")).hexdigest()


@dataclass(frozen=True, init=False)
class EvidenceConditionedAssessment:
    """Generated local receipt; serialization integrity does not authenticate claims."""

    _json: str = field(repr=False)

    @classmethod
    def _create(cls, document: Document) -> "EvidenceConditionedAssessment":
        checked = read_document(document, "evidence_conditioned_assessment")
        instance = object.__new__(cls)
        object.__setattr__(instance, "_json", canonical(checked))
        return instance

    def to_dict(self) -> Document:
        """Explicit local export containing sensitive model and selected asset metadata."""
        return json.loads(self._json)

    def to_json(self) -> str:
        """Deterministic local JSON, including caller-specified evaluation time."""
        return self._json

    def redacted_summary(self) -> Document:
        """Counts only, not graph, identities, cut values, outpoints or digests."""
        data = self.to_dict()
        counts = {}
        for row in data["evaluation"]["evaluations"]:
            status = row["verification_status"]
            counts[status] = counts.get(status, 0) + 1
        return {"schema_version": "1.0.0", "model_count": len(data["policy"]["models"]),
                "outcome_count": len(data["outcomes"]), "verification_counts": counts,
                "conflict_count": len(data["evaluation"]["conflicts"]),
                "unresolved_count": len(data["evaluation"]["unresolved_dependencies"]),
                "operational_assurance": "not_established"}


class DependencyEvidenceEngine:
    """Assess a finite declared completion family; never infer actual membership."""

    def assess(self, *, architecture: Input, evidence: Input, uncertainty: Input,
               as_of: int, content: Mapping[str, bytes] | None = None,
               exposure: ExposureInventory | None = None,
               outpoints: tuple[tuple[str, int], ...] = (),
               measurement: WalletMeasurement | None = None) -> EvidenceConditionedAssessment:
        deadline = monotonic() + MAX_SECONDS
        arch = validate_architecture(architecture)
        bundle = normalize(read_document(evidence, "dependency_evidence"))
        policy = normalize(read_document(uncertainty, "dependency_completion_policy"))
        evaluated = evaluate_evidence(arch, bundle, as_of=as_of, content=content)
        inv = evaluated["dependency_inventory"]
        # Continuity records are scoped declarations, not verified revocations or recovery.
        path_ids = {p["id"] for p in inv["governance"]["paths"]}
        root_ids = {r["id"] for r in inv["graph"]["roots"]}
        for row in unique_rows(policy.get("continuity", []), "id").values():
            require_refs([row["path_id"]], path_ids, "continuity path")
            if "root_id" in row:
                require_refs([row["root_id"]], root_ids, "continuity root")
            require_refs(row["evidence_ids"], arch["evidence_references"], "continuity evidence")
        bound_exposure, frozen = None, frozenset()
        if exposure is not None:
            bound_exposure, frozen = bind_exposure(inv, exposure, outpoints, measurement)
        elif outpoints or measurement is not None:
            raise ValidationError("Exposure source required for output/measurement binding")
        # Existing SDK verifies the pinned frozen engine and full structural contract.
        baseline = ResilienceEngine().assess_structure(inv)
        check_deadline(deadline)
        models = complete_models(inv, policy, frozen_components=frozen)
        outcomes = assess_family(inv, policy, models, deadline)
        report = {
            "schema_version": "1.0.0", "contract": "evidence_conditioned_assessment",
            "sdk_version": SDK_VERSION, "scope_id": inv["scope_id"], "as_of": as_of,
            "architecture_digest": _digest(arch), "evidence_digest": _digest(bundle),
            "policy_digest": _digest(policy), "baseline_input_digest": baseline.input_digest,
            "engine": baseline.to_dict()["engine"], "continuity_status": "not_established",
            "payload_digests": [{"id": name, "digest": "sha256:" + sha256(data).hexdigest()}
                                for name, data in sorted((content or {}).items())],
            "evaluation": {"declared_coverage": evaluated["declared_coverage"],
                           "projected_coverage": inv["dependency_coverage"],
                           "evaluations": evaluated["evaluations"], "conflicts": evaluated["conflicts"],
                           "unresolved_dependencies": evaluated["unresolved_dependencies"]},
            "policy": policy, "outcomes": outcomes,
            "operational_assurance": "not_established",
            "limitations": sorted(["actual_family_membership_unestablished", "fixed_declared_paths_only",
                                   "conditional_constraints_not_verified", "claim_truth_unestablished",
                                   "independence_unestablished", "unit_cost_monotone_failures",
                                   "no_operational_execution", "local_sensitive_receipt"]),
        }
        if bound_exposure is not None:
            report["exposure"] = bound_exposure
        report["receipt_digest"] = _digest(report)
        receipt = EvidenceConditionedAssessment._create(report)
        check_deadline(deadline)
        return receipt
