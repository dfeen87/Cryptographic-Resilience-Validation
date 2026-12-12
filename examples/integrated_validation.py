"""Phase 8F.1: registered synthetic cross-layer correspondence checks.

No network, wallet credentials, real outpoints or execution instructions.
All bridges below are explicit fixture translations, not general SDK adapters.
"""
from copy import deepcopy
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from runpy import run_path

from crv import ResilienceEngine, SDK_VERSION, ValidationError
from crv.dependencies import DependencyEvidenceEngine, evaluate_evidence
from crv.empirical import assess_regtest_wallet
from crv.exposure import CryptographicEvidence, ExposureEngine, ThreatModel, project_exposure
from crv.migration import MigrationReportingEngine
from crv.migration_strategies import MigrationStrategyEngine
from crv.migration_sensitivity import MigrationSensitivityEngine

HERE = Path(__file__).resolve().parent
ARCH = run_path(str(HERE / "dependency_evidence.py"))
WALLET = run_path(str(HERE / "utxo_exposure.py"))
SENS = run_path(str(HERE / "migration_sensitivity.py"))
STRUCT = ResilienceEngine()
EVIDENCE = DependencyEvidenceEngine()
MIGRATION = MigrationReportingEngine()
STRATEGIES = MigrationStrategyEngine()
SENSITIVITY = MigrationSensitivityEngine()
ZERO = {"schema_version":"1.0.0","contract":"adversarial_trajectory",
        "mode":"static","failure_budget":0,"math_irreversible":True}
OBJECTIVES = ("J1", "J2", "J3")


def digest_matches(document, field):
    payload = {k:v for k,v in document.items() if k != field}
    encoded = json.dumps(payload, sort_keys=True, separators=(",",":"), ensure_ascii=True).encode("ascii")
    assert document[field] == "sha256:" + sha256(encoded).hexdigest(), field


def unknown_metrics(report):
    m = report["assessment"]["migration"]
    assert all(m[k]["kind"] == "unknown" and "value" not in m[k] and "witness" not in m[k]
               for k in OBJECTIVES)
    assert report["witness_replays"] == []
    assert report["assessment"]["completeness"] == "unresolved"


def declared_snapshot(inv):
    """Translate only the registered common-adverse-outcome synthetic fixture."""
    assert ARCH["ASSUMPTION"] in inv["assumption_ids"]
    assert not any(k in inv for k in ("prior_failures","allowed_roots","unknown_root_scope"))
    assert inv["governance"]["coverage"] == inv["settlement"]["coverage"] == "declared_complete"
    def targets(boundary):
        return [list(t) for t in sorted({tuple(sorted(t)) for p in inv[boundary]["paths"] for t in p["targets"]})]
    gov, settle = targets("governance"), targets("settlement")
    return {"schema_version":"1.0.0","contract":"asset_migration","scope_id":inv["scope_id"],
            "assumption_ids":deepcopy(inv["assumption_ids"]),"graph":deepcopy(inv["graph"]),
            "dependency_coverage":inv["dependency_coverage"],"route_coverage":"declared_complete",
            "asset_coverage":"declared_complete","target_cut":2,
            "assets":[{"id":"synthetic-asset","value_sats":100,"governance_targets":gov,
                       "settlement_targets":settle}],
            "stages":[{"dwell_hours":h,"governance_targets":deepcopy(gov),"unresolved_sats":0}
                      for h in (0,4)]}


