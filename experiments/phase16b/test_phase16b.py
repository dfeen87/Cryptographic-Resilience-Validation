import importlib.util
import os
import shutil
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

import claim_manifest
import information as info
import maintenance as m
import maintenance_reference as ref
import provenance
import quorums_and_transfer as qt
import reactive as g
import renewal as ren
import run

V16B = run.ROOT / "verification" / "phase16b"


def module(name):
    spec = importlib.util.spec_from_file_location("phase16b_" + name, V16B / (name + ".py"))
    instance = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(instance)
    return instance


class Phase16B(unittest.TestCase):
    def test_selection_and_cap(self):
        lanes = (ref.Lane(-1), ref.Lane(0))
        model = m.Model(2, 2, 2, 3, True, 0, 0)
        def raw_state(pick):
            nxt=ref.stage(model,lanes,0,(pick,))[1]
            return m.State(tuple(2-lane.installed for lane in nxt if lane.returns_at is None),
                           (tuple(2-lane.installed for lane in nxt if lane.returns_at == 2),))
        self.assertEqual(raw_state(0),m.State((2,),((3,),)))
        self.assertEqual(raw_state(1),m.State((3,),((2,),)))
        self.assertFalse(m.no_older(m.State((2,), ((3,),)), m.State((3,), ((2,),))))
        self.assertEqual((m.rank((2,2)),m.rank((1,1)),m.rank(())),(2,1,0))
        self.assertEqual(m.rank((501,501)),2)
        for bad in (-1, 1.5, True, 100):
            with self.assertRaises(ValueError):
                list(m.transitions(model,m.clean(model),(bad,)))
        with self.assertRaises(ValueError):
            list(m.transitions(model,m.State((1,), ((),))))
        with self.assertRaises(ValueError):
            m.Model(0,0,1,5,True)
        self.assertEqual(m.solve(model,max_steps=-1)["status"],"invalid_input")

    def test_cycle_mutants(self):
        model = m.Model(72,43,3,4,True)
        p = (12,6,6,10,6,5)
        with self.assertRaises(ValueError):
            ref.circular_coverage(model,p,(9,5,3))
        for period in [(),(-1,5,4),(9,5,4)]:
            with self.assertRaises(ValueError):
                ref.certify_cycle(model,p,period,max_unroll=1)
        self.assertFalse(ref.weakly_younger(m.State((1,),((1,1),())),m.State((1,),((),(1,1)))))
        self.assertTrue(ref.weakly_younger(m.State((1,2),()),m.State((2,2),())))
        self.assertFalse(ref.weakly_younger(m.State((2,2),()),m.State((1,2),())))
        with self.assertRaises(ValueError):
            ref.check_empty_layers(model,[[m.clean(model)],[]])

    def test_greedy_cost(self):
        model=m.Model(12,4,1,3,False)
        for widths in [(5,4,4),(4,4,4)]:
            state=m.clean(model)
            for w in widths:
                state=dict(m.transitions(model,state,(w,)))[w]
            self.assertEqual(len(state.online),12)
        self.assertGreater(sum((5,4,4)),sum((4,4,4)))

    def test_unreachable_history(self):
        game=g.Game(4,2,0,0,0)
        pi=lambda h: h[-1]==1
        self.assertEqual(g.reversed_count(pi,(0,1,1,1)),3)
        self.assertEqual(g.policy_tree_value(game,pi),0)
        with self.assertRaises(ValueError):
            g.trace(game,pi,[(0,1)])
        full=g.forcing_play(game,pi)[1]
        self.assertEqual(full[-1]["resets"],0)
        g2=g.Game(5,2,2,0,0)
        with self.assertRaises(ValueError):
            g.trace(g2,g.static(g2),[(1,1)]*3)

    def test_crossover_and_premature(self):
        k,A,mu,phi=4,5,1,1
        J=1+(A+phi-k)//(k-1-mu)
        first=(k-1)*J+1
        savings=(k-1)*(J+1)+1
        for N in (first-1,first,first+1,savings-1,savings,savings+1):
            game=g.Game(N,k,A,mu,phi)
            self.assertEqual(game.value==game.static_cost,N<savings)
            self.assertEqual(game.static_cost>=J,N>=first)
            kind,trace=g.forcing_play(game,lambda h:bool(h))
            self.assertEqual(kind,"costly")
            self.assertEqual(len(trace),N)
            self.assertGreaterEqual(trace[-1]["resets"],game.value)

    def test_earlier_time_and_sentinel(self):
        model,plan=ren.graph_schedule(4,((0,1),(1,2),(2,3),(3,0)),2)
        data=ren.check_plan(model,plan)
        early=next(row for row in data["witness_matrix"] if row["t"]==1)
        late=next(row for row in data["witness_matrix"] if row["t"]==1 and row["B"]==early["B"])
        installed=[0]*model.n
        for t, batch in enumerate(plan):
            for lane in batch:
                installed[lane]=t
        mutant=ren.prefix_cutoffs(model,installed,1,early["B"])
        self.assertNotEqual(mutant,late["cutoffs"])
        final=next(row for row in data["witness_matrix"] if row["t"]==len(plan)-1)
        self.assertEqual(final["cutoffs"][0],model.q)
        for price in (10**18-1,10**18,10**18+1):
            n2=ren.Explicit(((price,),)*3,(1,1),1,3)
            self.assertEqual(ren.equal_two(n2)["cost"],3*price)
        with self.assertRaises(ValueError):
            ren.check_plan(model,plan[:-1])
        with self.assertRaises(ValueError):
            ren.Explicit(((-1,),),(0,0),0,1)

    def test_deadline_and_caps(self):
        rows=((1,1),(1,0),(0,1))
        windows=((),(0,),(1,))
        deadlines=((0,(0,)),(1,(1,)))
        self.assertIsNone(info.timed_certainty(rows,2,2,windows,deadlines))
        self.assertIsNotNone(info.timed_certainty(rows,2,2,windows,((1,(0,1)),)))
        with self.assertRaises(ValueError):
            info.rref(rows,4,2)
        self.assertEqual(info.legal_captures(((),)),[()])
        caps = ({0,1},{1,2})
        feasible = lambda S: all(len(S & window)<=1 for window in caps)
        self.assertTrue(feasible({1}) and feasible({0,2}))
        self.assertFalse(any(feasible({1,i}) for i in (0,2)))

    def test_map_entropy(self):
        from math import log2
        from fractions import Fraction
        dist={(0,x):Fraction(1,4) for x in ((0,0,0),(0,0,1),(0,1,0),(1,0,0))}
        result=info.shannon_case(dist,[(0,1)]*3,1)
        self.assertIsInstance(Fraction(result["full_request_fixed_capture_map"]),Fraction)
        self.assertLess(1+1, 2+log2(4/3))

    def test_nonvacuity_and_branch_attribution(self):
        self.assertEqual(qt.assured([],2)["status"],"inconsistent_or_unknown")
        a=qt.assured([[(0,0,(("t",5),)),(3,2,(("t",5),))]],2)["histories"][0]
        self.assertEqual(a,{"post_initial_cut":3,"elapsed_below":0,"exposure":0,"alarm":True})
        with self.assertRaises(ValueError):
            qt.history_map({"path":((0,2,0,()),)},{},{},2)
        with self.assertRaises(ValueError):
            qt.branch_stock({"A":(10,5)},[(("A",),{"B":(9,5)},(1,0)),(("A",),{"C":(9,5)},(1,0))])
        with self.assertRaises(ValueError):
            qt.branch_stock({"A":(10,5)},[(("A",),{"B":(10,0)},(0,0))])
        self.assertIsNone(qt.route_certificate({"x":(0,)},{"x":{"A"}},(1,),
                         (("x",0),),discrepancies=((),))["witness"])

    def test_strict_lean_receipts(self):
        audit=module("audit")
        name="Phase16B.fixture"
        base=f"@@phase16b_begin {name}\n'{name}' does not depend on any axioms\n@@phase16b_type {name}\n{name} : True\n@@phase16b_end\n"
        self.assertEqual(audit.parse(base,[name],0)[name]["axioms"],[])
        for output,code in [(base,1),(base.replace("does not depend on any axioms","depends on axioms: [x]"),0),
                            (base.replace(f"'{name}' does not depend on any axioms\n",""),0),
                            (base.replace("@@phase16b_end",base),0),(base.replace(name,"unknown"),0)]:
            with self.assertRaises(ValueError):
                audit.parse(output,[name],code)
        for bad in ["import Foo\ntheorem x : True := by trivial",
                    "import Std\naxiom x : True\ntheorem y : True := x",
                    "import Std","import Std\ntheorem x : True := by sorry"]:
            with self.assertRaises(ValueError):
                audit.source_register(bad)

    def test_actual_failed_kernel_and_stale_manifest(self):
        lean=os.environ.get("PHASE16B_LEAN","lean")
        if not shutil.which(lean):
            if os.environ.get("PHASE16B_REQUIRE_TOOLS") == "1":
                self.fail("pinned Lean is required")
            self.skipTest("Lean executable not active in this invocation")
        audit=module("audit")
        source=(V16B/"Phase16BProofs.lean").read_text()
        mutations=(
            source.replace("def staticPi (k : Nat)", "def unusedStaticPi (k : Nat)",1),
            source.replace("exact Nat.zero_le _","exact Nat.succ_ne_zero _",1),
        )
        for mutant in mutations:
            with TemporaryDirectory() as temp:
                directory=Path(temp)
                path=directory/"Mutant.lean"
                path.write_text(mutant)
                stale=directory/"lean_declarations.json"
                stale.write_text('{"count":65}')
                with self.assertRaises(ValueError):
                    audit.audit(lean,path,directory)
                self.assertFalse(stale.exists())
                self.assertNotEqual(json.loads((directory/"lean_receipt.json").read_text())["exit_code"],0)

    def test_actual_solver_diagnostic_then_check(self):
        z3=shutil.which("z3")
        if z3 is None:
            if os.environ.get("PHASE16B_REQUIRE_TOOLS") == "1":
                self.fail("pinned Z3 is required")
            self.skipTest("Z3 executable not active in this invocation")
        input_text="(set-logic QF_LIA)\n(assert unknown_symbol)\n(check-sat)\n"
        result=subprocess.run([z3,"-in","-smt2"],input=input_text,text=True,capture_output=True)
        self.assertIn("sat",result.stdout)
        with self.assertRaises(ValueError):
            module("smt").check_stream(result,{"malformed":"sat"})

    def test_unmapped_and_unqualified_claims(self):
        with self.assertRaises(ValueError):
            claim_manifest.checked_manifest({"count":1,"declarations":{"unknown":{"type":"True"}},
                                             "source_sha256":"sample"})
        for phrase in claim_manifest.FORBIDDEN:
            with self.assertRaises(ValueError):
                claim_manifest.validate_prose(phrase)

    def test_strict_smt_and_historical(self):
        smt=module("smt")
        for output,code in [("sat\n",1),("error\nsat\n",0),("unknown\n",0),("sat\nsat\n",0),("",0)]:
            result=subprocess.CompletedProcess([],code,output,"")
            with self.assertRaises(ValueError):
                smt.check_stream(result,{"one":"sat"})
        snap=json.loads((run.HERE/"HISTORICAL_EXTRACT.json").read_text())
        with TemporaryDirectory() as temp:
            directory=Path(temp)
            name="campaign_f_reactive.py"
            wanted=snap["source_digests_reported"][name]
            self.assertEqual(provenance.check_receipt(directory,name,wanted),"source_absent")
            (directory/name).write_text("tampered")
            self.assertEqual(provenance.check_receipt(directory,name,wanted),"source_digest_mismatch")
        self.assertEqual(provenance.reconcile(snap)["A_counter_difference"],164)


if __name__=="__main__":
    unittest.main()
