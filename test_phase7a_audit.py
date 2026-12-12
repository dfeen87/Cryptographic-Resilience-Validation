"""Independent bounded references and regressions for the proposed V5 models."""
import itertools
import math
import random
import unittest
from dataclasses import replace
from unittest.mock import patch

import appendix_bcd_validation_engine as engine


def subsets(items, max_size=None):
    items = tuple(sorted(items))
    limit = len(items) if max_size is None else min(len(items), max_size)
    return [frozenset(part) for size in range(limit + 1) for part in itertools.combinations(items, size)]


def truth_table(roots, deps, targets, reductions):
    """Whole-set saturation followed by direct evaluation of the failure predicate."""
    table = {}
    for initial in subsets(roots):
        closed = set(initial)
        while True:
            expanded = closed | {dst for src in closed for dst in reductions.get(src, ())}
            if expanded == closed:
                break
            closed = expanded
        damaged = {c for c, dependencies in deps.items() if any(r in closed for r in dependencies)}
        table[initial] = any(all(c in damaged for c in target) for target in targets)
    return table


def reference_cut(table, failed, allowed):
    failed = frozenset(failed)
    feasible = [roots for roots in subsets(allowed - failed) if table[failed | roots]]
    if not feasible:
        return math.inf, ()
    size = min(map(len, feasible))
    witnesses = tuple(sorted(tuple(sorted(roots)) for roots in feasible if len(roots) == size))
    return size, witnesses


def engine_value(result):
    return math.inf if result.kappa is None else result.kappa


def graph(name, strata, deps, targets, reductions=None):
    return engine.HypergraphSpec(
        name, strata, {c: frozenset(rs) for c, rs in deps.items()},
        tuple(map(frozenset, targets)), {} if reductions is None else reductions,
    )


def check_all_small_cuts():
    roots = {"a": "math", "b": "math", "c": "infra"}
    all_roots = frozenset(roots)
    failed_sets = subsets(roots)
    rt = subsets(roots)[1:]
    nonempty_targets = subsets(("x", "y"))[1:]
    allowed_cases = (all_roots, frozenset("ab"), frozenset("c"), frozenset(), frozenset("ac"))
    tests = 0
    specs = 0
    worst_cases = 0
    for x, y in itertools.product(rt, repeat=2):
        deps = {"x": x, "y": y}
        for a_to_b, b_to_a in itertools.product((False, True), repeat=2):
            edges = {"a": frozenset("b") if a_to_b else frozenset(),
                     "b": frozenset("a") if b_to_a else frozenset()}
            for target_flags in itertools.product((False, True), repeat=3):
                targets = tuple(t for use, t in zip(target_flags, nonempty_targets) if use)
                spec = graph("bounded", roots, deps, targets, edges)
                specs += 1
                table = truth_table(roots, deps, targets, edges)
                unrestricted = {}
                for failed, allowed in itertools.product(failed_sets, allowed_cases):
                    expected = reference_cut(table, failed, allowed)
                    actual = engine.solve_min_cut_verified(spec, failed, allowed)
                    if (engine_value(actual), actual.witnesses) != expected:
                        raise AssertionError((spec.to_raw_dict(), failed, allowed, expected, actual))
                    tests += 1
                    if allowed == all_roots:
                        unrestricted[failed] = expected[0]
                for budget in range(len(roots) + 1):
                    expected = max(0, unrestricted[frozenset()] - budget)
                    if min(unrestricted[f] for f in subsets(roots, budget)) != expected:
                        raise AssertionError((spec.to_raw_dict(), budget, expected, unrestricted))
                    worst_cases += 1
    return {"graphs": specs, "cut_and_witness_queries": tests, "worst_case_budget_queries": worst_cases}


