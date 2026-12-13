import json
import unittest
from replay import HERE, replay


class RecordedViews(unittest.TestCase):
    def test_branch_fees_and_retained_capability(self):
        recorded = json.loads((HERE / "REGTEST.json").read_text())["aggregate"]
        result = replay(recorded)
        self.assertEqual(result["views"], [
            ["100", "old", 5000000000, 0], ["101a", "new", 4999990000, 10000],
            ["102b", "old", 5000000000, 0], ["103b", "new", 4999990000, 10000]])
        self.assertEqual(result["original_satoshi_views"], 10000000000)
        with self.assertRaises(ValueError):
            replay(dict(recorded, fee_per_active_path_sats=20000))
        with self.assertRaises(ValueError):
            replay(dict(recorded, peers=1))
