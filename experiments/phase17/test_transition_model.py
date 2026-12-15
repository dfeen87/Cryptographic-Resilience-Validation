"""Generator and classification parity for Phase 17C transition checks."""
import json
import unittest

from verification.phase17 import transition_model as model


class TestTransitionModel(unittest.TestCase):
    def test_generator_and_manifest(self):
        self.assertEqual(model.ARTIFACT.read_bytes(), model.smt_script().encode("utf-8"))
        entries = json.loads(model.MANIFEST.read_text())["obligations"]
        self.assertEqual(list(entries), list(model.EXPECTED))
        self.assertEqual({k: v["expected"] for k, v in entries.items()}, model.EXPECTED)
        self.assertEqual(len(model.EXPECTED), 17)
        self.assertEqual(max(v["horizon"] for v in entries.values()), 6)
        self.assertEqual(sum(v["mutation"] != 0 for v in entries.values()), 5)