def check_completions_and_paths():
    rng = random.Random(20261212)
    root_ids = frozenset("abc")
    roots = dict.fromkeys(root_ids, "infra")
    components = ("x", "y", "z")
    partitions = (("L1",), ("spend", "rotate", "recover", "migrate", "emergency"))
    total_queries = 0
    completed_queries = 0
    for _ in range(40):
        deps = {c: rng.choice(subsets(root_ids)[1:]) for c in components}
        targets = tuple(rng.sample(subsets(components)[1:], rng.randint(0, 5)))
        paths = {p: tuple(t for t in targets if rng.getrandbits(1)) for p in engine.AUTH_PATHS}
        arch = engine.ArchitectureTopology("test", "synthetic", "", roots, deps, paths, {}, {}, ())
        subtables = [
            truth_table(roots, deps, [t for p in path_group for t in paths[p]], {}) for path_group in partitions
        ]
        actually_bad = {d: any(table[d] for table in subtables) for d in subsets(root_ids)}
        unified = arch.unified_hypergraph()
        unknown_components = rng.choice(subsets(components))
        for f in subsets(root_ids):
            expected = reference_cut(actually_bad, f, root_ids)[0]
            separate = min(reference_cut(table, f, root_ids)[0] for table in subtables)
            actual = engine_value(engine.solve_min_cut_verified(unified, f))
            if actual != expected or actual != separate:
                raise AssertionError((arch.to_raw_dict(), f, actual, expected, separate))
            total_queries += 1
            interval = engine.evaluate_open_world_uncertainty(unified, unknown_components, f)
            possible = []
            for blast in subsets(unknown_components):
                dep_plus = {c: rs | ({"new"} if c in blast else set()) for c, rs in deps.items()}
                table = truth_table(root_ids | {"new"}, dep_plus, unified.targets, {})
                possible.append(reference_cut(table, f, root_ids | {"new"})[0])
                completed_queries += 1
            lower, upper = (math.inf if interval[key] is None else interval[key]
                            for key in ("kappa_under_lower", "kappa_known_upper"))
            if (lower, upper) != (min(possible), max(possible)):
                raise AssertionError((arch.to_raw_dict(), f, unknown_components, interval, possible))
    return {"path_disjunction_queries": total_queries, "completion_queries": completed_queries}


def migration_reference(stages, budget, target, remediations, acquisition, static_family):
    """Direct trace enumeration from raw stage inputs without DP/engine helper data."""
    roots = set()
    stage_tables = []
    for stage in stages:
        hg = stage.gov_hypergraph
        local_roots = set(hg.root_strata)
        gov = truth_table(local_roots, hg.component_deps, hg.targets, hg.reductions)
        all_output_tables = []
        for asset in stage.utxos:
            confirmed = asset.confirmed_stage is not None and stage.stage_t >= asset.confirmed_stage
            output_roots = set(hg.root_strata)
            deps = dict(hg.component_deps)
            spend = hg.targets if asset.spend_governance_targets is None else asset.spend_governance_targets
            if confirmed:
                paths = spend + asset.post_l1_targets
            else:
                output_roots.update(asset.pre_l1_roots)
                pre = {("abstract_lock", r): {r} for r in asset.pre_l1_roots}
                deps.update(pre)
                paths = spend + (frozenset(pre),)
            total = truth_table(output_roots, deps, paths, hg.reductions)
            all_output_tables.append((asset.value_sats, output_roots, total))
            local_roots.update(output_roots)

        def outcome(failed):
            gov_cut = reference_cut(gov, failed & hg.root_strata.keys(), hg.root_strata.keys())[0]
            per_asset = [
                (amount, reference_cut(table, failed & rs, rs)[0]) for amount, rs, table in all_output_tables
            ]
            return min([gov_cut] + [k for _, k in per_asset]), sum(v for v, k in per_asset if k < target)

        stage_tables.append((local_roots, {f: outcome(f) for f in subsets(local_roots)}))
        roots.update(local_roots)

    def score(trace):
        records = [table[f & local_roots] for (local_roots, table), f in zip(stage_tables, trace)]
        j1 = min(k for k, _ in records[1:])
        j2 = sum(stage.dwell_hours for stage, (k, _) in zip(stages, records) if k < target)
        j3 = sum(stage.dwell_hours * exposed for stage, (_, exposed) in zip(stages, records))
        return j1, j2, j3

    def extrema(scores):
        j1, j2, j3 = tuple(zip(*scores))
        return min(j1), max(j2), max(j3)

    family = subsets(roots, budget)
    candidates = {}
    for trajectory in itertools.product(family, repeat=len(stages)):
        if any(
            (before - after) - remediations.get(t, frozenset())
            or (acquisition is not None and len(after - before) > acquisition)
            for t, (before, after) in enumerate(zip(trajectory, trajectory[1:]), 1)
        ):
            continue
        candidates[trajectory] = score(trajectory)
    return extrema(candidates.values()), extrema(score((f,) * len(stages)) for f in static_family), candidates


