"""Sensitivity reference traces, ordering, resource limits and privacy."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
from runpy import run_path
import unittest
from unittest.mock import patch
from crv import ComputationError, ResourceLimitError, ValidationError, schema
from crv._structure import Graph
from crv.migration_sensitivity import MigrationSensitivityEngine, _trace_profile, _inclusion, _verify_order

EX=run_path(str(Path(__file__).resolve().parents[2]/"examples/migration_sensitivity.py"))
ENGINE=MigrationSensitivityEngine()

def traces(profile):
    states, edges=profile
    return {t for t in product(states,repeat=len(edges)+1)
            if all((t[i],t[i+1]) in e for i,e in enumerate(edges))}

class SensitivityTests(unittest.TestCase):
    def test_registered_experiment(self):
        d=EX["run"]()
        self.assertEqual(len(d["budget"]["scenarios"]),3)
        self.assertEqual(len(d["rotation"]["scenarios"]),7)
        self.assertEqual(d["budget"]["robust_objective_frontier"]["status"],"conditional_known_subset")

    def test_exact_trace_inclusion_reference(self):
        study=EX["rotation_study"]()
        model=study["strategies"][0]["specification"]
        g=Graph.load(model)
        profiles={s["id"]:_trace_profile(s["trajectory"],g,4,model["assumption_ids"]) for s in study["scenarios"]}
        expanded={k:traces(p) for k,p in profiles.items()}
        for a in profiles:
            for b in profiles:
                x,y=expanded[a],expanded[b]
                expected="equal" if x==y else "left_subset" if x<y else "right_subset" if y<x else "nonnested"
                self.assertEqual(_inclusion(profiles[a],profiles[b]),expected,(a,b))

    def test_independent_rotation_trace_objective(self):
        study=EX["rotation_study"]()
        model=study["strategies"][0]["specification"]
        g=Graph.load(model)
        result=ENGINE.assess(study).to_dict()
        for s in result["scenarios"]:
            profile=_trace_profile(s["trajectory"],g,4,model["assumption_ids"])
            expected=max(sum(h for h,root,failed in zip((0,1,2,1),"aabc",t) if root in failed)
                         for t in traces(profile))
            cell=next(c for c in s["cells"] if c["id"]=="rotate")
            self.assertEqual(cell["metrics"]["J2"]["value"],expected)
            self.assertEqual(cell["metrics"]["J3"]["value"],100*expected)

    def test_unknown_scenario_not_imputed(self):
        study=EX["rotation_study"]()
        study["scenarios"].append({"id":"empty","trajectory":EX["trajectory"]("static",1,static_failure_sets=[])})
        d=ENGINE.assess(study).to_dict()
        self.assertEqual(d["robust_envelopes"],[])
        self.assertEqual(d["robust_unresolved_strategy_ids"],["rotate","stay"])
        self.assertEqual(d["robust_goal_aware_frontier"]["status"],"no_evaluable_strategies")
        self.assertTrue(any(r["trace_relation"]=="empty_family" for r in d["trace_relations"]))

    def test_order_negative_control(self):
        def scenario(j):
            return {"cells":[{"id":"x","metrics":{"J1":{"kind":"exact","value":1},
                     "J2":{"kind":"exact","value":j},"J3":{"kind":"exact","value":0}}}]}
        with self.assertRaises(ComputationError):
            _verify_order(scenario(2),scenario(1))

    def test_resource_and_invalid(self):
        s=EX["rotation_study"]()
        with patch("crv.migration_sensitivity.MAX_CELLS",1),self.assertRaises(ResourceLimitError):
            ENGINE.assess(s)
        with patch("crv.migration_sensitivity.MAX_MATRIX_CUT_WORK",1),self.assertRaises(ResourceLimitError):
            ENGINE.assess(s)
        s["scenarios"][1]["id"]=s["scenarios"][0]["id"]
        with self.assertRaises(ValidationError):
            ENGINE.assess(s)
        s=EX["rotation_study"]()
        s["scenarios"][0]["trajectory"]["allowed_roots"]=["foreign"]
        with self.assertRaises(ValidationError):
            ENGINE.assess(s)

    def test_deterministic_and_redacted(self):
        s=EX["rotation_study"]()
        r=ENGINE.assess(s)
        s["scenarios"].reverse()
        s["strategies"].reverse()
        self.assertEqual(ENGINE.assess(s).to_json(),r.to_json())
        for token in ("rotate","static-one","sha256","rotation-stress"):
            self.assertNotIn(token,json.dumps(r.redacted_summary()))
            self.assertNotIn(token,repr(r))
        copy=r.to_dict()
        copy["scenarios"].clear()
        self.assertEqual(len(r.to_dict()["scenarios"]),7)
        self.assertEqual(schema("migration_sensitivity_study")["properties"]["contract"]["const"],"migration_sensitivity_study")

    def test_infinite_envelope(self):
        s=EX["rotation_study"]()
        for row in s["strategies"]:
            row["specification"]["assets"]=[]
        s["terminal_goals"]=[]
        d=ENGINE.assess(s).to_dict()
        self.assertTrue(all(r["worst"]["J1"]["metric"]=={"kind":"infinite"} for r in d["robust_envelopes"]))
        self.assertEqual(d["robust_goal_aware_frontier"]["strategy_ids"],["rotate","stay"])
