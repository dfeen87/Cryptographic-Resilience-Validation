from copy import deepcopy
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import random
import runpy
import unittest
from unittest.mock import patch

from appendix_bcd_validation_engine import (
    HypergraphSpec, MigrationStageSpec, StageUTXO, build_historical_d0_d6_and_d7,
    solve_exact_adaptive_migration, solve_min_cut_verified,
)
from crv import (
    AssessmentResult, ComputationError, ResilienceEngine, ResourceLimitError, SCHEMA_VERSION,
    SDK_VERSION, UnsupportedSchemaVersion, ValidationError, schema,
)

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = runpy.run_path(str(ROOT / "examples/structural_boundaries.py"))
MIGRATION = runpy.run_path(str(ROOT / "examples/value_time.py"))
ENGINE = ResilienceEngine()


def structural(spec):
    return ENGINE.assess_structure(spec).to_dict()["structure"]


def migration(model=None, adversary=None):
    return ENGINE.assess_migration(
        MIGRATION["MODEL"] if model is None else model,
        MIGRATION["TRAJECTORY"] if adversary is None else adversary,
    ).to_dict()["migration"]


def objectives(data):
    return tuple(data[key]["value"] for key in ("J1", "J2", "J3"))


class StructuralTests(unittest.TestCase):
    def test_synthetic_designs(self):
        self.assertEqual(structural(EXAMPLES["independent"]())["governance"]["cut"]["upper"]["value"], 2)
        self.assertEqual(structural(EXAMPLES["common_mode"]())["governance"]["cut"]["witness"], ["shared-host"])
        self.assertEqual(structural(EXAMPLES["dual_boundary"]())["composite"]["upper"]["value"], 1)

    def test_pinned_historical_architectures(self):
        for arch in list(build_historical_d0_d6_and_d7().values())[:3]:
            with self.subTest(architecture=arch.config_id):
                spec = EXAMPLES["dual_boundary"]()
                spec["graph"] = {
                    "roots": [{"id": root, "stratum": stratum} for root, stratum in arch.root_strata.items()],
                    "components": [{"id": name, "roots": sorted(roots)} for name, roots in arch.component_deps.items()],
                    "reductions": [{"source": a, "target": b, "assumption_id": spec["assumption_ids"][0]}
                                   for a, destinations in arch.reductions.items() for b in destinations],
                }
                spec["governance"]["paths"] = [
                    {"id": path, "targets": [sorted(target) for target in targets]}
                    for path, targets in arch.path_targets.items() if path != "L1"
                ]
                spec["settlement"]["paths"] = [
                    {"id": "L1", "targets": [sorted(target) for target in arch.path_targets["L1"]]},
                ]
                for prior in [(), (next(iter(arch.root_strata)),)]:
                    spec["prior_failures"] = list(prior)
                    result = structural(spec)
                    for name, paths in (
                        ("governance", ["spend", "rotate", "recover", "migrate", "emergency"]),
                        ("settlement", ["L1"]),
                    ):
                        answer = solve_min_cut_verified(arch.unified_hypergraph(paths), frozenset(prior))
                        cut = result[name]["cut"]
                        self.assertEqual(cut["upper"].get("value"), answer.kappa)
                        if answer.kappa is not None:
                            self.assertIn(tuple(cut["witness"]), answer.witnesses)

    def test_independent_enumeration_with_reductions_and_residual_roots(self):
        rng = random.Random(42008)
        for _ in range(32):
            roots = [f"r{i}" for i in range(6)]
            components = [f"c{i}" for i in range(4)]
            deps = {name: set(rng.sample(roots, rng.randint(1, 3))) for name in components}
            edges = [tuple(rng.sample(roots, 2)) for _ in range(5)]
            edges = sorted(set(edges))
            family = [components[:2], components[2:]]
            prior = set(rng.sample(roots, rng.randint(0, 2)))
            allowed = set(rng.sample(roots, rng.randint(0, 6)))
            spec = EXAMPLES["independent"]()
            spec["graph"] = {
                "roots": [{"id": r, "stratum": "math"} for r in roots],
                "components": [{"id": c, "roots": sorted(deps[c])} for c in components],
                "reductions": [{"source": a, "target": b, "assumption_id": spec["assumption_ids"][0]}
                               for a, b in edges],
            }
            spec["governance"]["paths"][0]["targets"] = family
            spec["prior_failures"] = sorted(prior)
            spec["allowed_roots"] = sorted(allowed)
            usable = sorted(allowed - prior)

            def feasible(additional):
                broken = prior | set(additional)
                for _ in roots:
                    broken.update(b for a, b in edges if a in broken)
                return any(all(deps[c] & broken for c in target) for target in family)

            expected = next((c for k in range(len(usable) + 1)
                             for c in combinations(usable, k) if feasible(c)), None)
            cut = structural(spec)["governance"]["cut"]
            if expected is None:
                self.assertEqual(cut["kind"], "infinite")
            else:
                self.assertEqual(cut["kind"], "exact")
                self.assertEqual(cut["witness"], list(expected))

    def test_bounded_witness_is_feasible(self):
        spec = EXAMPLES["independent"]()
        roots = [f"r{i:02}" for i in range(24)]
        comps = [f"c{i:02}" for i in range(24)]
        spec["graph"] = {
            "roots": [{"id": r, "stratum": "infra"} for r in roots],
            "components": [{"id": c, "roots": [r]} for c, r in zip(comps, roots)],
        }
        spec["governance"]["paths"][0]["targets"] = [comps]
        result = ENGINE.assess_structure(spec).to_dict()
        cut = result["structure"]["governance"]["cut"]
        self.assertEqual((cut["kind"], cut["completeness"], cut["witness_type"]),
                         ("bounded", "search_budget_reached", "feasible_upper_bound"))
        self.assertEqual((cut["lower"]["value"], cut["upper"]["value"]), (3, 24))
        self.assertEqual(cut["witness"], roots)
        self.assertEqual(result["completeness"], "unresolved")  # settlement excluded

    def test_empty_family_unreachable_and_zero_are_distinct(self):
        spec = EXAMPLES["dual_boundary"]()
        spec["allowed_roots"] = []
        spec["prior_failures"] = ["domain-a"]
        spec["governance"]["paths"].append({"id": "empty", "targets": []})
        result = structural(spec)
        cuts = {row["id"]: row["cut"] for row in result["governance"]["paths"]}
        self.assertEqual(cuts["empty"]["reason"], "empty_target_family")
        self.assertEqual(cuts["modeled-authorization"]["reason"], "unreachable_targets")
        self.assertEqual(result["settlement"]["cut"]["witness"], [])
        self.assertEqual(result["composite"]["upper"], {"kind": "finite", "value": 0})
        spec["governance"]["paths"][0]["targets"] = [[]]
        with self.assertRaises(ValidationError):
            structural(spec)

    def test_open_world_and_incomplete_inventory(self):
        spec = EXAMPLES["dual_boundary"]()
        spec["settlement"]["paths"] = []
        spec["unknown_root_scope"] = ["control-a", "control-b"]
        result = structural(spec)
        uncertainty = result["uncertainty"]
        self.assertEqual((uncertainty["lower"]["value"], uncertainty["upper"]["value"]), (1, 2))
        self.assertFalse(uncertainty["single_root_excluded"])
        self.assertEqual(uncertainty["augmented"]["witness"], ["crv-unknown-root"])
        spec["dependency_coverage"] = "incomplete"
        result = structural(spec)
        self.assertEqual(result["governance"]["declared_cut"]["kind"], "exact")
        self.assertEqual(result["governance"]["cut"]["kind"], "unknown")
        self.assertEqual(result["uncertainty"]["status"], "unknown")
        self.assertNotIn("lower", result["uncertainty"])

    def test_incomplete_or_missing_route(self):
        spec = EXAMPLES["dual_boundary"]()
        spec["settlement"]["coverage"] = "incomplete"
        self.assertEqual(structural(spec)["composite"]["kind"], "unknown")
        del spec["settlement"]
        with self.assertRaises(ValidationError):
            structural(spec)

    def test_cross_references_and_duplicate_semantics(self):
        changes = [
            lambda s: s["graph"]["roots"].append({"id": "domain-a", "stratum": "impl"}),
            lambda s: s["graph"]["components"][0]["roots"].append("undeclared"),
            lambda s: s["graph"].update(reductions=[{"source": "domain-a", "target": "domain-b",
                                                    "assumption_id": s["assumption_ids"][0]}]),
            lambda s: s["governance"]["paths"][0]["targets"].append(["control-b", "control-a"]),
            lambda s: s.update(prior_failures=["unknown"]),
            lambda s: s.update(unknown_root_scope=["unknown"]),
            lambda s: s["settlement"].update(coverage="out_of_scope"),
        ]
        for change in changes:
            spec = EXAMPLES["dual_boundary"]()
            change(spec)
            with self.subTest(spec=spec), self.assertRaises(ValidationError):
                structural(spec)