def check_random_migrations():
    rng = random.Random(20261212)
    strata = {"a": "math", "b": "math", "e": "infra", "f": "auth"}
    failures = subsets(strata, 1)
    traces = 0
    for i in range(72):
        stages = []
        for t in range(3):
            deps = {"x": rng.choice(subsets(strata)[1:]), "y": rng.choice(subsets(strata)[1:])}
            targets = rng.sample(subsets(deps)[1:], rng.randint(0, 3))
            gov = graph(f"gov{i}/{t}", strata, deps, targets, {"a": frozenset("b")})
            utxos = tuple(
                engine.StageUTXO(f"u{u}", rng.randint(1, 100), 1, ("c", "d"), "abstract", "abstract",
                                 frozenset(rng.sample(list(strata), 2)), (frozenset({"x", "y"}),),
                                 1, confirmation, gov.targets[:1])
                for u, confirmation in enumerate((1, 2)) if (u == 0 or i % 2)
            )
            stages.append(engine.MigrationStageSpec(t, rng.randint(1, 4), gov, utxos))
        remediations = {t: frozenset(r for r in ("e", "f") if rng.getrandbits(1)) for t in (1, 2)}
        acquisition = rng.choice((None, 0, 1))
        static_family = rng.sample(failures, rng.randint(1, len(failures)))
        target = rng.choice((1, 2, 3, 1_000_000))
        actual = engine.solve_exact_adaptive_migration(
            str(i), stages, budget_b=1, k_target=target, verified_remediations=remediations,
            acquisition_rate_beta=acquisition, restricted_static_family=static_family,
        )
        expected_adapt, expected_static, candidates = migration_reference(
            stages, 1, target, remediations, acquisition, static_family,
        )
        adapt_names = ("J1_adapt_augmented", "J2_adapt_hours", "J3_adapt_sats_hours")
        static_names = ("J1_static_augmented", "J2_static_hours", "J3_static_sats_hours")
        for names, expected in ((adapt_names, expected_adapt), (static_names, expected_static)):
            measured = tuple(math.inf if actual[key] is None else actual[key] for key in names)
            if measured != expected:
                raise AssertionError((actual, names, measured, expected))
        for j, value in enumerate(expected_adapt, 1):
            trace = tuple(frozenset(f) for f in actual[f"J{j}_adapt_witness_trajectory"])
            if trace not in candidates or candidates[trace][j - 1] != value:
                raise AssertionError((actual, j, trace, value))
        traces += len(candidates)
    return {"random_migration_scenarios": 72, "admissible_trajectories_scored": traces}


def check_quorum_intersections():
    comparisons = 0
    grid = engine.run_exhaustive_byzantine_checkpoint_audit()["exhaustive_quorum_grid"]
    for row in grid:
        n, f, qw, qr = (row[key] for key in ("N", "f", "q_W", "q_R"))
        honest_overlap_min = min(
            len(set(writers) & set(readers) - faulty)
            for writers in itertools.combinations(range(n), qw)
            for readers in itertools.combinations(range(n), qr)
            for faulty in subsets(range(n), f)
        )
        expected = honest_overlap_min >= f + 1, honest_overlap_min >= 1
        measured = row["masking_eq_C1_exact_all"], row["dissemination_eq_C2_exact_all"]
        if measured != expected:
            raise AssertionError((row, expected, measured))
        comparisons += 1
    # Independent extremal witnesses at f=2 (distinct identity slots). Exhaust all
    # writes and fault placements for a representative read quorum by symmetry.
    ext = []
    for n, qw, qr in ((6, 4, 4), (7, 5, 5), (8, 6, 6), (9, 7, 7)):
        lowest = min(
            len(set(writers) & set(range(qr)) - faulty)
            for writers in itertools.combinations(range(n), qw)
            for faulty in subsets(range(n), 2)
        )
        ext.append(lowest)
    if ext != [0, 1, 2, 3]:
        raise AssertionError(ext)
    return {"quorum_grid_rows": comparisons, "f2_honest_overlap_minima_N6_to_N9": ext}


