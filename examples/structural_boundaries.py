"""Three synthetic authorization models. Run with an installed SDK."""

from copy import deepcopy

from crv import ResilienceEngine, SCHEMA_VERSION

INDEPENDENT = {
    "schema_version": SCHEMA_VERSION,
    "contract": "dependency_inventory",
    "scope_id": "synthetic-authorization",
    "assumption_ids": ["declared-incidence-only"],
    "dependency_coverage": "declared_complete",
    "graph": {
        "roots": [
            {"id": "domain-a", "stratum": "infra"},
            {"id": "domain-b", "stratum": "infra"},
        ],
        "components": [
            {"id": "control-a", "roots": ["domain-a"]},
            {"id": "control-b", "roots": ["domain-b"]},
        ],
    },
    "governance": {"coverage": "declared_complete",
                   "paths": [{"id": "modeled-authorization", "targets": [["control-a", "control-b"]]}]},
    "settlement": {"coverage": "out_of_scope", "paths": []},
}


def independent() -> dict:
    """Two distinct initiating roots are necessary in the declared model."""
    return deepcopy(INDEPENDENT)


def common_mode() -> dict:
    """One shared root reaches both otherwise separate controls."""
    spec = independent()
    spec["graph"]["roots"].append({"id": "shared-host", "stratum": "infra"})
    for component in spec["graph"]["components"]:
        component["roots"].append("shared-host")
    return spec


def dual_boundary() -> dict:
    """A separate direct route remains at one despite a governance cut of two."""
    spec = independent()
    spec["settlement"] = {"coverage": "declared_complete",
                          "paths": [{"id": "legacy-settlement", "targets": [["control-a"]]}]}
    return spec


if __name__ == "__main__":
    engine = ResilienceEngine()
    for example, governance, composite in (
        (independent, 2, None), (common_mode, 1, None), (dual_boundary, 2, 1),
    ):
        result = engine.assess_structure(example()).to_dict()["structure"]
        assert result["governance"]["cut"]["upper"]["value"] == governance
        if composite is None:
            assert result["composite"]["kind"] == "unknown"
        else:
            assert result["composite"]["upper"]["value"] == composite
        print(example.__name__, "governance", governance, "composite", result["composite"]["kind"], composite)
