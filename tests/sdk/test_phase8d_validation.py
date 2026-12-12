"""Phase 8D.3 reproducibility, fail-closed limits and privacy controls."""
from copy import deepcopy
import json
from pathlib import Path
from runpy import run_path
import unittest
from unittest.mock import patch

from crv import ResourceLimitError, ValidationError
from crv.dependencies import DependencyEvidenceEngine
from test_dependency_completion import policy, assess
from test_dependencies import architecture, evidence

EX = run_path(str(Path(__file__).resolve().parents[2] / "examples/dependency_evidence.py"))


class Phase8DValidationTests(unittest.TestCase):
    def test_eight_computed_architectures_replay(self):
        a,b = EX["run"](), EX["run"]()
        self.assertEqual(a,b)
        self.assertEqual(a["case_count"],8)
        self.assertEqual(len({r["architecture_id"] for r in a["cases"]}),8)

    def test_explicit_family_size_and_depth(self):
        p=policy()
        p["models"]=[{"id":f"model-{i}","additional_roots":[],"additional_incidence":[]} for i in range(17)]
        with self.assertRaises(ValidationError):
            assess(p=p)
        a=architecture()
        value=[]
        for _ in range(30):
            value=[value]
        a["extra"]=value
        with self.assertRaises(ResourceLimitError):
            assess(a=a)

    def test_duration_fails_without_partial_receipt(self):
        with patch("crv._dependency_sdk.MAX_SECONDS", -1):
            with self.assertRaises(ResourceLimitError):
                assess()

    def test_payload_limits_and_no_implicit_access(self):
        with self.assertRaises(ValidationError):
            assess(content={"e1":"file:///private/fixture"})
        with self.assertRaises(ResourceLimitError):
            assess(content={"e1":b"x"*1048577})
        with self.assertRaises(ValidationError):
            assess(content={"unknown":b"fixture"})

    def test_redaction_and_detachment(self):
        r=assess(content={"e1":b"fixture"})
        doc=r.to_dict()
        summary=json.dumps(r.redacted_summary())
        for token in ("test-scope","local-doc","shared","fixture","receipt_digest","witness","scope_id","sha256"):
            self.assertNotIn(token,summary)
        self.assertNotIn("fixture",repr(r))
        doc["policy"]["models"].clear()
        self.assertEqual(len(r.to_dict()["policy"]["models"]),2)

    def test_missing_evidence_and_unverified_recovery(self):
        a,b,p=architecture(),evidence(),policy()
        p["continuity"]=[{"id":"replaced","kind":"credential_revocation","path_id":"gov",
                          "status":"unresolved","evidence_ids":["e1"]}]
        r=assess(a,b,p).to_dict()
        self.assertEqual(r["continuity_status"],"not_established")
        self.assertEqual(r["evaluation"]["evaluations"][0]["verification_status"],"not_established")
        p["continuity"][0]["evidence_ids"]=["missing"]
        with self.assertRaises(ValidationError):
            assess(a,b,p)


if __name__ == "__main__":
    unittest.main()
