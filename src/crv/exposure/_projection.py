"""Explicitly scoped projection of established public routes into partial CRV models."""

from dataclasses import dataclass, field

from .._contract import Document, canonical, read_document
from ..exceptions import ResourceLimitError, ValidationError
from ._evidence import THREAT_QUANTUM
from ._inventory import ExposureInventory


@dataclass(frozen=True)
class ExposureProjection:
    """Preserve outpoint identity separately from the Phase 8A model aliases."""

    source_digest: str
    bindings: tuple[tuple[str, int, str], ...] = field(repr=False)
    _structure: str = field(repr=False)
    _assets: tuple[tuple[str, int, tuple[tuple[str, ...], ...]], ...] = field(repr=False)
    _unselected_sats: int = field(repr=False)

    def dependency_inventory(self) -> Document:
        return read_document(self._structure, "dependency_inventory")

    def migration_inventory(self, *, dwell_hours: tuple[int, ...], target_cut: int) -> Document:
        """Project a fixed declared snapshot schedule with unchanged predicates and incomplete scope."""
        if type(dwell_hours) is not tuple or not 2 <= len(dwell_hours) <= 8:
            raise ValidationError("Supply two to eight explicit stage durations")
        inventory = self.dependency_inventory()
        model = {
            "schema_version": "1.0.0", "contract": "asset_migration", "scope_id": inventory["scope_id"],
            "assumption_ids": inventory["assumption_ids"], "graph": inventory["graph"], "target_cut": target_cut,
            "dependency_coverage": "incomplete", "route_coverage": "incomplete", "asset_coverage": "incomplete",
            "stages": [{"dwell_hours": hours, "governance_targets": [], "unresolved_sats": self._unselected_sats}
                       for hours in dwell_hours],
            "assets": [{"id": alias, "value_sats": sats, "governance_targets": [],
                        "settlement_targets": [list(target) for target in targets]}
                       for alias, sats, targets in self._assets],
        }
        return read_document(model, "asset_migration")


def project_exposure(inventory: ExposureInventory, *, outpoints: tuple[tuple[str, int], ...]) -> ExposureProjection:
    """Project selected observed outputs under the declared hypothetical DLP assumption."""
    if type(inventory) is not ExposureInventory or type(outpoints) is not tuple or not outpoints:
        raise ValidationError("Select observed outpoints explicitly for exposure projection")
    if len(outpoints) > 8:
        raise ResourceLimitError("Exposure projection permits at most eight explicit outpoints")
    data = inventory.to_dict()
    if data["threat_model"] != THREAT_QUANTUM:
        raise ValidationError("Exposure projection requires the hypothetical DLP threat model")
    indexed = {(row["txid"], row["vout"]): row for row in data["outputs"]}
    selected = set()
    for point in outpoints:
        if (type(point) is not tuple or len(point) != 2 or type(point[0]) is not str
                or type(point[1]) is not int or point not in indexed or point in selected):
            raise ValidationError("Projection requires unique, observed outpoint identities")
        selected.add(point)
    root = "secp256k1-dlp"
    model = {"schema_version": "1.0.0", "contract": "dependency_inventory", "scope_id": "partial-exposure",
             "assumption_ids": ["hypothetical-shared-secp256k1-dlp-break"],
             "dependency_coverage": "incomplete", "graph": {"roots": [{"id": root, "stratum": "math"}], "components": []},
             "governance": {"coverage": "out_of_scope", "paths": []},
             "settlement": {"coverage": "incomplete", "paths": []}}
    bindings, assets = [], []
    for index, point in enumerate(sorted(selected), 1):
        row = indexed[point]
        alias = f"output-{index}"
        bindings.append((*point, alias))
        targets = []
        for number, route in enumerate(row["routes"], 1):
            if route["threshold"] and route["public_key_count"] >= route["threshold"] and "locktime" not in route:
                component = f"{alias}-route-{number}"
                model["graph"]["components"].append({"id": component, "roots": [root]})
                targets.append((component,))
        if targets:
            model["settlement"]["paths"].append({"id": alias, "targets": [list(target) for target in targets]})
        assets.append((alias, row["value_sats"], tuple(targets)))
    unselected = data["aggregate"]["observed_sats"] - sum(item[1] for item in assets)
    model = read_document(model, "dependency_inventory")
    return ExposureProjection(data["content_digest"], tuple(bindings), canonical(model), tuple(assets), unselected)
