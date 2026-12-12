"""Finite explicitly enumerated monotone completion families; no inferred facts."""
from itertools import combinations
from time import monotonic

from ._contract import canonical, normalize, read_document
from ._structure import Graph, bounded_cut, unknown, unique_rows, require_refs, union_families
from .exceptions import ComputationError, ResourceLimitError, ValidationError

MAX_MODELS = 16
MAX_SECONDS = 30
REFERENCE_ROOT_LIMIT = 8


def check_deadline(deadline):
    if monotonic() >= deadline:
        raise ResourceLimitError("Completion assessment duration limit exceeded")


def _edges(rows):
    return {(r["root_id"], r["component_id"]) for r in rows}


def complete_models(inventory, policy, *, frozen_components=frozenset()):
    """Only add listed roots/edges; fixed components, paths, prior and reductions."""
    base = Graph.load(inventory)
    if policy["scope_id"] != inventory["scope_id"]:
        raise ValidationError("Completion policy scope mismatch")
    require_refs([policy["assumption_id"]], inventory["assumption_ids"], "completion assumption")
    if "unknown_root_scope" in inventory:
        raise ValidationError("Explicit families cannot be combined with legacy one-root brackets")
    catalog = unique_rows(policy["new_roots"], "id")
    if set(catalog) & set(base.roots) or "crv-unknown-root" in catalog:
        raise ValidationError("Additional root IDs must be new and non-reserved")
    known = set(base.roots) | set(catalog)
    required, forbidden = (_edges(policy[key]) for key in ("required_incidence", "forbidden_incidence"))
    existing = {(root, name) for name, roots in base.deps.items() for root in roots}
    if required & forbidden or existing & forbidden:
        raise ValidationError("Inconsistent conditional incidence constraints")
    for root, component in required | forbidden:
        require_refs([root], known, "conditional root")
        require_refs([component], base.deps, "conditional component")
    prior = frozenset(inventory.get("prior_failures", []))
    allowed = frozenset(inventory.get("allowed_roots", base.roots))
    seen, used_catalog, models = set(), set(), []
    for name, row in sorted(unique_rows(policy["models"], "id").items()):
        additional = set(row["additional_roots"])
        require_refs(additional, catalog, "additional root catalog")
        used_catalog.update(additional)
        edges = _edges(row["additional_incidence"])
        if edges & existing:
            raise ValidationError("Completion incidence must be genuinely additional")
        for root, component in edges:
            require_refs([root], set(base.roots) | additional, "completion root")
            require_refs([component], base.deps, "completion component")
            if component in frozen_components:
                raise ValidationError("Completion cannot alter observed settlement components")
        if additional - {r for r, _ in edges}:
            raise ValidationError("Additional roots must affect a declared component")
        if not required <= existing | edges or forbidden & (existing | edges):
            raise ValidationError("Completion violates explicitly declared incidence constraints")
        fingerprint = (frozenset(additional), frozenset(edges))
        if fingerprint in seen:
            raise ValidationError("Duplicate semantic completion model")
        seen.add(fingerprint)
        model = read_document(inventory, "dependency_inventory")
        model["graph"]["roots"].extend({"id": r, "stratum": catalog[r]["stratum"]} for r in sorted(additional))
        for component in model["graph"]["components"]:
            component["roots"].extend(sorted(r for r, c in edges if c == component["id"]))
        model["allowed_roots"] = sorted(allowed | {r for r in additional if catalog[r]["admissible"]})
        model = normalize(read_document(model, "dependency_inventory"))
        Graph.load(model)
        models.append((name, model, prior, frozenset(model["allowed_roots"])))
    if used_catalog != set(catalog):
        raise ValidationError("Unused additional-root catalog entry")
    return models


def declared_outcomes(inventory, policy):
    """Explicit path groups; no implicit union of different adverse outcomes."""
    graph = Graph.load(inventory)
    paths, coverage, result = {}, {}, []
    for boundary in ("governance", "settlement"):
        item = inventory[boundary]
        names = sorted(path["id"] for path in item["paths"])
        for path in item["paths"]:
            paths[path["id"]] = graph.family(path["targets"])
            coverage[path["id"]] = item["coverage"]
        result.append((boundary, boundary, names, item["coverage"],
                       union_families(paths[name] for name in names)))
    names = {"governance", "settlement"}
    for name, row in sorted(unique_rows(policy["outcomes"], "id").items()):
        if name in names:
            raise ValidationError("Outcome IDs must be globally unique")
        names.add(name)
        require_refs([row["assumption_id"]], inventory["assumption_ids"], "outcome assumption")
        selected = sorted(row["path_ids"])
        require_refs(selected, paths, "outcome paths")
        if row["kind"] in ("recovery", "containment"):
            governance_paths = {p["id"] for p in inventory["governance"]["paths"]}
            require_refs(selected, governance_paths, "governance outcome paths")
        # An explicitly selected subset is never claimed to exhaust real routes.
        result.append((name, row["kind"], selected, "incomplete",
                       union_families(paths[p] for p in selected)))
    return result


