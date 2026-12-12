"""Synthetic migration with a confirmation-dependent change in spending predicates."""

from crv import ResilienceEngine, SCHEMA_VERSION

MODEL = {
    "schema_version": SCHEMA_VERSION,
    "contract": "asset_migration",
    "scope_id": "synthetic-value-time",
    "assumption_ids": ["modeled-confirmation", "declared-incidence-only"],
    "dependency_coverage": "declared_complete",
    "route_coverage": "declared_complete",
    "asset_coverage": "declared_complete",
    "target_cut": 2,
    "graph": {
        "roots": [{"id": "root-a", "stratum": "math"}, {"id": "root-b", "stratum": "math"}],
        "components": [{"id": "rule-a", "roots": ["root-a"]}, {"id": "rule-b", "roots": ["root-b"]}],
    },
    "stages": [
        {"dwell_hours": 0, "governance_targets": [], "unresolved_sats": 0},
        {"dwell_hours": 3, "governance_targets": [], "unresolved_sats": 0},
        {"dwell_hours": 1, "governance_targets": [], "unresolved_sats": 0},
    ],
    "assets": [
        {"id": "legacy", "value_sats": 100, "governance_targets": [], "settlement_targets": [["rule-a"]]},
        {"id": "successor", "value_sats": 100, "governance_targets": [],
         "settlement_targets": [["rule-a", "rule-b"]], "predecessor_id": "legacy",
         "authorized_stage": 1, "confirmed_stage": 2},
    ],
}

TRAJECTORY = {"schema_version": SCHEMA_VERSION, "contract": "adversarial_trajectory",
              "mode": "static", "failure_budget": 0, "math_irreversible": True}

if __name__ == "__main__":
    result = ResilienceEngine().assess_migration(MODEL, TRAJECTORY).to_dict()["migration"]
    values = tuple(result[key]["value"] for key in ("J1", "J2", "J3"))
    assert values == (1, 3, 300)
    print("J1 =", values[0], "roots; J2 =", values[1], "hours; J3 =", values[2], "satoshi-hours")
