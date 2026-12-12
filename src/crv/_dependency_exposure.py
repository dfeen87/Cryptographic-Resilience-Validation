"""Read-only binding to explicitly selected Phase 8C/8C.1 wallet observations."""
from ._contract import canonical, read_document
from .exceptions import ValidationError
from .exposure import ExposureInventory, project_exposure
from .exposure._evidence import json_digest
from .empirical import WalletMeasurement


def bind_exposure(inventory, exposure, outpoints, measurement=None):
    if type(exposure) is not ExposureInventory:
        raise ValidationError("Expected a Phase 8C exposure inventory")
    projection = project_exposure(exposure, outpoints=outpoints)
    projected = projection.dependency_inventory()
    data = exposure.to_dict()
    roots = {r["id"]: r["stratum"] for r in inventory["graph"]["roots"]}
    if roots.get("secp256k1-dlp") != "math":
        raise ValidationError("Observed routes require the shared mathematical root")
    if not set(projected["assumption_ids"]) <= set(inventory["assumption_ids"]):
        raise ValidationError("Observed exposure assumption must be explicit")
    if inventory["settlement"]["coverage"] != "incomplete":
        raise ValidationError("Observed settlement routes require incomplete coverage")
    if inventory["dependency_coverage"] != "incomplete":
        raise ValidationError("Observed exposure projection is incomplete")
    actual = {r["id"]: set(r["roots"]) for r in inventory["graph"]["components"]}
    fixed = {r["id"]: set(r["roots"]) for r in projected["graph"]["components"]}
    if any(actual.get(name) != roots for name, roots in fixed.items()):
        raise ValidationError("Declared observed-route incidence must match exposure projection")
    # The observed route predicates must not gain off-chain governance constraints.
    def paths(value):
        return {p["id"]: {frozenset(t) for t in p["targets"]} for p in value["settlement"]["paths"]}
    if paths(inventory) != paths(projected):
        raise ValidationError("Declared settlement paths must match selected observed routes")
    selected = {(txid, vout) for txid, vout, _ in projection.bindings}
    rows = sorted((r for r in data["outputs"] if (r["txid"], r["vout"]) in selected),
                  key=lambda r: (r["txid"], r["vout"]))
    result = {"source_digest": projection.source_digest,
              "bindings": [{"txid": txid, "vout": vout, "alias": alias}
                           for txid, vout, alias in projection.bindings],
              "phase8c_outputs": rows}
    if measurement is not None:
        if type(measurement) is not WalletMeasurement:
            raise ValidationError("Expected a Phase 8C.1 wallet measurement")
        measured = read_document(measurement.to_local_dict(), "empirical_exposure_report")
        payload = {k: v for k, v in measured.items() if k != "content_digest"}
        if json_digest(payload) != measured["content_digest"]:
            raise ValidationError("Empirical measurement digest mismatch")
        provenance = measured["provenance"]
        if (provenance["observation_digest"] != data["source_observation_digest"]
                or provenance["evidence_digest"] != data["evidence_digest"]
                or measured["threat_model"] != data["threat_model"]
                or measured["context"]["network"] != data["network"]):
            raise ValidationError("Empirical measurement does not match exposure inputs")
        observed = {(r["txid"], r["vout"]): r for r in measured["outputs"]}
        if not selected <= observed.keys():
            raise ValidationError("Empirical measurement lacks selected outputs")
        for row in rows:
            peer = observed[(row["txid"], row["vout"])]
            if any(peer.get(k) != row[k] for k in ("value_sats", "confirmations", "state", "script_family")):
                raise ValidationError("Empirical and exposure output identity/value mismatch")
            if len(peer["routes"]) != len(row["routes"]) or any(
                {k: v for k, v in p.items() if k not in ("publication", "conditional_crypto_exposure",
                                                        "observable_temporal_gate")} != r
                for p, r in zip(peer["routes"], row["routes"])
            ):
                raise ValidationError("Empirical and exposure route observations differ")
        result["empirical_digest"] = measured["content_digest"]
        result["phase8c1_outputs"] = [observed[(r["txid"], r["vout"])] for r in rows]
    return result, frozenset(fixed)
