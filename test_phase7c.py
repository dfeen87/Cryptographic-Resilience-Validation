import itertools
import json
from pathlib import Path
import unittest

from experiments.phase7b_cuts import oracle
from experiments.phase7b_temporal import score, subsets
from experiments.phase7c_stats import delta, paired
from experiments.phase7c_structure import cut, graph, intervene
from experiments.phase7c_temporal import online, optimize_schedule, optimize_trace, schedule_score

P=json.loads(Path("experiments/phase7c_protocol.json").read_text())


class TestPhase7C(unittest.TestCase):
    def test_cut_bounds_and_witness_count(self):
        for seed in range(12):
            spec,order,_,_=graph(seed,0,8,16)
            spec=intervene(spec,order,50,"auth",True)
            k,family=oracle(spec, list(spec["paths"].values()))
            exact=cut(spec,10000)
            self.assertEqual((exact["lo"],exact["hi"],exact["count"]),(k,k,len(family)))
            stopped=cut(spec,1)
            self.assertLessEqual(stopped["lo"],k)
            self.assertGreaterEqual(stopped["hi"],k)

    def test_disjoint_optimizer_by_full_enumeration(self):
        stages=[
            {"hours":2,"governance":[["a","b"]],"assets":[]},
            {"hours":3,"governance":[["a","b"]],"assets":[]},
            {"hours":1,"governance":[["a","b","c"]],"assets":[{"id":"x","cuts":[["c","d"]],"sats":900}]},
        ]
        states=subsets("abcd",1)
        for move in (lambda t,a,b:a==b,lambda t,a,b:True,lambda t,a,b:a<=b):
            outcomes=[score(stages,f,2) for f in itertools.product(states,repeat=3)
                      if move(1,f[0],f[1]) and move(2,f[1],f[2])]
            expected=min(v[0] for v in outcomes),max(v[1] for v in outcomes),max(v[2] for v in outcomes)
            actual=optimize_trace(stages,states,move,2)
            self.assertEqual(tuple(actual[k] for k in ("J1","J2","J3")),expected)
            self.assertEqual(actual["optimizer_overlap"],any(v[1:]==expected[1:] for v in outcomes))

    def test_interval_pair_cluster_weights(self):
        d=delta((2,4),(0,1))
        self.assertEqual(d,(1,4))
        result=paired([(1,d),(1,d),(2,(0,0))],P)
        self.assertEqual(result["mean"],[.5,2])
        self.assertEqual(result["counts"],{"positive":2,"tie":1})

    def test_online_eligibility_offline_delay(self):
        known=[{"id":"x","sats":500,"legacy":["m0"],"eligible":2,"weight":1,"fee":1}]
        plan=online(known,5,1,1,"largest")
        self.assertEqual(plan,[2])
        actual=[{**known[0],"delay":1}]
        r=schedule_score(actual,5,plan,2,"drop_before_add")
        self.assertEqual((r["completion"],r["J3"]),(3,1500))
        best=optimize_schedule(actual,5,1,1,2,100)["drop_before_add"]
        self.assertEqual(best["status"],"exact")
        self.assertEqual(best["best"]["plan"],(2,))
