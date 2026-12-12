"""Phase 7D tests. Z3 controls and independently formulated finite replay."""
import json
from pathlib import Path
import unittest

from experiments import phase7d_model as model
from experiments import phase7d_reference as reference
from experiments import phase7d_verify as verify


class TestPhase7D(unittest.TestCase):
    def test_reference_journal_and_mutations(self):
        events = ["policy", "txprepare", "submit", "confirm"]
        path = reference.replay_lineage(events + ["rollback"])
        self.assertEqual(path[3], reference.Settlement("pending"))
        self.assertEqual(path[4], reference.Settlement("settled", 0, 99, 1))
        self.assertEqual(path[-1], reference.Settlement())
        self.assertEqual(reference.replay_lineage(events, "duplicate")[-1].predecessor, 100)
        self.assertEqual(reference.replay_lineage(events[:3], "premature")[-1].successor, 99)

    def test_pending_edge_requires_confirmation_and_has_no_duplicate_identity(self):
        for before, action, after in reference.enumerate_reference():
            if not before.successor and after.successor:
                self.assertEqual(action, "confirm")
            self.assertEqual(after.predecessor + after.successor + after.fees, 100)
            self.assertFalse(after.predecessor and after.successor)

    def test_infinity_and_different_optimization_goals(self):
        self.assertEqual(reference.trajectory_objectives([(2, 1, 0), (210, 1, 0)], 2)[0], 210)
        self.assertEqual(reference.trajectory_objectives([(2, 1, 0), (None, 1, 0)], 2)[0], None)
        self.assertEqual(reference.optimize_objectives([[(0, 3, 1)], [(0, 1, 200)]], 1),
                         {"J1": None, "J2": 3, "J3": 200})

    def test_right_boundary(self):
        self.assertEqual(reference.horizon_report(5, 5, 100),
                         {"post_event_unresolved": 0, "pre_event_unresolved": 100, "satoshi_time": 500})

    def test_certification_controls(self):
        # Small direct guard example outside the primary registry. No real signatures.
        d, claims = model.quorum_query("mobile")
        script = "\n".join(verify.setup({"timeout_ms": 1000}) + d + ["(assert "+v+")" for v in claims] + ["(check-sat)"])
        self.assertEqual(verify.solver(script, 4)["stdout"].strip(), "sat")

    def test_epoch_mutation_does_not_block_initial_recovery(self):
        registry = json.loads(verify.REGISTRY.read_text())
        case = next(o for o in registry["obligations"] if o["id"] == "M-epoch")
        d, claims = model.wallet_query(case, registry)
        script = "\n".join(verify.setup(registry) + d + ["(assert "+v+")" for v in claims] + ["(check-sat)"])
        self.assertEqual(verify.solver(script, 8)["stdout"].strip(), "sat")

    def test_frozen_registry_integrity(self):
        self.assertEqual(verify.verifiable_hashes(verify.FROZEN), verify.FROZEN)
        manifest = Path("reports/phase7d/manifest.json")
        if manifest.exists():
            self.assertEqual(json.loads(manifest.read_text())["version"], "7D.1")


if __name__ == "__main__":
    unittest.main()
