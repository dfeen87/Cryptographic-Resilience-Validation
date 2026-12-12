"""Compile validated incidence into residual cut problems."""

from dataclasses import dataclass
from itertools import combinations

from appendix_bcd_validation_engine import HypergraphSpec, solve_min_cut_id_mhs

from .exceptions import ValidationError

UNKNOWN_ROOT = "crv-unknown-root"
SEARCH_LIMIT = 2_048
Target = frozenset[str]
Family = tuple[Target, ...]


def unique_rows(rows: list, field: str) -> dict:
    indexed = {row[field]: row for row in rows}
    if len(indexed) != len(rows):
        raise ValidationError(f"Duplicate {field} in model records")
    return indexed


def require_refs(values, available, label: str) -> None:
    if set(values).difference(available):
        raise ValidationError(f"Unknown reference in {label}")


@dataclass
class Graph:
    roots: dict[str, str]
    deps: dict[str, frozenset[str]]
    reductions: dict[str, frozenset[str]]
    scope: str

    @classmethod
    def load(cls, document: dict) -> "Graph":
        data = document["graph"]
        roots = {name: row["stratum"] for name, row in unique_rows(data["roots"], "id").items()}
        deps = {name: frozenset(row["roots"]) for name, row in unique_rows(data["components"], "id").items()}
        if UNKNOWN_ROOT in roots:
            raise ValidationError("Root identifier reserved for the uncertainty model")
        for dependencies in deps.values():
            require_refs(dependencies, roots, "component incidence")
        edges: dict[str, set[str]] = {}
        for row in data.get("reductions", []):
            a, b = row["source"], row["target"]
            if roots.get(a) != "math" or roots.get(b) != "math":
                raise ValidationError("Reduction endpoints must reference declared mathematical roots")
            require_refs([row["assumption_id"]], document["assumption_ids"], "reduction assumptions")
            successors = edges.setdefault(a, set())
            if b in successors:
                raise ValidationError("Duplicate mathematical reduction edge")
            successors.add(b)
        return cls(roots, deps, {key: frozenset(value) for key, value in edges.items()}, document["scope_id"])

    def family(self, targets: list[list[str]]) -> Family:
        family = tuple(frozenset(target) for target in targets)
        if len(set(family)) != len(family):
            raise ValidationError("Duplicate compromise target")
        for target in family:
            require_refs(target, self.deps, "target components")
        return family

    def spec(self, family: Family) -> HypergraphSpec:
        return HypergraphSpec(self.scope, self.roots, self.deps, family, self.reductions)

    def augmented(self, radius: frozenset[str]) -> "Graph":
        return Graph({**self.roots, UNKNOWN_ROOT: "infra"},
                     {name: deps | {UNKNOWN_ROOT} if name in radius else deps
                      for name, deps in self.deps.items()}, self.reductions, self.scope)


def union_families(families) -> Family:
    return tuple(dict.fromkeys(target for family in families for target in family))


def finite(value: int) -> dict:
    return {"kind": "finite", "value": value}


def infinite() -> dict:
    return {"kind": "infinite"}


def unknown(reason: str) -> dict:
    return {"kind": "unknown", "reason": reason, "completeness": "unresolved"}


def _infinite_cut(reason: str) -> dict:
    return {"kind": "infinite", "reason": reason, "lower": infinite(),
            "upper": infinite(), "completeness": "complete"}


def _finite_cut(lower: int, witness: tuple[str, ...]) -> dict:
    exact = lower == len(witness)
    return {
        "kind": "exact" if exact else "bounded",
        "lower": finite(lower), "upper": finite(len(witness)), "witness": list(witness),
        "witness_type": "minimum_cardinality" if exact else "feasible_upper_bound",
        "completeness": "complete" if exact else "search_budget_reached",
    }