class MigrationTests(unittest.TestCase):
    def test_frozen_engine_and_independent_closure_free_case(self):
        model = MIGRATION["MODEL"]
        roots = {"root-a": "math", "root-b": "math"}
        deps = {"rule-a": frozenset(["root-a"]), "rule-b": frozenset(["root-b"])}
        stages = [
            MigrationStageSpec(index, hours, HypergraphSpec("reference", roots, deps, ()),
                               (StageUTXO("lineage", 100, 1, (), "old", "new",
                                          frozenset(["root-a"]), (frozenset(deps),), 1, 2, ()),))
            for index, hours in enumerate([0, 3, 1])
        ]
        for budget in (0, 1, 2):
            frozen = solve_exact_adaptive_migration("reference", stages, budget_b=budget, k_target=2)
            given = {**MIGRATION["TRAJECTORY"], "failure_budget": budget}
            actual = migration(model, given)
            expected = (frozen["J1_static_augmented"], frozen["J2_static_hours"], frozen["J3_static_sats_hours"])
            self.assertEqual(objectives(actual), expected)
        self.assertEqual(objectives(migration()), (1, 3, 300))

    def test_mobile_families_against_cartesian_enumeration(self):
        model = deepcopy(MIGRATION["MODEL"])
        model["assets"] = []
        model["graph"]["roots"][0]["stratum"] = "infra"
        for stage, component in zip(model["stages"], ("rule-a", "rule-a", "rule-b")):
            stage["governance_targets"] = [[component]]
            stage["dwell_hours"] = 1
        model["target_cut"] = 1
        available = (frozenset(), frozenset(["root-a"]), frozenset(["root-b"]))
        for mode, irreversible, rate in product(("static", "mobile", "persistent", "remediated"), (False, True), (0, 1)):
            if mode == "static" and rate != 0:
                continue
            adversary = {**MIGRATION["TRAJECTORY"], "mode": mode, "failure_budget": 1,
                         "math_irreversible": irreversible}
            if mode != "static":
                adversary["acquisition_rate"] = rate
            if mode == "remediated":
                adversary["assumed_remediations"] = [
                    {"stage": 2, "roots": ["root-a"], "assumption_id": model["assumption_ids"][0]},
                ]

            def allowed(trace):
                if mode == "static":
                    return len(set(trace)) == 1
                for index, (a, b) in enumerate(zip(trace, trace[1:]), 1):
                    if len(b - a) > rate or (irreversible and "root-b" in a - b):
                        return False
                    if mode == "persistent" and a - b:
                        return False
                    if mode == "remediated" and a - b - ({"root-a"} if index == 2 else set()):
                        return False
                return True

            def score(trace):
                cuts = [int(root not in failures) for root, failures in zip(("root-a", "root-a", "root-b"), trace)]
                return min(cuts[1:]), cuts.count(0), 0

            candidates = [score(trace) for trace in product(available, repeat=3) if allowed(trace)]
            expected = (min(k for k, _, _ in candidates), max(h for _, h, _ in candidates), 0)
            actual = migration(model, adversary)
            self.assertEqual(objectives(actual), expected)
            for index, key in enumerate(("J1", "J2", "J3")):
                trace = tuple(frozenset(state) for state in actual[key]["witness"])
                self.assertTrue(allowed(trace))
                self.assertEqual(score(trace)[index], expected[index])

    def test_initial_stage_is_excluded_only_from_J1(self):
        model = deepcopy(MIGRATION["MODEL"])
        model["assets"][1].update(authorized_stage=0, confirmed_stage=1)
        model["stages"][0]["dwell_hours"] = 3
        model["stages"][1]["dwell_hours"] = 0
        self.assertEqual(objectives(migration(model)), (2, 3, 300))

    def test_duration_and_value_exposure_have_separate_optimizers(self):
        model = deepcopy(MIGRATION["MODEL"])
        model["target_cut"] = 1
        small, small_successor = model["assets"]
        small["value_sats"] = small_successor["value_sats"] = 10
        model["assets"].extend([
            {"id": "large", "value_sats": 1000, "governance_targets": [],
             "settlement_targets": [["rule-a", "rule-b"]]},
            {"id": "large-successor", "value_sats": 1000, "governance_targets": [],
             "settlement_targets": [["rule-b"]], "predecessor_id": "large",
             "authorized_stage": 1, "confirmed_stage": 2},
        ])
        result = migration(model, {**MIGRATION["TRAJECTORY"], "failure_budget": 1})
        self.assertEqual(objectives(result), (0, 3, 1000))
        self.assertEqual(result["J2"]["witness"], [["root-a"]] * 3)
        self.assertEqual(result["J3"]["witness"], [["root-b"]] * 3)

    def test_pending_output_and_unresolved_inventory(self):
        model = deepcopy(MIGRATION["MODEL"])
        del model["assets"][1]["confirmed_stage"]
        actual = migration(model)
        self.assertEqual(objectives(actual), (1, 4, 400))
        self.assertEqual(actual["pending_migration_sats"], 100)
        model["stages"][0]["unresolved_sats"] = 1
        self.assertEqual(migration(model)["J3"]["kind"], "unknown")
        model["stages"][0]["unresolved_sats"] = 0
        model["route_coverage"] = "incomplete"
        self.assertEqual(migration(model)["J2"]["kind"], "unknown")

    def test_empty_feasible_family_versus_infinite_cut(self):
        adversary = {**MIGRATION["TRAJECTORY"], "static_failure_sets": []}
        self.assertEqual(migration(adversary=adversary)["J1"]["kind"], "unknown")
        model = {**MIGRATION["MODEL"], "assets": []}
        adverse = {**adversary, "static_failure_sets": [[]]}
        result = migration(model, adverse)
        self.assertEqual(result["J1"]["kind"], "infinite")
        self.assertEqual(result["J3"]["value"], 0)

    def test_invalid_lineage_targets_and_numbers(self):
        changes = [
            lambda m: m["assets"].append({**m["assets"][0], "value_sats": 20}),
            lambda m: m["assets"][0].update(value_sats=-1),
            lambda m: m["assets"][0].update(value_sats=2_100_000_000_000_001),
            lambda m: m["assets"][1].update(authorized_stage=2),
            lambda m: m["assets"][1].update(value_sats=99),
            lambda m: m["assets"][0].update(governance_targets=[["rule-a"]]),
            lambda m: m["assets"][0].update(predecessor_id="successor", authorized_stage=0),
            lambda m: m["stages"][1].update(dwell_hours=True),
            lambda m: m["stages"][1].update(dwell_hours=-1),
        ]
        for change in changes:
            model = deepcopy(MIGRATION["MODEL"])
            change(model)
            with self.subTest(model=model), self.assertRaises(ValidationError):
                migration(model)

    def test_trajectory_and_value_time_resource_limits(self):
        model = deepcopy(MIGRATION["MODEL"])
        model["graph"]["roots"].extend({"id": f"r{i}", "stratum": "auth"} for i in range(6))
        with self.assertRaises(ResourceLimitError):
            migration(model, {**MIGRATION["TRAJECTORY"], "failure_budget": 8})
        for asset in model["assets"]:
            asset["value_sats"] = 2_100_000_000_000_000
        model["stages"][1]["dwell_hours"] = 8760
        with self.assertRaises(ResourceLimitError):
            migration(model)
        with self.assertRaises(ValidationError):
            migration(adversary={**MIGRATION["TRAJECTORY"], "acquisition_rate": 0})
        with self.assertRaises(ValidationError):
            migration(adversary={**MIGRATION["TRAJECTORY"], "mode": "remediated", "failure_budget": 1,
                                 "assumed_remediations": [{"stage": 1, "roots": ["root-a"],
                                                           "assumption_id": "modeled-confirmation"}]})


