"""Phase 8D.2: independent references, uncertainty and explicit wallet binding."""
from copy import deepcopy
from hashlib import sha256
import json
import unittest
from pathlib import Path
from runpy import run_path

from crv import ValidationError, schema
from crv.dependencies import DependencyEvidenceEngine
from crv.exposure import CryptographicEvidence, ExposureEngine, ThreatModel, project_exposure
from crv.empirical import assess_regtest_wallet
from test_dependencies import architecture, evidence

ENGINE = DependencyEvidenceEngine()
SOURCE = run_path(str(Path(__file__).resolve().parents[2] / "examples/utxo_exposure.py"))


def edge(root, component):
    return {"root_id": root, "component_id": component}


def policy():
    return {"schema_version": "1.0.0", "contract": "dependency_completion_policy",
            "scope_id": "test-scope", "family_id": "explicit-models", "assumption_id": "unit-cost",
            "adversarial_budget": 1, "new_roots": [{"id": "shared", "stratum": "infra", "admissible": True}],
            "required_incidence": [], "forbidden_incidence": [],
            "models": [{"id": "separate", "additional_roots": [], "additional_incidence": []},
                       {"id": "common", "additional_roots": ["shared"],
                        "additional_incidence": [edge("shared", "ca"), edge("shared", "cb")]}],
            "outcomes": []}


def assess(a=None, b=None, p=None, **kw):
    return ENGINE.assess(architecture=architecture() if a is None else a,
                         evidence=evidence() if b is None else b,
                         uncertainty=policy() if p is None else p, as_of=5, **kw)


def outcome(report, name):
    return next(row for row in report["outcomes"] if row["id"] == name)


def interval(report, name="governance"):
    return outcome(report, name)["conditional_interval"]


