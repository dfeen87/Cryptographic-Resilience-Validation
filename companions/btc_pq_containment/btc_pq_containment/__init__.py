"""Standalone zero-dependency Python 3.12 companion verification package.

Applies Theorems 1, 2, 4, 8 and Proposition M7 from:
    Don Michael Feeney Jr., "Containment After Classical Signature Failure:
    Exact Boundaries for Placement, Renewal, Maintenance and Reactive Defense"
    (Preprint, December 14, 2026)

to late-2026 Bitcoin post-quantum proposals (BIP-360 P2MR, SHRINCS, BIP-361).

All outputs are conditional finite-world witnesses under granted failure Q,
not probabilities, quantum-resistance proofs, or deployment assurances.
"""

from .core import (
    CONDITIONAL_DISCLAIMER,
    CONDITIONAL_WITNESS_TAGS,
    ExposureResult,
    JointCostResult,
    ProbeSpec,
    Route,
    RoutePair,
    TokenSpec,
    WorldSpec,
    canonical_json_dumps,
    evaluate_exposure,
    fraction_to_dict,
    rho,
    verify_exposure_conservation,
)

__all__ = [
    "CONDITIONAL_DISCLAIMER",
    "CONDITIONAL_WITNESS_TAGS",
    "ExposureResult",
    "JointCostResult",
    "ProbeSpec",
    "Route",
    "RoutePair",
    "TokenSpec",
    "WorldSpec",
    "canonical_json_dumps",
    "evaluate_exposure",
    "fraction_to_dict",
    "rho",
    "verify_exposure_conservation",
]