class WireAndEvidenceTests(unittest.TestCase):
    def test_packaged_schemas_are_detached_and_versioned(self):
        self.assertEqual(SDK_VERSION, "1.9.0")
        self.assertEqual(SCHEMA_VERSION, "1.0.0")
        for name in ("dependency_inventory", "asset_migration", "adversarial_trajectory", "assessment_result",
                     "bitcoin_core_observation", "cryptographic_evidence", "cryptographic_threat_model",
                     "utxo_exposure_inventory", "empirical_wallet_evidence", "mainnet_wallet_observation",
                     "utxo_temporal_eligibility", "empirical_exposure_report", "authorization_architecture",
                     "dependency_evidence", "dependency_completion_policy", "evidence_conditioned_assessment",
                     "migration_report", "migration_comparison", "migration_strategy_family",
                     "migration_strategy_assessment", "migration_sensitivity_study", "migration_sensitivity_assessment"):
            resource = schema(name)
            self.assertEqual(resource["properties"]["contract"]["const"], name)
            resource.clear()
            self.assertIn("contract", schema(name)["properties"])
            with self.assertRaises(UnsupportedSchemaVersion):
                schema(name, version="1.0.1")

    def test_deterministic_digest_and_round_trip(self):
        spec = EXAMPLES["dual_boundary"]()
        original = ENGINE.assess_structure(spec)
        changed = dict(reversed(list(spec.items())))
        changed["graph"]["roots"].reverse()
        changed["governance"]["paths"][0]["targets"][0].reverse()
        second = ENGINE.assess_structure(json.dumps(changed, indent=4))
        self.assertEqual(original.to_json(), second.to_json())
        self.assertEqual(original, AssessmentResult.from_json(original.to_json().encode()))
        self.assertEqual(original.input_digest, second.input_digest)
        self.assertEqual(len(bytes.fromhex(original.input_digest.removeprefix("sha256:"))), sha256().digest_size)
        detached = second.to_dict()
        detached.clear()
        self.assertEqual(original, second)

    def test_strict_input_rejects_ambiguous_or_unsupported_fields(self):
        spec = EXAMPLES["independent"]()
        for source in ('{"scope_id":"a","scope_id":"b"}', '{"a":1e0}', '{"a":NaN}', '{"a":-0}', b'\xff',
                       '{"scope_id":"\\ud800"}', json.dumps({**spec, "notes": "unsupported"})):
            with self.subTest(source=source), self.assertRaises(ValidationError):
                structural(source)
        with self.assertRaises(UnsupportedSchemaVersion):
            structural({**spec, "schema_version": "2.0.0"})
        with self.assertRaises(ResourceLimitError):
            structural(" " * 1_048_577)
        with self.assertRaises(ResourceLimitError):
            structural("[" * 99 + "0" + "]" * 99)

    def test_evidence_labels_never_verify_themselves(self):
        spec = EXAMPLES["dual_boundary"]()
        self.assertEqual(ENGINE.assess_structure(spec).to_dict()["evidence_conjunction"], "UNKNOWN_OR_NOT_ESTABLISHED")
        claim = ["structural", "availability", "quorum", "hardware", "uncertainty", "temporal", "recovery", "exposure"]
        spec["evidence"] = [{"claim": item, "status": "SATISFIED"} for item in claim]
        result = ENGINE.assess_structure(spec).to_dict()
        self.assertEqual(result["supplied_evidence_conjunction"], "SATISFIED")
        self.assertEqual(result["evidence_conjunction"], "UNKNOWN_OR_NOT_ESTABLISHED")
        self.assertTrue(all(row["verified_status"] == "UNKNOWN_OR_NOT_ESTABLISHED" for row in result["evidence"]))
        spec["evidence"] = [{"claim": "quorum", "status": "VIOLATED"}]
        self.assertEqual(ENGINE.assess_structure(spec).to_dict()["supplied_evidence_conjunction"], "VIOLATED")
        spec["evidence"].append({"claim": "quorum", "status": "SATISFIED"})
        with self.assertRaises(ValidationError):
            structural(spec)

    def test_result_rejects_inconsistent_or_false_assurance_states(self):
        result = ENGINE.assess_structure(EXAMPLES["dual_boundary"]()).to_dict()
        changed = deepcopy(result)
        changed["evidence_conjunction"] = "SATISFIED"
        with self.assertRaises(ValidationError):
            AssessmentResult.from_json(json.dumps(changed))
        changed = deepcopy(result)
        changed["structure"]["composite"] = changed["structure"]["governance"]["cut"]
        with self.assertRaises(ValidationError):
            AssessmentResult.from_json(json.dumps(changed))
        changed = ENGINE.assess_migration(MIGRATION["MODEL"], MIGRATION["TRAJECTORY"]).to_dict()
        changed["migration"]["J1"]["kind"] = "unknown"
        with self.assertRaises(ValidationError):
            AssessmentResult.from_json(json.dumps(changed))

    def test_engine_failure_and_identity_mismatch_are_explicit(self):
        spec = EXAMPLES["dual_boundary"]()
        with patch("crv._structure.bounded_cut", side_effect=TimeoutError("untrusted cause")):
            with self.assertRaisesRegex(ComputationError, "did not produce a usable result"):
                structural(spec)
        with patch("crv.api.compute_self_sha256", return_value=None):
            with self.assertRaisesRegex(ComputationError, "pinned source identity"):
                structural(spec)


if __name__ == "__main__":
    unittest.main()