def bounded_cut(spec: HypergraphSpec, failed: frozenset[str], allowed: frozenset[str]) -> dict:
    """Phase 7C cardinality layers with frozen reduction closure and residual incidence."""
    if not spec.targets:
        return _infinite_cut("empty_target_family")
    if len(allowed - failed) <= 8:
        result = solve_min_cut_id_mhs(spec, failed, allowed)
        if result.kappa is None:
            return _infinite_cut("unreachable_targets")
        return _finite_cut(result.kappa, result.witnesses[0])

    already_hit = spec.blast_radius(failed)
    remaining = [target - already_hit for target in spec.targets]
    if any(not target for target in remaining):
        return _finite_cut(0, ())
    bits = {name: 1 << index for index, name in enumerate(sorted(set().union(*remaining)))}
    masks = [sum(bits[name] for name in target) for target in remaining]
    impacts = []
    possible = 0
    for root in sorted(allowed - failed):
        footprint = sum(bits[name] for name in spec.blast_radius([root]) if name in bits)
        if footprint:
            impacts.append((root, footprint))
            possible |= footprint
    feasible = [mask for mask in masks if mask & possible == mask]
    if not feasible:
        return _infinite_cut("unreachable_targets")

    def greedy(mask: int) -> tuple[str, ...]:
        roots = []
        while mask:
            root, footprint = max(impacts, key=lambda pair: (pair[1] & mask).bit_count())
            roots.append(root)
            mask &= ~footprint
        return tuple(sorted(roots))

    witness = min((greedy(mask) for mask in feasible), key=lambda roots: (len(roots), roots))
    examined = 0
    for cardinality in range(1, len(witness)):
        for candidates in combinations(impacts, cardinality):
            if examined == SEARCH_LIMIT:
                return _finite_cut(cardinality, witness)
            examined += 1
            cover = 0
            for _, footprint in candidates:
                cover |= footprint
            if any(mask & cover == mask for mask in feasible):
                return _finite_cut(cardinality, tuple(root for root, _ in candidates))
    return _finite_cut(len(witness), witness)


def assess(document: dict) -> tuple[dict, str, list[str]]:
    graph = Graph.load(document)
    failed = frozenset(document.get("prior_failures", ()))
    allowed = frozenset(document.get("allowed_roots", graph.roots))
    require_refs(failed | allowed, graph.roots, "prior or admissible roots")
    dependencies_complete = document["dependency_coverage"] == "declared_complete"
    limits = ["availability_unevaluated", "physical_independence_unestablished"]
    boundary_results = {}
    families = {}
    incomplete = False
    bounded = False
    path_ids: set[str] = set()
    for key in ("governance", "settlement"):
        item = document[key]
        coverage = item["coverage"]
        paths = unique_rows(item["paths"], "id")
        if path_ids.intersection(paths):
            raise ValidationError("Authorization path identifiers must be globally unique")
        path_ids.update(paths)
        if coverage == "out_of_scope" and paths:
            raise ValidationError("Out-of-scope boundaries cannot declare paths")
        family_by_path = {name: graph.family(path["targets"]) for name, path in paths.items()}
        family = families[key] = union_families(family_by_path.values())
        path_cuts = [{"id": name, "cut": bounded_cut(graph.spec(path_family), failed, allowed)}
                     for name, path_family in sorted(family_by_path.items())]
        reason = ("out_of_scope" if coverage == "out_of_scope" else
                  "coverage_incomplete" if coverage == "incomplete" or not dependencies_complete else None)
        declared = (unknown("out_of_scope") if coverage == "out_of_scope"
                    else bounded_cut(graph.spec(family), failed, allowed))
        boundary_results[key] = {"coverage": coverage, "cut": unknown(reason) if reason else declared,
                                 "declared_cut": declared, "paths": path_cuts}
        incomplete |= reason is not None
        bounded |= declared["kind"] == "bounded" or any(row["cut"]["kind"] == "bounded" for row in path_cuts)

    family = union_families(families.values())
    composite = (unknown("coverage_incomplete") if incomplete
                 else bounded_cut(graph.spec(family), failed, allowed))
    output = {**boundary_results, "composite": composite, "unit": "initiating_roots"}
    if incomplete:
        limits.append("omitted_dependencies_or_routes")
    if "unknown_root_scope" in document:
        radius = frozenset(document["unknown_root_scope"])
        require_refs(radius, graph.deps, "unknown root scope")
        limits.append("outside_one_root_completion")
        known = bounded_cut(graph.spec(family), failed, allowed)
        augmented = graph.augmented(radius)
        added = {UNKNOWN_ROOT} if radius else set()
        aug = bounded_cut(augmented.spec(family), failed, allowed | added)
        uncertainty = {"status": "unknown" if incomplete else "bounded", "known": known, "augmented": aug}
        if radius:
            uncertainty["added_root"] = UNKNOWN_ROOT
        if not incomplete:
            uncertainty.update(lower=aug["lower"], upper=known["upper"],
                               single_root_excluded=not any(
                                   target <= graph.spec(family).blast_radius(failed) | radius for target in family
                               ))
        output["uncertainty"] = uncertainty
        bounded |= known["kind"] == "bounded" or aug["kind"] == "bounded"
    bounded |= composite["kind"] == "bounded"
    return output, "unresolved" if incomplete else "bounded" if bounded else "complete", limits
