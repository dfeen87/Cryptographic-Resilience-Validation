"""Phase 8D.1 controlled evidence and incidence checks."""
from copy import deepcopy
from hashlib import sha256
import json
import unittest

from crv import ResilienceEngine, ResourceLimitError, ValidationError, schema
from crv.dependencies import evaluate_evidence, redacted_summary, validate_architecture


def architecture():
    return {"schema_version": "1.0.0", "contract": "authorization_architecture",
            "inventory": {"schema_version": "1.0.0", "contract": "dependency_inventory",
                          "scope_id": "test-scope", "assumption_ids": ["unit-cost"],
                          "graph": {"roots": [{"id": "a", "stratum": "infra"},
                                              {"id": "b", "stratum": "infra"}],
                                    "components": [{"id": "ca", "roots": ["a"]},
                                                   {"id": "cb", "roots": ["b"]}]},
                          "dependency_coverage": "declared_complete",
                          "governance": {"coverage": "declared_complete",
                                         "paths": [{"id": "gov", "targets": [["ca", "cb"]]}]},
                          "settlement": {"coverage": "declared_complete", "paths": []}},
            "root_categories": [{"root_id": r, "category": "infrastructure"} for r in ("a", "b")],
            "evidence_references": ["e1"], "unresolved_dependencies": []}


def evidence():
    return {"schema_version": "1.0.0", "contract": "dependency_evidence", "scope_id": "test-scope",
            "records": [{"id": "e1", "subject": {"kind": "incidence", "root_id": "a", "component_id": "ca"},
                         "claim": "present", "source_id": "local-doc", "acquisition_method": "documentation",
                         "origin": "declared", "observed_at": 1, "valid_until": 10,
                         "verification_method": "sha256-content",
                         "expected_sha256": sha256(b"fixture").hexdigest(),
                         "limitations": ["claim-not-verified"]}]}


class DependencyEvidenceTests(unittest.TestCase):
    def test_schema_and_content_check(self):
        for name in ("authorization_architecture", "dependency_evidence"):
            self.assertEqual(schema(name)["properties"]["contract"]["const"], name)
        result = evaluate_evidence(architecture(), evidence(), as_of=5, content={"e1": b"fixture"})
        row = result["evaluations"][0]
        self.assertEqual(row["verification_status"], "verification_passed")
        self.assertEqual(row["established_property"], "content_digest_agreement")
        for field in ("claim_status", "source_authentication", "independence_status"):
            self.assertEqual(row[field], "not_established")
        self.assertEqual(result["operational_assurance"], "not_established")
        self.assertEqual(result["dependency_inventory"]["dependency_coverage"], "declared_complete")

    def test_negative_and_missing_payload(self):
        for data, status in [({}, "not_established"), ({"e1": b"bad"}, "verification_failed")]:
            result = evaluate_evidence(architecture(), evidence(), as_of=5, content=data)
            self.assertEqual(result["evaluations"][0]["verification_status"], status)
        b = evidence()
        b["records"][0]["verification_method"] = "unsupported-attestation"
        self.assertEqual(evaluate_evidence(architecture(), b, as_of=5)["evaluations"][0]["verification_status"],
                         "unsupported")
        b["records"][0]["verified"] = True
        with self.assertRaises(ValidationError):
            evaluate_evidence(architecture(), b, as_of=5)

    def test_stale_and_conflict_downgrade(self):
        a, b = architecture(), evidence()
        result = evaluate_evidence(a, b, as_of=11)
        self.assertEqual(result["evaluations"][0]["freshness"], "stale")
        self.assertEqual(result["dependency_inventory"]["dependency_coverage"], "incomplete")
        other = deepcopy(b["records"][0])
        other.update(id="e2", claim="absent")
        a["evidence_references"].append("e2")
        b["records"].append(other)
        result = evaluate_evidence(a, b, as_of=5)
        self.assertEqual(result["conflicts"][0]["evidence_ids"], ["e1", "e2"])
        self.assertTrue(all(row["conflicting"] for row in result["evaluations"]))
        self.assertEqual(result["dependency_inventory"]["dependency_coverage"], "incomplete")
        self.assertEqual(a["inventory"]["dependency_coverage"], "declared_complete")

    def test_reference_and_scope_validation(self):
        for mutate in (
            lambda a,b: b.update(scope_id="wrong"),
            lambda a,b: a.update(evidence_references=[]),
            lambda a,b: b["records"].append(deepcopy(b["records"][0])),
            lambda a,b: b["records"][0]["subject"].update(component_id="unknown"),
            lambda a,b: a["root_categories"].pop(),
            lambda a,b: a["inventory"]["graph"]["components"][0]["roots"].append("missing"),
            lambda a,b: b["records"][0].update(valid_until=0),
        ):
            a,b=architecture(),evidence()
            mutate(a,b)
            with self.subTest(a=a,b=b), self.assertRaises(ValidationError):
                evaluate_evidence(a,b,as_of=5)

    def test_scoped_independence_is_not_established(self):
        b=evidence()
        b["records"][0].update(subject={"kind":"root_pair","root_id":"a","other_root_id":"b",
                                         "dimension":"infrastructure"},claim="independent")
        result=evaluate_evidence(architecture(),b,as_of=5,content={"e1":b"fixture"})
        self.assertEqual(result["evaluations"][0]["independence_status"],"not_established")

    def test_unresolved_and_redaction(self):
        a=architecture()
        a["unresolved_dependencies"]=[{"id":"gap","component_id":"ca","reason":"missing"}]
        with self.assertRaises(ValidationError):
            validate_architecture(a)
        a["inventory"]["dependency_coverage"]="incomplete"
        redacted=redacted_summary(a,evidence(),as_of=5,content={"e1":b"fixture"})
        self.assertEqual(redacted["unresolved_count"],1)
        for token in ("test-scope","local-doc","fixture","component_id","e1"):
            self.assertNotIn(token,json.dumps(redacted))
        with self.assertRaises(ResourceLimitError):
            evaluate_evidence(a,evidence(),as_of=5,content={"e1":b"x"*1048577})

    def test_incidence_and_existing_solver(self):
        a,b=architecture(),evidence()
        def cut(a):
            projection=evaluate_evidence(a,b,as_of=5)["dependency_inventory"]
            return ResilienceEngine().assess_structure(projection).to_dict()["structure"]["governance"]["cut"]
        self.assertEqual(cut(a)["upper"]["value"],2)
        a["inventory"]["graph"]["components"][1]["roots"].append("a")
        self.assertEqual(cut(a)["witness"],["a"])
        # Overlap is not a transitive equivalence: ca -- a -- cb -- b -- cc.
        a["inventory"]["graph"]["components"].append({"id":"cc","roots":["b"]})
        a["inventory"]["governance"]["paths"][0]["targets"]=[["ca","cb","cc"]]
        self.assertEqual(cut(a)["upper"]["value"],2)

    def test_deterministic_and_detached(self):
        a,b=architecture(),evidence()
        first=evaluate_evidence(a,b,as_of=5)
        a["root_categories"].reverse()
        a["inventory"]["graph"]["roots"].reverse()
        self.assertEqual(first,evaluate_evidence(a,b,as_of=5))
        first["dependency_inventory"]["graph"]["roots"].clear()
        self.assertEqual(len(a["inventory"]["graph"]["roots"]),2)


if __name__ == "__main__":
    unittest.main()
