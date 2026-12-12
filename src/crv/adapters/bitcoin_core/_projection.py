"""Associate an observed outpoint with an explicit caller-declared model route."""

from dataclasses import dataclass, field
import re

from ..._contract import Document, Input, canonical, read_document
from ..._structure import Graph, require_refs, unique_rows
from ...exceptions import ResourceLimitError, ValidationError
from ._observation import WalletObservation
from ._rpc import HEX_32, MAX_VOUT

_ID = re.compile(r"[A-Za-z][A-Za-z0-9._-]{0,39}")


@dataclass(frozen=True)
class OutputBinding:
    """Link a declared settlement path to an observed outpoint and an assumption ID."""

    txid: str = field(repr=False)
    vout: int = field(repr=False)
    path_id: str
    assumption_id: str

    def __post_init__(self):
        if (type(self.txid) is not str or not HEX_32.fullmatch(self.txid)
                or type(self.vout) is not int or not 0 <= self.vout <= MAX_VOUT):
            raise ValidationError("Invalid Bitcoin Core projection outpoint")
        if any(type(value) is not str or not _ID.fullmatch(value) for value in (self.path_id, self.assumption_id)):
            raise ValidationError("Invalid Bitcoin Core projection route or assumption ID")


@dataclass(frozen=True, init=False)
class DependencyProjection:
    """A partial AssessmentSource with local observation identity and caller bindings."""

    observation: WalletObservation = field(repr=False)
    bindings: tuple[OutputBinding, ...] = field(repr=False)
    _inventory: str = field(repr=False)

    @property
    def observation_digest(self) -> str:
        return self.observation.content_digest

    def dependency_inventory(self) -> Document:
        """Return a detached Phase 8A inventory suitable for an explicit model assessment."""
        return read_document(self._inventory, "dependency_inventory")


def project_dependency_inventory(
    observation: WalletObservation, specification: Input, *, bindings: tuple[OutputBinding, ...] = (),
) -> DependencyProjection:
    """Project declared targets while preserving unresolved scope and the original observation."""
    if type(observation) is not WalletObservation or type(bindings) is not tuple:
        raise ValidationError("An observation and an immutable sequence of output bindings are required")
    if len(bindings) > 8:
        raise ResourceLimitError("Projection exceeds the Phase 8A settlement path limit")
    if any(type(binding) is not OutputBinding for binding in bindings):
        raise ValidationError("Invalid output binding")
    inventory = read_document(specification, "dependency_inventory")
    graph = Graph.load(inventory)
    governance = unique_rows(inventory["governance"]["paths"], "id")
    settlement = unique_rows(inventory["settlement"]["paths"], "id")
    if set(governance) & set(settlement):
        raise ValidationError("Projection path identifiers must be globally unique")
    for boundary in (inventory["governance"], inventory["settlement"]):
        if boundary["coverage"] == "out_of_scope" and boundary["paths"]:
            raise ValidationError("Out-of-scope projection boundaries cannot carry paths")
        for path in boundary["paths"]:
            graph.family(path["targets"])
    require_refs(inventory.get("allowed_roots", ()), graph.roots, "projection admissible roots")
    require_refs(inventory.get("prior_failures", ()), graph.roots, "projection prior failures")
    require_refs(inventory.get("unknown_root_scope", ()), graph.deps, "projection uncertainty scope")

    path_ids = {binding.path_id for binding in bindings}
    if len(path_ids) != len(bindings) or path_ids != settlement.keys():
        raise ValidationError("Every declared settlement path needs exactly one explicit output binding")
    outputs = {(row["txid"], row["vout"]): row for row in observation.to_dict()["content"]["outputs"]}
    for binding in bindings:
        require_refs([binding.assumption_id], inventory["assumption_ids"], "projection assumptions")
        output = outputs.get((binding.txid, binding.vout))
        if output is None or output["script_family"] == "unknown" or not settlement[binding.path_id]["targets"]:
            raise ValidationError("Projection requires a classified observed output and an explicit compromise target")

    inventory["dependency_coverage"] = "incomplete"
    if inventory["settlement"]["coverage"] != "out_of_scope":
        inventory["settlement"]["coverage"] = "incomplete"

    result = object.__new__(DependencyProjection)
    object.__setattr__(result, "observation", observation)
    object.__setattr__(result, "bindings", tuple(sorted(bindings, key=lambda item: item.path_id)))
    object.__setattr__(result, "_inventory", canonical(inventory))
    return result
