from dataclasses import replace
from math import inf
import unittest

from correspondence import Asset, Stage, Model, certificate, cut, extrema, transfer
from campaign import run
from oracle import brute


def fixture():
    a,b=frozenset(("a",)),frozenset(("b",))
    states=frozenset((a,b))
    loops=frozenset((f,f) for f in states)
    mobile=loops|frozenset(((a,b),(b,a)))
    stages=tuple(Stage(1,(f,), (Asset("u",100,(f,)),)) for f in (a,b,a))
    return Model(a|b,states,(mobile,mobile),stages,1),loops


class Correspondence(unittest.TestCase):
    def test_registered_campaign(self):
        r=run()
        self.assertEqual(r["pairs"],128)
        self.assertEqual(r["objective_coordinate_comparisons"],768)
        self.assertEqual(r["transfer_inequalities"],384)
        self.assertEqual(r["oracle_disagreements"],0)
        # Strictness is a descriptive result, not a required random outcome.
        # The pre-registered strict/equality controls below exercise all coordinates.
        self.assertEqual(len(r["strict_counts"]),3)
        self.assertTrue(all(0<=n<=128 for n in r["strict_counts"]))
        print("Registered campaign strict counts:", r["strict_counts"], flush=True)

    def test_edge_omission_counterexample(self):
        c,loops=fixture()
        a=replace(c,edges=(loops,loops))
        mapping={"a":"a","b":"b"}
        with self.assertRaisesRegex(ValueError,"edge image"):
            certificate(c,a,mapping)
        self.assertEqual(brute(c)[0],(0,3,300))
        self.assertEqual(brute(a)[0],(0,2,200))
        self.assertEqual(transfer(a,c,mapping),((0,2,200),(0,3,300)))
        self.assertEqual(transfer(c,c,mapping),((0,3,300),(0,3,300)))

    def test_event_omission_counterexample(self):
        c,_=fixture()
        a=replace(c,stages=tuple(replace(s,governance=(),assets=(replace(s.assets[0],event=()),))
                                  for s in c.stages))
        with self.assertRaisesRegex(ValueError,"governance implication"):
            certificate(c,a,{"a":"a","b":"b"})
        self.assertEqual(extrema(a),(inf,0,0))
        self.assertEqual(extrema(c),(0,3,300))

    def test_controls(self):
        c,loops=fixture()
        mapping={"a":"a","b":"b"}
        first=c.stages[0]
        def stage(s):
            return replace(c,stages=(s,*c.stages[1:]))
        one=frozenset((frozenset(("a",)),))
        one_edges=frozenset((f,f) for f in one)
        controls=[
            (c,{"a":"a"},"root map"),
            (c,{"a":"a","b":"z"},"root map"),
            (replace(c,states=one,edges=(one_edges,one_edges)),mapping,"state image"),
            (replace(c,edges=(loops,loops)),mapping,"edge image"),
            (stage(replace(first,governance=())),mapping,"governance implication"),
            (stage(replace(first,assets=(replace(first.assets[0],event=()),))),mapping,"asset implication"),
            (stage(replace(first,hours=2)),mapping,"clock mismatch"),
            (replace(c,threshold=2),mapping,"threshold mismatch"),
            (stage(replace(first,assets=(replace(first.assets[0],name="v"),))),mapping,"asset identities"),
            (stage(replace(first,assets=(replace(first.assets[0],value=99),))),mapping,"asset value"),
            (stage(replace(first,hours=True)),mapping,"stage"),
            (replace(c,states=frozenset(),edges=(frozenset(),frozenset())),mapping,"states"),
            (stage(replace(first,assets=first.assets*2)),mapping,"duplicate asset"),
        ]
        for a,mp,reason in controls:
            with self.subTest(reason=reason):
                with self.assertRaisesRegex(ValueError,reason):
                    certificate(c,a,mp)

    def test_degenerate_events_and_root_collapse(self):
        c,_=fixture()
        self.assertEqual(cut((),frozenset()),inf)
        self.assertEqual(cut((frozenset(),),frozenset()),0)
        x=frozenset(("x",))
        f=frozenset((x,))
        e=frozenset(((x,x),))
        s=tuple(Stage(t.hours,(x,),(Asset("u",100,(x,)),)) for t in c.stages)
        a=Model(x,f,(e,e),s,1)
        self.assertEqual(transfer(c,a,{"a":"x","b":"x"}),((0,3,300),(0,3,300)))
        # Strict structural decrease due to two concrete roots collapsing into one.
        zero=frozenset()
        ce=frozenset(((zero,zero),))
        c2=Model(c.roots,frozenset((zero,)),(ce,ce),
                 tuple(Stage(h,(c.roots,),(Asset("u",0,(c.roots,)),)) for h in (0,1,0)),2)
        a2=Model(x,frozenset((zero,)),(ce,ce),
                 tuple(Stage(h,(x,),(Asset("u",0,(x,)),)) for h in (0,1,0)),2)
        self.assertEqual(transfer(c2,a2,{"a":"x","b":"x"}),((2,0,0),(1,1,0)))
        self.assertEqual(brute(c2)[0],extrema(c2))
        self.assertEqual(brute(a2)[0],extrema(a2))
        # Positive-value version gives strict transfer in all three coordinates.
        c3=replace(c2,stages=tuple(replace(t,assets=(replace(t.assets[0],value=100),)) for t in c2.stages))
        a3=replace(a2,stages=tuple(replace(t,assets=(replace(t.assets[0],value=100),)) for t in a2.stages))
        self.assertEqual(transfer(c3,a3,{"a":"x","b":"x"}),((2,0,0),(1,1,100)))
        self.assertEqual(brute(c3)[0],extrema(c3))
        self.assertEqual(brute(a3)[0],extrema(a3))


if __name__=="__main__":
    unittest.main()
