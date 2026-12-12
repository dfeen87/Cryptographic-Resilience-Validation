import json
from pathlib import Path
import unittest
from experiments import phase7e_scale as s
from experiments.phase7e_replay import almost


class TestScaling(unittest.TestCase):
    def setUp(self):
        self.p=json.loads(Path("experiments/phase7e_protocol.json").read_text())

    def test_residual_reductions_two_encodings(self):
        spec={"roots":{"a":"math","b":"math","c":"infra"},"edges":{"a":["b"],"b":["a"]},
              "deps":{"x":["b"],"y":["c"]},"paths":{"spend":["x","y"]}}
        for bad in ([],["a"],["c"],["a","c"]):
            reference=s.whole_set(spec,bad)
            for result in (s.enumerate_query(spec,bad,100),s.smt_query(spec,bad,self.p)):
                self.assertEqual((result["lo"],result["hi"]),(reference["lo"],reference["hi"]))
                self.assertIn(sorted(result["witness"]),reference["witnesses"])

    def test_zero_and_infinite(self):
        spec={"roots":{"a":"infra"},"edges":{},"deps":{"x":[]},"paths":{"spend":["x"]}}
        for targets,expected in (({},None),({"p":["x"]},None),({"p":[]},0)):
            q={**spec,"paths":targets}
            for result in (s.whole_set(q,[]),s.enumerate_query(q,[],100),s.smt_query(q,[],self.p)):
                self.assertEqual(result["lo"],expected)

    def test_budget_does_not_turn_incumbent_into_optimum(self):
        q=s.graph(16,"cover_blocks",79144)
        a=s.enumerate_query(q,[],1)
        exact=s.whole_set(q,[])["lo"]
        self.assertLessEqual(a["lo"],exact)
        self.assertLessEqual(exact,a["hi"])
        self.assertNotEqual(a["status"],"exact")

    def test_temporal_and_migration_reference(self):
        self.assertEqual(s.temporal({"roots":4,"budget":1,"horizon":3,"seed":17},self.p)["status"],"exact")
        self.assertEqual(s.migration({"assets":3,"horizon":4,"seed":95},self.p)["status"],"exact")

    def test_tolerance_and_large_integer(self):
        self.assertTrue(almost(1.0,1.0+1e-10))
        self.assertFalse(almost(10**18,10**18+1))
