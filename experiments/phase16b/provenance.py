"""Documentary reconciliation and replay-receipt validation."""
from hashlib import sha256
import json
from pathlib import Path

PARENT = "0098cac640583221e8a9f63c2fc6cdd520464d07"
MASTER = "PHASE14_COMPUTATIONAL_QUALIFICATION_RESULTS.json"
RAW = "PHASE14_RAW_RECORDS.json"
DOCUMENT_DIGESTS = {
    MASTER: "97a361f2187bc96e2003ea057cb82a8586790a3e2be73d1118cbd3f001af8ef3",
    RAW: "cc2e7212c47e640eab8faae77a83967d9a528dc8b0dee8c2998e5fe5189d4a3f",
}
CAMPAIGNS = {
    "A":"containment", "B":"quotient", "C":"verification", "D":"quorums",
    "E":"maintenance", "F":"reactive", "G":"optimization", "H":"entropy",
}
COUNT_FIELDS = ("instances_executed","comparisons_performed","agreements","discrepancies",
                "infeasible_instances")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_receipt(directory, name, expected):
    source = directory / name
    if not source.is_file():
        return "source_absent"
    if digest(source) != expected:
        return "source_digest_mismatch"
    receipt = directory / (name + ".receipt.json")
    if not receipt.is_file():
        return "execution_receipt_absent"
    data = json.loads(receipt.read_text())
    if (data.get("source_sha256") != expected or data.get("exit_code") != 0
            or not data.get("command") or not data.get("runtime_version")
            or not data.get("complete_input_manifest") or not data.get("run_commit")):
        return "incomplete_execution_receipt"
    for field in ("stdout","stderr","results"):
        artifact = directory / f"{name}.{field}"
        if not artifact.is_file() or digest(artifact) != data.get(field + "_sha256"):
            return "execution_artifact_missing_or_mismatched"
    # A complete matching receipt can be inspected, but this validator cannot
    # independently certify who ran it or regenerate inputs from a digest.
    return "receipt_matches_supplied_artifacts"


def extract(directory):
    digests = {name:digest(directory/name) for name in DOCUMENT_DIGESTS}
    if digests != DOCUMENT_DIGESTS:
        raise ValueError("historical source-document digest mismatch")
    master, raw = (json.loads((directory/name).read_text()) for name in (MASTER,RAW))
    a = master["experiment_configuration"]["reconciled_per_campaign_counts"]
    b = raw["reconciled_campaign_counts"]
    if a != b or set(a) != set(CAMPAIGNS):
        raise ValueError("historical campaign count discrepancy")
    sources = master["reproducibility"]["sha256_digests_excluding_self"]
    raw_witness = raw["campaign_c_records"]["explicit_partial_match_interleaving_witness"]
    return {"document_digests": digests,
            "per_campaign": {key:{field:values[field] for field in COUNT_FIELDS}
                             for key,values in a.items()},
            "source_digests_reported": sources,
            "u1a": raw["campaign_a_records"]["u1a_false_positive_witnesses"],
            "partial_match": raw_witness,
            "window_sidecar":{"ref": PARENT, "section":"Phase 16A IV.1 X13",
                             "windows":[[0],[0],[],[]]}}


def reconcile(snapshot, directory=None):
    per = snapshot["per_campaign"]
    if snapshot["document_digests"] != DOCUMENT_DIGESTS or set(per) != set(CAMPAIGNS):
        raise ValueError("unexpected documentary snapshot")
    for row in per.values():
        if any(type(row[k]) is not int or row[k] < 0 for k in COUNT_FIELDS):
            raise ValueError("invalid historical count")
        if row["agreements"] + row["discrepancies"] != row["comparisons_performed"]:
            raise ValueError("historical counts do not sum")
    totals = {key:sum(row[key] for row in per.values()) for key in COUNT_FIELDS}
    receipts = {}
    for key, suffix in CAMPAIGNS.items():
        name = f"campaign_{key.lower()}_{suffix}.py"
        receipts[key] = ("no_replay_bundle" if directory is None else
                         check_receipt(directory,name,snapshot["source_digests_reported"][name]))
    return {"reported_totals": totals, "campaigns": per, "replay_receipts": receipts,
            "seven_campaign_reported_scope": totals["comparisons_performed"]-per["F"]["comparisons_performed"],
            "seven_campaign_independent_authentication": "pending",
            "F_original_replay": "outstanding", "F_reported_comparisons": per["F"]["comparisons_performed"],
            "A_counter_attribution": "unresolved",
            "A_counter_difference": 4676 - (per["A"]["comparisons_performed"]-per["A"]["instances_executed"]),
            "interim_E": {"comparisons":9204,"agreements":9145,"discrepancies":59},
            "historical_substitute_EGH_reported":61235}