def architecture_case(name, arch, bundle, policy, content, expected, as_of=5):
    evaluated = evaluate_evidence(arch,bundle,as_of=as_of,content=content)
    inv = evaluated["dependency_inventory"]
    standalone = STRUCT.assess_structure(inv)
    receipt = EVIDENCE.assess(architecture=arch,evidence=bundle,uncertainty=policy,
                              as_of=as_of,content=content).to_dict()
    digest_matches(receipt,"receipt_digest")
    assert receipt["baseline_input_digest"] == standalone.input_digest
    assert receipt["evaluation"]["projected_coverage"] == inv["dependency_coverage"]
    assert receipt["operational_assurance"] == receipt["continuity_status"] == "not_established"
    for row in receipt["evaluation"]["evaluations"]:
        assert row["claim_status"] == row["source_authentication"] == row["independence_status"] == "not_established"
    gov = ARCH["exact_interval"](ARCH["result_for"](receipt,"governance"))
    settle = ARCH["exact_interval"](ARCH["result_for"](receipt,"settlement"))
    assert gov == expected and settle == (1,1)
    structural = standalone.to_dict()
    model = declared_snapshot(inv)
    migration = MIGRATION.assess(model,ZERO).to_dict()
    digest_matches(migration,"report_digest")
    assert migration["assessment"] == STRUCT.assess_migration(model,ZERO).to_dict()
    assert [r["tracked_sats"] for r in migration["timeline"]] == [100,100]
    if inv["dependency_coverage"] == "incomplete":
        assert structural["structure"]["composite"]["kind"] == "unknown"
        unknown_metrics(migration)
        outcome = "unknown"
    else:
        assert structural["structure"]["governance"]["cut"]["lower"]["value"] == gov[0]
        assert structural["structure"]["settlement"]["cut"]["lower"]["value"] == 1
        assert structural["structure"]["composite"]["lower"]["value"] == 1
        m = migration["assessment"]["migration"]
        assert tuple(m[k]["value"] for k in OBJECTIVES) == (1,4,400)
        outcome = "exact"
    return {"case_id":name,"governance_interval":list(gov),"declared_settlement_interval":list(settle),
            "projected_coverage":inv["dependency_coverage"],"migration_metric_status":outcome,
            "conditional_family_membership":"not_established",
            "evidence_receipt_digest":receipt["receipt_digest"],"migration_report_digest":migration["report_digest"]}


def architecture_checks():
    rows = [architecture_case(name,a,b,p,c,expected)
            for name,(a,b,p,c),expected in ARCH["cases"]()]
    assert len(rows) == 8
    assert rows[0]["governance_interval"] == [2,2] and rows[-1]["governance_interval"] == [3,3]
    assert sum(r["migration_metric_status"] == "unknown" for r in rows) == 1
    return rows


def evidence_controls():
    results = []
    for name in ("stale","corrupt-content","discrepancy","conflicting","missing-content"):
        a,b,p,c = ARCH["base"]()
        as_of = 11 if name == "stale" else 5
        if name == "corrupt-content":
            c["synthetic-evidence"] = b"mismatched synthetic bytes"
        elif name == "discrepancy":
            b["records"][0]["claim"] = "absent"
        elif name == "conflicting":
            other = deepcopy(b["records"][0])
            other.update(id="contradiction",claim="absent")
            b["records"].append(other)
            a["evidence_references"].append("contradiction")
        elif name == "missing-content":
            c = {}
        row = architecture_case(name,a,b,p,c,(2,2),as_of)
        # Missing content alone is not a coverage downgrade in the existing
        # contract; it also never establishes claim truth or independence.
        assert row["projected_coverage"] == ("declared_complete" if name=="missing-content" else "incomplete")
        assert row["migration_metric_status"] == ("exact" if name=="missing-content" else "unknown")
        results.append(row)
    return results


def expect_rejection(fn):
    try:
        fn()
    except ValidationError:
        return True
    raise AssertionError("Invalid cross-contract binding was accepted")


