"""Independent Pareto controls and matched strategy-family regression tests."""
from copy import deepcopy
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from runpy import run_path
import unittest

from crv import ValidationError, schema
from crv.migration_strategies import MigrationStrategyEngine, _dominates

EX = run_path(str(Path(__file__).resolve().parents[2] / "examples/migration_strategies.py"))
ENGINE = MigrationStrategyEngine()

class StrategyTests(unittest.TestCase):
    def test_example(self):
        d=EX["run"]().to_dict()
        self.assertEqual(d["objective_frontier"]["status"],"conditional_known_subset")
        self.assertEqual(d["goal_aware_frontier"]["status"],"conditional_known_subset")
        rows={r["id"]:r["terminal"] for r in d["strategies"]}
        self.assertEqual(rows["early-alternative"]["declared_goal_shortfall_sats"],110)
        self.assertEqual(rows["balanced"]["declared_goal_shortfall_sats"],0)
        self.assertEqual(rows["deferred"]["pending_sats"],110)
        self.assertEqual(rows["unresolved"]["coverage_status"],"unresolved")

    def test_dominance_independent_reference(self):
        vectors=list(product(range(3),repeat=4))
        for a in vectors:
            for b in vectors:
                less={i for i in range(4) if a[i]<b[i]}
                greater={i for i in range(4) if a[i]>b[i]}
                self.assertEqual(_dominates(a,b),bool(less) and not greater)

    def test_ties_and_tradeoffs(self):
        d=EX["run"]().to_dict()
        front=d["goal_aware_frontier"]
        by_id={m["id"]:m for m in front["members"]}
        self.assertIn("no-op",by_id["deferred"]["tied_with"])
        self.assertIn("deferred",by_id["no-op"]["tied_with"])
        pairs={(r["left_id"],r["right_id"]):r["relation"] for r in front["pairwise_relations"]}
        self.assertEqual(pairs["balanced","large-first"],"tradeoff")
        self.assertEqual(pairs["balanced","early-alternative"],"tradeoff")
        self.assertNotIn("unresolved",by_id)

    def test_equal_frontier_members_preserved(self):
        f=EX["family"]()
        row=deepcopy(f["strategies"][0])
        row["id"]="equal-balanced"
        f["strategies"]=[f["strategies"][0],row]
        d=ENGINE.assess(f).to_dict()
        self.assertEqual(d["goal_aware_frontier"]["strategy_ids"],["balanced","equal-balanced"])
        self.assertEqual(d["objective_frontier"]["status"],"complete_declared_family")

    def test_all_unknown(self):
        f=EX["family"]()
        for row in f["strategies"]:
            row["specification"]["route_coverage"]="incomplete"
        d=ENGINE.assess(f).to_dict()
        self.assertEqual(d["objective_frontier"]["status"],"no_evaluable_strategies")
        self.assertEqual(d["goal_aware_frontier"]["strategy_ids"],[])
        self.assertEqual(len(d["unresolved_strategy_ids"]),6)

    def test_mismatch_and_goal_validation(self):
        for edit in ("clock","initial_value","duplicate_id","missing_goal","foreign_goal","unknown_component","too_many"):
            f=EX["family"]()
            if edit=="clock": f["strategies"][1]["specification"]["stages"][1]["dwell_hours"]+=1
            elif edit=="initial_value": f["strategies"][1]["specification"]["assets"][0]["value_sats"]+=1
            elif edit=="duplicate_id": f["strategies"][1]["id"]=f["strategies"][0]["id"]
            elif edit=="missing_goal": f["terminal_goals"].pop()
            elif edit=="foreign_goal": f["terminal_goals"][0]["initial_asset_id"]="foreign"
            elif edit=="unknown_component": f["terminal_goals"][0]["settlement_targets"]=[["missing"]]
            else:
                f["strategies"]=[dict(deepcopy(f["strategies"][0]),id=f"case-{i}") for i in range(9)]
            with self.subTest(edit=edit), self.assertRaises(ValidationError):
                ENGINE.assess(f)

    def test_determinism_and_privacy(self):
        f=EX["family"]()
        r=ENGINE.assess(f)
        f["strategies"].reverse()
        f["terminal_goals"].reverse()
        for row in f["strategies"]:
            row["specification"]["assets"].reverse()
        self.assertEqual(ENGINE.assess(f).to_json(),r.to_json())
        d=r.to_dict()
        expected=d.pop("assessment_digest")
        self.assertEqual(expected,"sha256:"+sha256(json.dumps(d,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("ascii")).hexdigest())
        d["strategies"].clear()
        self.assertEqual(len(r.to_dict()["strategies"]),6)
        for token in ("balanced","root-a","sha256","synthetic-pareto","110"):
            self.assertNotIn(token,json.dumps(r.redacted_summary()))
            self.assertNotIn(token,repr(r))
        self.assertEqual(schema("migration_strategy_family")["properties"]["contract"]["const"],"migration_strategy_family")

    def test_infinity_and_initially_matching_goal(self):
        f=EX["family"]()
        for row in f["strategies"]:
            row["specification"]["assets"]=[]
        f["terminal_goals"]=[]
        d=ENGINE.assess(f).to_dict()
        self.assertEqual(d["strategies"][0]["report"]["assessment"]["migration"]["J1"]["kind"],"infinite")
        self.assertEqual(d["objective_frontier"]["strategy_ids"],["balanced","deferred","early-alternative","large-first","no-op"])
        f=EX["family"]()
        f["terminal_goals"]=[dict(g,settlement_targets=[["rule-a"]]) for g in f["terminal_goals"]]
        d=ENGINE.assess(f).to_dict()
        row=next(r for r in d["strategies"] if r["id"]=="no-op")
        self.assertEqual(row["terminal"]["declared_goal_matched_sats"],110)
