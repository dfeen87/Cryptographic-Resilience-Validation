"""Phase 8D.3 controlled synthetic architectures; no live infrastructure discovery."""
import json
from hashlib import sha256

from crv.dependencies import DependencyEvidenceEngine

ASSUMPTION = "unit-cost-common-outcome"
ENGINE = DependencyEvidenceEngine()


def root(name, stratum):
    return {"id": name, "stratum": stratum}


def edge(root_id, component_id):
    return {"root_id": root_id, "component_id": component_id}


def base():
    inv = {"schema_version": "1.0.0", "contract": "dependency_inventory",
           "scope_id": "synthetic-architecture", "assumption_ids": [ASSUMPTION],
           "graph": {"roots": [root("domain-a", "infra"), root("domain-b", "infra"),
                              root("settlement-root", "math")],
                     "components": [{"id": "signer-a", "roots": ["domain-a"]},
                                    {"id": "signer-b", "roots": ["domain-b"]},
                                    {"id": "direct", "roots": ["settlement-root"]}]},
           "dependency_coverage": "declared_complete",
           "governance": {"coverage": "declared_complete",
                          "paths": [{"id": "authorize", "targets": [["signer-a", "signer-b"]]}]},
           "settlement": {"coverage": "declared_complete",
                          "paths": [{"id": "settle", "targets": [["direct"]]}]}}
    arch = {"schema_version": "1.0.0", "contract": "authorization_architecture",
            "inventory": inv,
            "root_categories": [{"root_id": r["id"], "category": "mathematical" if r["stratum"] == "math"
                                 else "infrastructure"} for r in inv["graph"]["roots"]],
            "evidence_references": ["synthetic-evidence"], "unresolved_dependencies": []}
    payload = b"synthetic architecture fixture; not an independent attestation"
    bundle = {"schema_version": "1.0.0", "contract": "dependency_evidence",
              "scope_id": inv["scope_id"],
              "records": [{"id": "synthetic-evidence", "subject": {"kind": "incidence", "root_id": "domain-a",
                            "component_id": "signer-a"}, "claim": "present", "source_id": "fixture",
                            "acquisition_method": "documentation", "origin": "declared",
                            "observed_at": 0, "valid_until": 10, "verification_method": "sha256-content",
                            "expected_sha256": sha256(payload).hexdigest(), "limitations": ["synthetic-only"]}]}
    policy = {"schema_version": "1.0.0", "contract": "dependency_completion_policy",
              "scope_id": inv["scope_id"], "family_id": "fixed-declarations", "assumption_id": ASSUMPTION,
              "adversarial_budget": 1, "new_roots": [], "required_incidence": [], "forbidden_incidence": [],
              "models": [{"id": "base", "additional_roots": [], "additional_incidence": []}],
              "outcomes": [{"id": "common-outcome", "kind": "composite",
                            "path_ids": ["authorize", "settle"], "assumption_id": ASSUMPTION}]}
    return arch, bundle, policy, {"synthetic-evidence": payload}


def shared(arch, name, stratum, category):
    inv = arch["inventory"]
    inv["graph"]["roots"].append(root(name, stratum))
    arch["root_categories"].append({"root_id": name, "category": category})
    for component in inv["graph"]["components"]:
        if component["id"] in ("signer-a", "signer-b"):
            component["roots"].append(name)


def cases():
    yield "independent-domains", base(), (2, 2)
    for name, dependency, stratum, category in (
        ("shared-host", "host", "infra", "infrastructure"),
        ("shared-implementation", "library", "impl", "implementation"),
        ("shared-administrator", "administrator", "auth", "governance"),
        ("shared-recovery", "recovery-authority", "auth", "custody"),
        ("shared-mathematical", "secp256k1-dlp", "math", "mathematical"),
    ):
        a,b,p,c = base()
        shared(a, dependency, stratum, category)
        if name == "shared-recovery":
            for r in a["root_categories"]:
                if r["root_id"] in ("domain-a", "domain-b"):
                    r["category"] = "custody"
            p["continuity"] = [{"id": "recovery", "kind": "recovery_authority", "path_id": "authorize",
                               "root_id": dependency, "status": "declared", "evidence_ids": []}]
        yield name, (a,b,p,c), (1, 1)
    a,b,p,c = base()
    a["inventory"]["dependency_coverage"] = "incomplete"
    a["unresolved_dependencies"] = [{"id": "unknown-host", "component_id": "signer-b", "reason": "missing"}]
    p["new_roots"] = [{"id": "possible-host", "stratum": "infra", "admissible": True}]
    p["models"].append({"id": "common", "additional_roots": ["possible-host"],
                        "additional_incidence": [edge("possible-host","signer-a"), edge("possible-host","signer-b")]})
    yield "incomplete-inventory", (a,b,p,c), (1, 2)
    a,b,p,c = base()
    a["inventory"]["graph"]["roots"].append(root("domain-c", "auth"))
    a["root_categories"].append({"root_id": "domain-c", "category": "governance"})
    a["inventory"]["graph"]["components"].append({"id":"signer-c","roots":["domain-c"]})
    a["inventory"]["governance"]["paths"][0]["targets"][0].append("signer-c")
    yield "stronger-governance-unchanged-settlement", (a,b,p,c), (3, 3)


def result_for(report, name):
    return next(row for row in report["outcomes"] if row["id"] == name)


def exact_interval(outcome):
    interval = outcome["conditional_interval"]
    assert interval["kind"] == "exact_extrema"
    return interval["lower"]["value"], interval["upper"]["value"]


def run():
    reports = []
    for name, (arch, evidence, policy, content), expected in cases():
        receipt = ENGINE.assess(architecture=arch, evidence=evidence, uncertainty=policy,
                                as_of=5, content=content)
        report = receipt.to_dict()
        governance = result_for(report, "governance")
        settlement = result_for(report, "settlement")
        composite = result_for(report, "common-outcome")
        assert exact_interval(governance) == expected, name
        assert exact_interval(settlement) == exact_interval(composite) == (1, 1), name
        assert all(cut["reference_check"] == "matched_exact" for o in report["outcomes"] for cut in o["cuts"]), name
        if name.startswith("shared-"):
            root_name = {"shared-host":"host", "shared-implementation":"library",
                         "shared-administrator":"administrator", "shared-recovery":"recovery-authority",
                         "shared-mathematical":"secp256k1-dlp"}[name]
            assert governance["cuts"][0]["cut"]["witness"] == [root_name], name
        assert report["operational_assurance"] == "not_established"
        assert all(r["claim_status"] == "not_established" for r in report["evaluation"]["evaluations"])
        assert report["evaluation"]["evaluations"][0]["verification_status"] == "verification_passed"
        reports.append({"architecture_id": name, "synthetic": True, "architecture": arch,
                        "evidence": evidence, "assessment": report})
    # Paired comparison on an unchanged direct settlement path.
    first, last = reports[0]["assessment"], reports[-1]["assessment"]
    assert result_for(first, "settlement")["cuts"] == result_for(last, "settlement")["cuts"]
    return {"profile": "phase8d3-controlled-architectures-v1", "case_count": len(reports),
            "limitations": ["synthetic_only", "actual_family_membership_unestablished", "no_operational_assurance"],
            "cases": reports}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, separators=(",", ":"), ensure_ascii=True))