def reference_cut(model, targets, prior, allowed, deadline):
    """Independent enumeration from raw incidence and directed reduction edges."""
    usable = sorted(allowed - prior)
    if len(usable) > REFERENCE_ROOT_LIMIT:
        return "not_run_root_limit", None
    deps = {row["id"]: set(row["roots"]) for row in model["graph"]["components"]}
    edges = [(r["source"], r["target"]) for r in model["graph"].get("reductions", [])]
    for k in range(len(usable) + 1):
        check_deadline(deadline)
        for subset in combinations(usable, k):
            broken = set(prior) | set(subset)
            while True:
                expanded = broken | {b for a, b in edges if a in broken}
                if expanded == broken:
                    break
                broken = expanded
            if any(all(deps[c] & broken for c in target) for target in targets):
                return "evaluated", k
    return "evaluated", None


def _number(bound):
    return float("inf") if bound["kind"] == "infinite" else bound["value"]


def _bound(value):
    return {"kind": "infinite"} if value == float("inf") else {"kind": "finite", "value": value}


def _verify_witness(model, targets, prior, allowed, cut):
    if "witness" not in cut:
        return
    witness = cut["witness"]
    if len(set(witness)) != len(witness) or not set(witness) <= allowed - prior:
        raise ComputationError("Invalid residual cut witness")
    broken = set(prior) | set(witness)
    edges = [(r["source"], r["target"]) for r in model["graph"].get("reductions", [])]
    while True:
        expanded = broken | {b for a, b in edges if a in broken}
        if expanded == broken:
            break
        broken = expanded
    deps = {r["id"]: set(r["roots"]) for r in model["graph"]["components"]}
    if not any(all(deps[c] & broken for c in target) for target in targets):
        raise ComputationError("Cut witness does not compromise the declared outcome")


def assess_family(inventory, policy, models, deadline):
    results = []
    for name, kind, paths, coverage, targets in declared_outcomes(inventory, policy):
        cuts = []
        for model_id, model, prior, allowed in models:
            check_deadline(deadline)
            if coverage == "out_of_scope":
                cut, verified = unknown("out_of_scope"), "not_applicable"
            else:
                cut = bounded_cut(Graph.load(model).spec(targets), prior, allowed)
                _verify_witness(model, targets, prior, allowed, cut)
                status, exact = reference_cut(model, targets, prior, allowed, deadline)
                verified = status
                if status == "evaluated":
                    value = float("inf") if exact is None else exact
                    if not _number(cut["lower"]) <= value <= _number(cut["upper"]):
                        raise ComputationError("Independent reference disagrees with cut interval")
                    verified = "contained_exact" if cut["kind"] == "bounded" else "matched_exact"
            cuts.append({"model_id": model_id, "cut": cut, "reference_check": verified})
        if coverage == "out_of_scope":
            interval = {"kind": "unknown", "budget_status": "not_assessed"}
        else:
            lows = [_number(row["cut"]["lower"]) for row in cuts]
            highs = [_number(row["cut"]["upper"]) for row in cuts]
            lower, upper = min(lows), max(highs)
            min_upper, max_lower = min(highs), max(lows)
            budget = policy["adversarial_budget"]
            interval = {"kind": "exact_extrema" if lower == min_upper and max_lower == upper else "bounded_extrema",
                        "lower": _bound(lower), "upper": _bound(upper),
                        "minimum_upper": _bound(min_upper), "maximum_lower": _bound(max_lower),
                        "budget_status": "all_within" if upper <= budget else
                                         "all_exceed" if lower > budget else "mixed_or_unresolved"}
        results.append({"id": name, "kind": kind, "path_ids": paths,
                        "coverage": coverage, "scope": "fixed_declared_paths_only",
                        "cuts": cuts, "conditional_interval": interval})
    check_deadline(deadline)
    return results