def wallet_checks():
    script = b"\x21"+WALLET["KEY"]+b"\xac"
    observation, raw = WALLET["make_observation"]([(script,123,"p2pk"),(script,77,"p2pk")])
    crypto = CryptographicEvidence(raw)
    threat = ThreatModel("hypothetical_secp256k1_dlp_break")
    exposed = ExposureEngine().assess_utxos(observation,evidence=crypto,threat_model=threat)
    measured = assess_regtest_wallet(observation,crypto,median_time_past=1000,threat_model=threat)
    e,m = exposed.to_dict(),measured.to_local_dict()
    digest_matches(e,"content_digest")
    digest_matches(m,"content_digest")
    assert e["source_observation_digest"] == m["provenance"]["observation_digest"] == observation.content_digest
    assert e["evidence_digest"] == m["provenance"]["evidence_digest"] == crypto.content_digest
    assert e["aggregate"]["observed_sats"] == m["analysis"]["denominators"]["observed_sats"] == 200
    assert e["aggregate"]["conditional_bounds"]["lower_sats"] == m["analysis"]["conditional"]["lower_sats"] == 200
    point = ("0"*63+"1",0)
    projection = project_exposure(exposed,outpoints=(point,))
    projected = projection.dependency_inventory()
    model = projection.migration_inventory(dwell_hours=(0,4),target_cut=2)
    assert model["graph"] == projected["graph"]
    assert model["assets"][0]["value_sats"] == 123
    assert [s["unresolved_sats"] for s in model["stages"]] == [77,77]
    report = MIGRATION.assess(model,ZERO)
    mr = report.to_dict()
    unknown_metrics(mr)
    assert [r["tracked_sats"] for r in mr["timeline"]] == [123,123]
    assert [r["unresolved_sats"] for r in mr["timeline"]] == [77,77]
    # Compare a deliberately explicit observation binding in the evidence API.
    a,b,p,c = ARCH["base"]()
    inv = a["inventory"]
    inv["graph"]["roots"].extend(projected["graph"]["roots"])
    inv["graph"]["components"].extend(projected["graph"]["components"])
    inv["assumption_ids"].extend(projected["assumption_ids"])
    inv["dependency_coverage"] = "incomplete"
    inv["settlement"] = projected["settlement"]
    a["root_categories"].append({"root_id":"secp256k1-dlp","category":"mathematical"})
    p["outcomes"][0]["path_ids"] = ["authorize",projected["settlement"]["paths"][0]["id"]]
    def bind(arch=a, policy=p, measurement=measured):
        return EVIDENCE.assess(architecture=arch,evidence=b,uncertainty=policy,as_of=5,content=c,
                               exposure=exposed,outpoints=(point,),measurement=measurement)
    bound = bind()
    d = bound.to_dict()
    assert d["exposure"]["source_digest"] == projection.source_digest == e["content_digest"]
    assert d["exposure"]["phase8c_outputs"][0]["value_sats"] == 123
    assert d["exposure"]["phase8c1_outputs"][0]["eligibility"] == m["outputs"][0]["eligibility"]
    assert d["exposure"]["empirical_digest"] == m["content_digest"]
    assert ARCH["exact_interval"](ARCH["result_for"](d,"settlement")) == (1,1)
    assert d["operational_assurance"] == "not_established"
    # Attempt to add a governance predicate to an observed settlement route.
    altered = deepcopy(a)
    altered["inventory"]["settlement"]["paths"][0]["targets"][0].append("signer-a")
    mismatch_route = expect_rejection(lambda: bind(arch=altered))
    # Attempt to add a completion incidence to a frozen observed component.
    altered_policy = deepcopy(p)
    component = projected["graph"]["components"][0]["id"]
    altered_policy["models"][0]["additional_incidence"].append(ARCH["edge"]("domain-a",component))
    frozen_route = expect_rejection(lambda: bind(policy=altered_policy))
    other_obs,other_raw = WALLET["make_observation"]([(script,123,"p2pk"),(script,77,"p2pk")],tip="b"*64)
    other_measurement = assess_regtest_wallet(other_obs,CryptographicEvidence(other_raw),
                                             median_time_past=1000,threat_model=threat)
    mismatched_snapshot = expect_rejection(lambda: bind(measurement=other_measurement))
    duplicate_selection = expect_rejection(lambda: project_exposure(exposed,outpoints=(point,point)))
    for summary in (exposed.redacted_summary(),measured.redacted_summary(),bound.redacted_summary(),report.redacted_summary()):
        serialized = json.dumps(summary)
        assert point[0] not in serialized and "value_sats" not in serialized and "sha256:" not in serialized
    return {"observed_sats":200,"selected_sats":123,"unselected_sats":77,
            "observed_exposure_lower_sats":200,"migration_metric_status":"unknown",
            "selected_declared_settlement_cut":1,"operational_assurance":"not_established",
            "rejected_controls":{"changed_route":mismatch_route,"frozen_component":frozen_route,
                                 "mismatched_snapshot":mismatched_snapshot,"duplicate_selection":duplicate_selection}}