class TestIndependentReference(unittest.TestCase):
    def test_exhaustive_cut_witnesses_and_worst_case(self):
        self.assertEqual(check_all_small_cuts()["graphs"], 1568)

    def test_path_disjunction_and_open_world_completions(self):
        self.assertEqual(check_completions_and_paths()["path_disjunction_queries"], 320)

    def test_migration_trajectory_oracle_and_optimizer_witnesses(self):
        self.assertEqual(check_random_migrations()["random_migration_scenarios"], 72)

    def test_quorum_model_against_identity_intersections(self):
        self.assertGreater(check_quorum_intersections()["quorum_grid_rows"], 0)

    def test_reference_detects_a_shared_closure_mutation(self):
        roots = {"a": "math", "b": "math"}
        spec = graph("direction", roots, {"x": "b"}, ("x",), {"a": frozenset("b")})
        expected = reference_cut(truth_table(roots, spec.component_deps, spec.targets, spec.reductions),
                                 frozenset(), frozenset(roots))
        with patch.object(engine.HypergraphSpec, "closure", lambda self, roots: frozenset(roots)):
            mutated = engine.solve_min_cut_verified(spec)
        self.assertEqual(mutated.witnesses, (("b",),))
        self.assertNotEqual((mutated.kappa, mutated.witnesses), expected)