class CompletionTests(unittest.TestCase):
    def test_exact_family_and_receipt(self):
        receipt = assess(content={"e1": b"fixture"})
        report = receipt.to_dict()
        result = interval(report)
        self.assertEqual((result["kind"], result["lower"]["value"], result["upper"]["value"]),
                         ("exact_extrema", 1, 2))
        self.assertEqual(result["budget_status"], "mixed_or_unresolved")
        cuts = {row["model_id"]: row for row in outcome(report, "governance")["cuts"]}
        self.assertEqual(cuts["common"]["cut"]["witness"], ["shared"])
        self.assertTrue(all(r["reference_check"] == "matched_exact" for r in cuts.values()))
        self.assertEqual(interval(report, "settlement")["lower"], {"kind": "infinite"})
        self.assertEqual(report["operational_assurance"], "not_established")
        digest = report.pop("receipt_digest")
        self.assertEqual(digest, "sha256:" + sha256(json.dumps(report, sort_keys=True,
                         ensure_ascii=True, separators=(",", ":")).encode("ascii")).hexdigest())
        self.assertEqual(schema("evidence_conditioned_assessment")["properties"]["contract"]["const"],
                         "evidence_conditioned_assessment")
        self.assertNotIn("test-scope", json.dumps(receipt.redacted_summary()))

    def test_determinism_and_explicit_conflict(self):
        a, b, p = architecture(), evidence(), policy()
        first = assess(a,b,p).to_json()
        p["models"].reverse()
        a["root_categories"].reverse()
        self.assertEqual(first, assess(a,b,p).to_json())
        other = deepcopy(b["records"][0])
        other.update(id="e2", claim="absent")
        a["evidence_references"].append("e2")
        b["records"].append(other)
        report = assess(a,b,p).to_dict()
        self.assertEqual(report["evaluation"]["projected_coverage"], "incomplete")
        self.assertEqual(outcome(report,"governance")["coverage"], "declared_complete")
        self.assertEqual(interval(report)["lower"]["value"], 1)
        self.assertIn("actual_family_membership_unestablished", report["limitations"])

    def test_invalid_families_and_constraints(self):
        def duplicate(p):
            row = deepcopy(p["models"][0])
            row["id"] = "duplicate"
            p["models"].append(row)
        for change in (
            lambda p: p.update(models=[]),
            lambda p: p.update(scope_id="wrong"),
            duplicate,
            lambda p: p["models"][0]["additional_incidence"].append(edge("a","ca")),
            lambda p: p["models"][0]["additional_incidence"].append(edge("shared","ca")),
            lambda p: p["required_incidence"].append(edge("shared","ca")),
            lambda p: p["forbidden_incidence"].append(edge("a","ca")),
            lambda p: p.update(required_incidence=[edge("b","ca")], forbidden_incidence=[edge("b","ca")]),
            lambda p: p["models"][1]["additional_incidence"].append(edge("shared","missing")),
        ):
            p = policy()
            change(p)
            with self.subTest(p=p), self.assertRaises(ValidationError):
                assess(p=p)

    def test_allowed_roots_prior_and_reduction(self):
        a,p = architecture(),policy()
        a["inventory"]["prior_failures"] = ["a"]
        a["inventory"]["allowed_roots"] = ["b"]
        p["new_roots"][0]["admissible"] = False
        report = assess(a,p=p).to_dict()
        self.assertEqual(interval(report)["lower"]["value"],1)
        self.assertEqual(interval(report)["upper"]["value"],1)
        a,p=architecture(),policy()
        for root in a["inventory"]["graph"]["roots"]:
            root["stratum"]="math"
        a["inventory"]["graph"]["reductions"]=[{"source":"a","target":"b","assumption_id":"unit-cost"}]
        report=assess(a,p=p).to_dict()
        self.assertEqual(interval(report)["upper"]["value"],1)

    def test_recovery_and_settlement_separation(self):
        a,p=architecture(),policy()
        a["inventory"]["governance"]["paths"].append({"id":"recover","targets":[["ca"]]})
        a["inventory"]["settlement"]["paths"]=[{"id":"direct","targets":[["cb"]]}]
        p["outcomes"]=[{"id":"recovery-event","kind":"recovery","path_ids":["recover"],"assumption_id":"unit-cost"},
                       {"id":"same-adverse","kind":"composite","path_ids":["gov","direct"],"assumption_id":"unit-cost"}]
        p["continuity"]=[{"id":"revocation","kind":"credential_revocation","path_id":"recover",
                           "root_id":"a","status":"unresolved","evidence_ids":["e1"]}]
        report=assess(a,p=p).to_dict()
        self.assertEqual(interval(report,"recovery-event")["upper"]["value"],1)
        self.assertEqual(interval(report,"settlement")["upper"]["value"],1)
        self.assertEqual(interval(report,"same-adverse")["upper"]["value"],1)
        self.assertEqual(report["continuity_status"],"not_established")
        p["outcomes"][0]["path_ids"]=["direct"]
        with self.assertRaises(ValidationError):
            assess(a,p=p)

    def test_bounded_cuts_and_infinite(self):
        a,p=architecture(),policy()
        roots=[f"r{i:02}" for i in range(24)]
        components=[f"c{i:02}" for i in range(24)]
        a["inventory"]["graph"]={"roots":[{"id":r,"stratum":"infra"} for r in roots],
                                   "components":[{"id":c,"roots":[r]} for r,c in zip(roots,components)]}
        a["root_categories"]=[{"root_id":r,"category":"infrastructure"} for r in roots]
        a["inventory"]["governance"]["paths"][0]["targets"]=[components]
        a["evidence_references"]=[]
        b=evidence()
        b["records"]=[]
        p["new_roots"]=[]
        p["models"]=[p["models"][0]]
        report=assess(a,b,p).to_dict()
        result=interval(report)
        self.assertEqual(result["kind"],"bounded_extrema")
        self.assertEqual((result["lower"]["value"],result["upper"]["value"]),(3,24))
        self.assertEqual(outcome(report,"governance")["cuts"][0]["reference_check"],"not_run_root_limit")
        a["inventory"]["allowed_roots"]=[]
        self.assertEqual(interval(assess(a,b,p).to_dict())["upper"],{"kind":"infinite"})
        a["inventory"]["settlement"]["coverage"]="out_of_scope"
        self.assertEqual(interval(assess(a,b,p).to_dict(),"settlement")["kind"],"unknown")

    def test_wallet_binding_preserves_observed_predicate_and_eligibility(self):
        key=SOURCE["KEY"]
        obs, raw=SOURCE["make_observation"]([(b"\x21"+key+b"\xac",123,"p2pk")])
        crypto=CryptographicEvidence(raw)
        threat=ThreatModel("hypothetical_secp256k1_dlp_break")
        exposure=ExposureEngine().assess_utxos(obs,threat_model=threat,evidence=crypto)
        measurement=assess_regtest_wallet(obs,crypto,median_time_past=1000,threat_model=threat)
        point=("0"*63+"1",0)
        projected=project_exposure(exposure,outpoints=(point,)).dependency_inventory()
        a,b,p=architecture(),evidence(),policy()
        a["inventory"]["assumption_ids"].extend(projected["assumption_ids"])
        a["inventory"]["graph"]["roots"].extend(projected["graph"]["roots"])
        a["inventory"]["graph"]["components"].extend(projected["graph"]["components"])
        a["inventory"]["dependency_coverage"]="incomplete"
        a["inventory"]["settlement"]=projected["settlement"]
        a["root_categories"].append({"root_id":"secp256k1-dlp","category":"mathematical"})
        receipt=assess(a,b,p,exposure=exposure,outpoints=(point,),measurement=measurement)
        report=receipt.to_dict()
        self.assertEqual((interval(report)["lower"]["value"],interval(report)["upper"]["value"]),(1,2))
        self.assertEqual(interval(report,"settlement")["upper"]["value"],1)
        self.assertEqual(report["exposure"]["phase8c_outputs"][0]["value_sats"],123)
        self.assertEqual(report["exposure"]["phase8c1_outputs"][0]["eligibility"],
                         measurement.to_local_dict()["outputs"][0]["eligibility"])
        self.assertEqual(report["exposure"]["bindings"][0]["txid"],point[0])
        self.assertNotIn(point[0],json.dumps(receipt.redacted_summary()))
        component=projected["graph"]["components"][0]["id"]
        p["models"][1]["additional_incidence"].append(edge("shared",component))
        with self.assertRaises(ValidationError):
            assess(a,b,p,exposure=exposure,outpoints=(point,),measurement=measurement)


if __name__ == "__main__":
    unittest.main()
