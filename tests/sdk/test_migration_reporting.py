"""Phase 8E migration reporting: accounting, witness replay and matched comparisons."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import unittest
from unittest.mock import patch

from crv import ComputationError, ResilienceEngine, ValidationError, schema
from crv.migration import MigrationReportingEngine

F = run_path(str(Path(__file__).resolve().parents[2] / "examples/value_time.py"))
ENGINE = MigrationReportingEngine()

class MigrationReportingTests(unittest.TestCase):
    def setUp(self):
        self.model = deepcopy(F["MODEL"])
        self.trajectory = deepcopy(F["TRAJECTORY"])

    def assess(self):
        return ENGINE.assess(self.model, self.trajectory)

    def test_ledger_and_original_receipt(self):
        doc = self.assess().to_dict()
        self.assertEqual(doc["assessment"], ResilienceEngine().assess_migration(self.model, self.trajectory).to_dict())
        self.assertEqual([r["tracked_sats"] for r in doc["timeline"]], [100,100,100])
        self.assertEqual([r["pending_sats"] for r in doc["timeline"]], [0,100,0])
        self.assertEqual([r["confirmed_transition_sats"] for r in doc["timeline"]], [0,0,100])
        self.assertEqual([r["start_hour"] for r in doc["timeline"]], [0,0,3])
        self.assertEqual(len(doc["witness_replays"]),3)
        self.assertEqual(sum(r["exposed_satoshi_hours"] for r in doc["witness_replays"][2]["stages"]),300)
        digest=doc.pop("report_digest")
        self.assertEqual(digest,"sha256:"+sha256(json.dumps(doc,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("ascii")).hexdigest())

    def test_comparison_and_pending(self):
        delayed = deepcopy(self.model)
        del delayed["assets"][1]["confirmed_stage"]
        d=ENGINE.compare(delayed,self.model,self.trajectory).to_dict()
        self.assertEqual(d["objective_relation"],"candidate_dominates")
        self.assertEqual(d["baseline_report"]["timeline"][-1]["pending_sats"],100)
        self.assertEqual(d["candidate_report"]["timeline"][-1]["pending_sats"],0)
        self.assertEqual(ENGINE.compare(self.model,delayed,self.trajectory).to_dict()["objective_relation"],"baseline_dominates")

    def test_unknown_not_zero(self):
        candidate=deepcopy(self.model)
        candidate["asset_coverage"]="incomplete"
        candidate["stages"][1]["unresolved_sats"]=1
        d=ENGINE.compare(self.model,candidate,self.trajectory).to_dict()
        self.assertEqual(d["objective_relation"],"unknown")
        self.assertEqual(d["candidate_report"]["witness_replays"],[])
        self.assertEqual(d["candidate_report"]["timeline"][1]["unresolved_sats"],1)

    def test_mismatched_context(self):
        for edit in ("clock","value","target","graph","scope"):
            candidate=deepcopy(self.model)
            if edit=="clock": candidate["stages"][1]["dwell_hours"]+=1
            elif edit=="value": candidate["assets"][0]["value_sats"]+=1
            elif edit=="target": candidate["target_cut"]+=1
            elif edit=="graph": candidate["graph"]["roots"][0]["stratum"]="infra"
            else: candidate["scope_id"]="other"
            with self.subTest(edit=edit), self.assertRaises(ValidationError):
                ENGINE.compare(self.model,candidate,self.trajectory)

    def test_determinism_privacy_and_schemas(self):
        r=self.assess()
        self.model["assets"].reverse()
        self.model["graph"]["roots"].reverse()
        self.assertEqual(r.to_json(),self.assess().to_json())
        self.assertNotIn("legacy",repr(r))
        for token in ("root-a","synthetic-value-time","sha256","tracked_sats","witness"):
            if token != "witness":
                self.assertNotIn(token,json.dumps(r.redacted_summary()))
        mutable=r.to_dict()
        mutable["timeline"].clear()
        self.assertEqual(len(r.to_dict()["timeline"]),3)
        self.assertEqual(schema("migration_report")["properties"]["contract"]["const"],"migration_report")
        self.assertEqual(schema("migration_comparison")["properties"]["contract"]["const"],"migration_comparison")

    def test_infinite_and_empty_family(self):
        self.model["assets"]=[]
        d=self.assess().to_dict()
        self.assertEqual(d["assessment"]["migration"]["J1"]["kind"],"infinite")
        self.assertEqual(d["witness_replays"][0]["stages"][1]["residual_cut"],{"kind":"infinite"})
        self.trajectory["static_failure_sets"]=[]
        self.assertEqual(self.assess().to_dict()["witness_replays"],[])

    def test_failed_witness_replay_is_not_published(self):
        original=ResilienceEngine().assess_migration(self.model,self.trajectory)
        class Fake:
            def to_dict(self):
                d=original.to_dict()
                d["migration"]["J3"]["value"]+=1
                return d
        with patch("crv.migration.ResilienceEngine.assess_migration",return_value=Fake()):
            with self.assertRaises(ComputationError):
                self.assess()

    def test_adaptive_witness_replay(self):
        for mode in ("static","mobile","persistent"):
            self.trajectory["mode"]=mode
            self.trajectory["failure_budget"]=1
            with self.subTest(mode=mode):
                self.assertEqual(len(self.assess().to_dict()["witness_replays"]),3)
