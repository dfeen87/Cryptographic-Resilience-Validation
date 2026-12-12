"""Phase 8F.1: cross-layer correspondence with installed package interfaces."""
from pathlib import Path
from runpy import run_path
import json
import unittest

EX=run_path(str(Path(__file__).resolve().parents[2]/"examples/integrated_validation.py"))


class IntegratedValidationTests(unittest.TestCase):
    def test_matched_architectures_and_conditional_coverage(self):
        rows=EX["architecture_checks"]()
        self.assertEqual(len(rows),8)
        self.assertEqual(sum(r["migration_metric_status"]=="exact" for r in rows),7)
        self.assertTrue(all(r["declared_settlement_interval"]==[1,1] for r in rows))

    def test_evidence_downgrade_and_missing_content_semantics(self):
        rows=EX["evidence_controls"]()
        self.assertEqual(len(rows),5)
        self.assertEqual(sum(r["migration_metric_status"]=="unknown" for r in rows),4)
        self.assertEqual(rows[-1]["conditional_family_membership"],"not_established")

    def test_wallet_projection_and_rejected_bindings(self):
        result=EX["wallet_checks"]()
        self.assertEqual(result["observed_sats"],result["selected_sats"]+result["unselected_sats"])
        self.assertEqual(result["migration_metric_status"],"unknown")
        self.assertTrue(all(result["rejected_controls"].values()))
        self.assertEqual(len(result["rejected_controls"]),4)

    def test_direct_pairwise_family_and_scenario_correspondence(self):
        result=EX["comparison_checks"]()
        self.assertEqual((result["matched_cells"],result["matched_pairwise_comparisons"],result["unknown_pairs"]),(18,45,15))

    def test_integrated_replay_and_aggregate_privacy(self):
        a,b=EX["run"](),EX["run"]()
        self.assertEqual(a,b)
        raw=json.dumps(a,sort_keys=True)
        self.assertNotIn("0"*63+"1",raw)
        self.assertNotIn('"txid"',raw)
        self.assertNotIn('"vout"',raw)