def comparison_checks():
    study = SENS["budget_study"]()
    sensitivity = SENSITIVITY.assess(study).to_dict()
    digest_matches(sensitivity,"assessment_digest")
    models = {r["id"]:r["specification"] for r in study["strategies"]}
    cells = pairs = unknown_pairs = 0
    outputs = []
    for scenario in sensitivity["scenarios"]:
        t = scenario["trajectory"]
        family = {"schema_version":"1.0.0","contract":"migration_strategy_family",
                  "strategies":study["strategies"],"terminal_goals":study["terminal_goals"],"trajectory":t}
        assessed = STRATEGIES.assess(family).to_dict()
        digest_matches(assessed,"assessment_digest")
        assert assessed["assessment_digest"] == scenario["strategy_assessment_digest"]
        rows = {r["id"]:r for r in assessed["strategies"]}
        for cell in scenario["cells"]:
            name=cell["id"]
            report=MIGRATION.assess(models[name],t).to_dict()
            assert report == rows[name]["report"]
            assert report["assessment"] == STRUCT.assess_migration(models[name],t).to_dict()
            assert cell["report_digest"] == report["report_digest"]
            assert cell["input_digest"] == report["assessment"]["input_digest"]
            assert cell["metrics"] == {k:report["assessment"]["migration"][k] for k in OBJECTIVES}
            assert cell["goal_shortfall_sats"] == rows[name]["terminal"]["declared_goal_shortfall_sats"]
            assert cell["pending_sats"] == report["timeline"][-1]["pending_sats"]
            assert cell["unresolved_sats_by_stage"] == report["assessment"]["migration"]["unresolved_sats_by_stage"]
            cells += 1
        for key in ("objective","goal_aware"):
            assert scenario[key+"_frontier"] == {k:assessed[key+"_frontier"][k] for k in ("status","strategy_ids")}
        relations={(r["left_id"],r["right_id"]):r["relation"]
                   for r in assessed["objective_frontier"]["pairwise_relations"]}
        for left,right in combinations(sorted(models),2):
            pair=MIGRATION.compare(models[left],models[right],t).to_dict()
            assert pair["baseline_report"] == rows[left]["report"]
            assert pair["candidate_report"] == rows[right]["report"]
            digest_matches(pair,"comparison_digest")
            expected={"left_dominates":"baseline_dominates","right_dominates":"candidate_dominates",
                      "equal":"equal","tradeoff":"tradeoff"}.get(relations.get((left,right)),"unknown")
            assert pair["objective_relation"] == expected
            unknown_pairs += expected == "unknown"
            pairs += 1
        outputs.append({"scenario_id":scenario["id"],"objective_frontier":scenario["objective_frontier"],
                        "goal_aware_frontier":scenario["goal_aware_frontier"],
                        "unresolved_count":len(scenario["unresolved_strategy_ids"])})
    assert (cells,pairs,unknown_pairs)==(18,45,15)
    assert sensitivity["robust_unresolved_strategy_ids"] == ["unresolved"]
    return {"matched_cells":cells,"matched_pairwise_comparisons":pairs,"unknown_pairs":unknown_pairs,
            "scenarios":outputs,"sensitivity_digest":sensitivity["assessment_digest"]}


def run():
    result = {"profile":"phase8f1-integrated-cross-layer-v1","sdk_version":SDK_VERSION,
              "architectures":architecture_checks(),"evidence_controls":evidence_controls(),
              "wallet_projection":wallet_checks(),"comparisons":comparison_checks(),
              "limitations":["synthetic_only","fixture_specific_explicit_translation",
                             "conditional_models_not_operational_assurance",
                             "shared_solver_correspondence_not_independent_global_optimality"]}
    return result


if __name__=="__main__":
    print(json.dumps(run(),sort_keys=True,separators=(",",":"),ensure_ascii=True))
