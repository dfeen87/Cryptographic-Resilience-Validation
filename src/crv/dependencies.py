"""Public dependency evidence and conditional structural assessment interfaces."""
from ._dependency_foundations import (
    MAX_EVIDENCE_RECORDS as MAX_EVIDENCE_RECORDS,
    MAX_EVIDENCE_BYTES as MAX_EVIDENCE_BYTES,
    MAX_TIME as MAX_TIME,
    validate_architecture as validate_architecture,
    evaluate_evidence as evaluate_evidence,
    redacted_summary as redacted_summary,
)
from ._dependency_sdk import (
    DependencyEvidenceEngine as DependencyEvidenceEngine,
    EvidenceConditionedAssessment as EvidenceConditionedAssessment,
)

__all__ = ["validate_architecture", "evaluate_evidence", "redacted_summary",
           "DependencyEvidenceEngine", "EvidenceConditionedAssessment"]
