"""Regression coverage for scoped aggregation and predeclared controls."""
from dataclasses import replace
import unittest

from model import Appraisal, Claim, Status, qualify
from qualification import controls, review


class Qualification(unittest.TestCase):
    def test_registered_controls(self):
        results = controls()
        self.assertEqual(len(results), 13)
        self.assertEqual([x["case"] for x in results if x["verdict"] == Status.YES.value],
                         ["complete_logic_control"])
        self.assertEqual([x["case"] for x in results if x["verdict"] == Status.NO.value],
                         ["conflicting_evidence"])

    def test_malformed_appraisals_withhold_positive_verdict(self):
        scope = Claim("a", "p", "b", "t", "e", (0, 1), "assets", "domain")
        good = tuple(Appraisal(k, scope, Status.YES, "fixture", "stipulated", (0, 1))
                     for k in "MEPIO")
        self.assertIs(qualify(scope, good, 0)[0], Status.YES)
        for malformed in (None, replace(good[0], condition=[]), replace(good[0], status=[]),
                          replace(good[0], source=" "), replace(good[0], validity=(True, 1))):
            self.assertIs(qualify(scope, good + (malformed,), 0)[0], Status.GAP)
        self.assertIs(qualify(scope, good + good, 0)[0], Status.YES)
        self.assertIs(qualify(replace(scope, interval=(1, 0)), good, 0)[0], Status.GAP)

    def test_scenario_judgments_withhold_assurance(self):
        self.assertEqual(len(review()), 8)
        self.assertFalse(any(x["verdict"] == Status.YES.value for x in review()))