class TestCounterexamples(unittest.TestCase):
    def setUp(self):
        self.safe = graph("safe", {"a": "math"}, {"x": "a"}, ())
        self.release = dict(new_epoch=2, new_cred="fresh", trusted_recovery=True,
                            revocation_complete=True, replacement_valid=True, continuity_valid=True)

    def test_unknown_cut_query_rejected_before_early_returns(self):
        unsafe = replace(self.safe, targets=(frozenset("x"),))
        for solver in (engine.solve_min_cut_id_mhs, engine.solve_min_cut_bnb_dual):
            with self.assertRaisesRegex(ValueError, "Unknown cut-query roots"):
                solver(self.safe, frozenset({"unknown"}))
            with self.assertRaisesRegex(ValueError, "Unknown cut-query roots"):
                solver(unsafe, frozenset("a"), frozenset({"unknown"}))

    def test_open_world_unknown_root_is_fresh(self):
        spec = graph("collision", {"d_unk": "math"}, {"x": {"d_unk"}}, ("x",),
                     {"d_unk": frozenset({"d_unk"})})
        result = engine.evaluate_open_world_uncertainty(spec, frozenset("x"))
        self.assertEqual(result["kappa_under_lower"], 1)
        self.assertEqual(result["augmented_witnesses"], [["d_unk"], ["d_unk_"]])

    def test_empty_clutter_is_infinite_throughout_migration(self):
        stages = [engine.MigrationStageSpec(t, 1, self.safe, ()) for t in range(2)]
        result = engine.solve_exact_adaptive_migration("infinite", stages, budget_b=0, k_target=1_000_000)
        self.assertIsNone(result["J1_adapt_augmented"])
        self.assertEqual(result["J1_adapt_witness_trajectory"], [[], []])
        self.assertEqual(result["J2_adapt_hours"], 0)
        with self.assertRaisesRegex(ValueError, "horizon"):
            engine.solve_exact_adaptive_migration("no-t1", stages[:1], budget_b=0, k_target=2)
        with self.assertRaisesRegex(ValueError, "positive elapsed"):
            engine.solve_exact_adaptive_migration(
                "zero", [replace(st, dwell_hours=0) for st in stages], budget_b=0, k_target=2,
            )

    def test_remediation_requires_declared_incoming_transition(self):
        roots = {"a": "infra", "b": "auth"}
        stages = [engine.MigrationStageSpec(t, 1, graph(str(t), roots, {"x": r}, ("x",)), ())
                  for t, r in enumerate(("a", "b"))]
        opts = dict(budget_b=1, k_target=1)
        self.assertEqual(engine.solve_exact_adaptive_migration("persistent", stages, **opts)["J2_adapt_hours"], 1)
        self.assertEqual(engine.solve_exact_adaptive_migration(
            "verified", stages, verified_remediations={1: frozenset("a")}, **opts)["J2_adapt_hours"], 2)
        with self.assertRaisesRegex(ValueError, "Only infrastructure"):
            engine.solve_exact_adaptive_migration(
                "irreversible", stages, remediable_strata=frozenset({"math"}), **opts,
            )

    def test_unique_utxo_exposure_can_exclude_unrelated_takeover_path(self):
        roots = {"a": "math", "b": "math", "g": "auth"}
        takeover = graph("takeover-only", roots, {"x": "g"}, ("x",))
        utxo = engine.StageUTXO("u", 7, 1, ("x", "y"), "abstract", "abstract", frozenset("ab"),
                                (), None, None, spend_governance_targets=())
        stages = [engine.MigrationStageSpec(t, 1, takeover, (utxo,)) for t in range(2)]
        result = engine.solve_exact_adaptive_migration("asset-scope", stages, budget_b=0, k_target=2)
        self.assertEqual(result["J1_adapt_augmented"], 1)
        self.assertEqual(result["J3_adapt_sats_hours"], 0)
        duplicate = replace(stages[0], utxos=(utxo, utxo))
        with self.assertRaisesRegex(ValueError, "Duplicate UTXO"):
            engine.build_state_augmented_stage_hypergraph(duplicate)
        unscripted = replace(utxo, authorized_stage=0, confirmed_stage=0)
        with self.assertRaisesRegex(ValueError, "declared post-migration"):
            engine.build_state_augmented_stage_hypergraph(replace(stages[0], utxos=(unscripted,)))

    def test_release_uses_restored_cut_and_retains_l1_exposure(self):
        weak = replace(self.safe, targets=(frozenset("x"),))
        sm = engine.ContainmentStateMachine(self.safe)
        sm.inject_compromise("cred_v1", is_l1_key=True)
        sm.latch_containment()
        self.assertFalse(sm.attempt_release(**self.release, restored_gov_spec=weak)[0])
        self.assertEqual(sm.state.K, 1)
        self.assertFalse(sm.attempt_policy_update(2, "cred_v1")[0])
        self.assertTrue(sm.attempt_release(**self.release)[0])
        sm.tick_exposure(3)
        self.assertEqual(sm.state.exposure_ticks["cred_v1"], 3)
        self.assertFalse(sm.cont_valid())
        self.assertNotIn("cred_v1", sm.state.active_creds)

    def test_checkpoint_selection_requires_distinct_ids_and_unique_tuples(self):
        def checkpoint(wid, nonce, **kwargs):
            return engine._make_cp(wid, 12, nonce, 2, **kwargs)

        def select(*checkpoints):
            return engine.select_certified_checkpoint(checkpoints, 2, "wallet_alpha", 5, "pol_hash_v5")

        cp = checkpoint("W1", 3)
        self.assertIsNone(select(cp, cp))
        self.assertIsNone(select(cp, checkpoint("W2", 4)))
        self.assertEqual(select(cp, checkpoint("W2", 3)), cp)
        wrong_context = checkpoint("W2", 4, epoch=4)
        self.assertEqual(select(cp, wrong_context), cp)
        # A7 is an input assumption. An uncommitted but marked-valid certificate
        # is deliberately accepted in the abstract selector when A7 is violated.
        signed_proposal = replace(checkpoint("W2", 4, actually_committed=False), seq_id=13)
        self.assertEqual(select(cp, signed_proposal), signed_proposal)
        # Missing A5 (a latest certificate was lost) and A8 (too few responses).
        old1 = replace(cp, seq_id=11)
        old2 = replace(old1, witness_id="W2")
        self.assertEqual(select(old1, old2), old1)
        self.assertIsNone(select(cp))

    def test_envelope_recomputes_cuts_and_fails_closed_on_evidence(self):
        arch = engine.build_historical_d0_d6_and_d7()["D7"]
        cuts = engine.evaluate_architecture_cuts(arch)
        evidence = engine.OperationalEvidenceBundle(True, True, frozenset(), True, True, 0, 0)
        with self.assertRaisesRegex(ValueError, "recomputed"):
            engine.evaluate_eq_D12_envelope(arch, dict(cuts, kappa_total=99), evidence)
        with self.assertRaisesRegex(ValueError, "nonnegative"):
            engine.evaluate_eq_D12_envelope(arch, cuts, replace(evidence, j3_measured_sats_hours=-1))
        result = engine.evaluate_eq_D12_envelope(arch, cuts, evidence)
        self.assertEqual(result["envelope_verdict"], "NOT_ESTABLISHED")
        duplicate = replace(arch, hsm_specs=(arch.hsm_specs[0],) * 4)
        result = engine.evaluate_eq_D12_envelope(duplicate, engine.evaluate_architecture_cuts(duplicate), evidence)
        self.assertEqual(result["predicates"]["HardwareValid"], "VIOLATED")

    def test_envelope_requires_c10a_even_at_floor_one(self):
        arch = engine.build_historical_d0_d6_and_d7()["D0"]
        cuts = engine.evaluate_architecture_cuts(arch)
        evidence = engine.OperationalEvidenceBundle(None, True, frozenset({"l1_classic_script"}),
                                                     None, None, None, 0, k_min=1, budget_b=0)
        result = engine.evaluate_eq_D12_envelope(arch, cuts, evidence)
        self.assertFalse(result["uncertainty_detail"]["eq_C10a_holds"])
        self.assertEqual(result["uncertainty_detail"]["kappa_under_lower"], 1)
        self.assertEqual(result["predicates"]["UncertaintyBounded"], "VIOLATED")

    def test_mathematical_compromise_does_not_imply_replica_outage(self):
        arch = engine.build_historical_d0_d6_and_d7()["D1"]
        safety = arch.path_hypergraph("spend")
        availability = arch.availability_hypergraph("spend_live")
        self.assertTrue(safety.is_compromised({"a_ECC"}))
        self.assertFalse(availability.is_compromised({"a_ECC"}))
        self.assertEqual(engine.solve_min_cut_verified(availability).kappa, 1)  # shared fixture HSM

    def test_uncertainty_condition_under_budget_not_only_empty_failure(self):
        d7 = engine.build_historical_d0_d6_and_d7()["D7"]
        evidence = engine.OperationalEvidenceBundle(None, True, frozenset({"rep1", "rep2"}),
                                                     None, None, None, 0, k_min=1, budget_b=1)
        result = engine.evaluate_eq_D12_envelope(d7, engine.evaluate_architecture_cuts(d7), evidence)
        detail = result["uncertainty_detail"]
        self.assertTrue(detail["eq_C10a_holds"])
        self.assertEqual(detail["kappa_under_lower"], 2)
        self.assertFalse(detail["eq_C10a_holds_for_all_budgeted_failures"])
        self.assertEqual(result["predicates"]["UncertaintyBounded"], "VIOLATED")

    def test_end_to_end_keeps_unmatched_nulls_unresolved(self):
        report = engine.run_full_validation_suite()
        nulls = report["null_hypotheses_H01_H06"]
        self.assertTrue(nulls["H01"]["verdict"].startswith("NOT_FALSIFIED"))
        self.assertTrue(all(nulls[f"H0{i}"]["verdict"].startswith("NOT_ESTABLISHED") for i in range(2, 7)))
        self.assertTrue(nulls["H03"]["evidence"]["reconstructed_singleton_collapse_changed"])
        self.assertIsNone(engine.ContainmentStateMachine(self.safe).cont_valid())
