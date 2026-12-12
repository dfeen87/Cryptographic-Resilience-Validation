"""Phase 8D.1: local dependency declarations and bounded evidence evaluation.

The existing dependency_inventory is the only structural graph representation.
Content checks never establish the truth or independence of architectural claims.
"""
from hashlib import sha256
from hmac import compare_digest
from typing import Mapping

from ._contract import Input, Document, MAX_JSON_BYTES, normalize, read_document
from ._structure import Graph, unique_rows, require_refs
from .exceptions import ResourceLimitError, ValidationError

MAX_EVIDENCE_RECORDS = 128
MAX_EVIDENCE_BYTES = MAX_JSON_BYTES
MAX_TIME = 253402300799


def validate_architecture(value: Input) -> Document:
    """Validate a detached architecture envelope and all graph cross-references."""
    doc = read_document(value, "authorization_architecture")
    inv = read_document(doc["inventory"], "dependency_inventory")
    graph = Graph.load(inv)
    categories = unique_rows(doc["root_categories"], "root_id")
    if set(categories) != set(graph.roots):
        raise ValidationError("Root categories must cover exactly the declared roots")
    require_refs(inv.get("prior_failures", []) + inv.get("allowed_roots", []),
                 graph.roots, "admissible or prior roots")
    require_refs(inv.get("unknown_root_scope", []), graph.deps, "unknown root scope")
    unique_rows(inv.get("evidence", []), "claim")
    path_ids = set()
    for boundary in ("governance", "settlement"):
        item = inv[boundary]
        paths = unique_rows(item["paths"], "id")
        if path_ids.intersection(paths):
            raise ValidationError("Authorization path identifiers must be globally unique")
        path_ids.update(paths)
        if item["coverage"] == "out_of_scope" and paths:
            raise ValidationError("Out-of-scope boundaries cannot declare paths")
        for path in paths.values():
            graph.family(path["targets"])
    for row in unique_rows(doc["unresolved_dependencies"], "id").values():
        require_refs([row["component_id"]], graph.deps, "unresolved component")
        if "root_id" in row:
            require_refs([row["root_id"]], graph.roots, "unresolved root")
    if doc["unresolved_dependencies"] and inv["dependency_coverage"] != "incomplete":
        raise ValidationError("Unresolved dependencies require incomplete declared coverage")
    return normalize(doc)


def _subject_key(record: dict, graph: Graph) -> tuple:
    subject = record["subject"]
    root = subject["root_id"]
    require_refs([root], graph.roots, "evidence root")
    if subject["kind"] == "incidence":
        if set(subject) != {"kind", "root_id", "component_id"} or record["claim"] not in ("present", "absent"):
            raise ValidationError("Invalid incidence evidence subject or claim")
        component = subject["component_id"]
        require_refs([component], graph.deps, "evidence component")
        return ("incidence", root, component)
    if set(subject) != {"kind", "root_id", "other_root_id", "dimension"} or record["claim"] not in ("independent", "shared"):
        raise ValidationError("Invalid scoped root-pair evidence subject or claim")
    other = subject["other_root_id"]
    require_refs([other], graph.roots, "evidence root pair")
    if root == other:
        raise ValidationError("Root-pair evidence requires distinct roots")
    return ("root_pair", *sorted((root, other)), subject["dimension"])


def evaluate_evidence(architecture: Input, evidence: Input, *, as_of: int,
                      content: Mapping[str, bytes] | None = None) -> Document:
    """Evaluate explicitly supplied bytes; no file, network or device access.

    as_of is a caller-selected Unix UTC second, not a trusted clock. Returned
    verification status concerns the specified content check only.
    """
    if type(as_of) is not int or not 0 <= as_of <= MAX_TIME:
        raise ValidationError("Invalid evaluation time")
    arch = validate_architecture(architecture)
    bundle = read_document(evidence, "dependency_evidence")
    inv = arch["inventory"]
    if bundle["scope_id"] != inv["scope_id"]:
        raise ValidationError("Evidence scope differs from architecture scope")
    graph = Graph.load(inv)
    records = unique_rows(bundle["records"], "id")
    if set(records) != set(arch["evidence_references"]):
        raise ValidationError("Evidence records must match architecture references exactly")
    supplied = {} if content is None else content
    if type(supplied) is not dict:
        raise ValidationError("Evidence content must be an explicit dictionary of bytes")
    if len(supplied) > MAX_EVIDENCE_RECORDS:
        raise ResourceLimitError("Evidence payload count exceeds limit")
    require_refs(supplied, records, "evidence payload")
    total = 0
    for payload in supplied.values():
        if type(payload) is not bytes:
            raise ValidationError("Evidence payload must be bytes")
        total += len(payload)
        if total > MAX_EVIDENCE_BYTES:
            raise ResourceLimitError("Evidence payload byte limit exceeded")
    groups = {}
    results = []
    for name, record in sorted(records.items()):
        key = _subject_key(record, graph)
        if record["valid_until"] < record["observed_at"]:
            raise ValidationError("Evidence validity interval is inverted")
        method = record["verification_method"]
        if method == "none" and ("expected_sha256" in record or name in supplied):
            raise ValidationError("No-method evidence cannot specify digest or payload")
        if method == "sha256-content" and "expected_sha256" not in record:
            raise ValidationError("SHA-256 content verification requires expected digest")
        if method == "none":
            status, established = "not_established", "none"
        elif method != "sha256-content":
            status, established = "unsupported", "none"
        elif name not in supplied:
            status, established = "not_established", "none"
        elif compare_digest(sha256(supplied[name]).hexdigest(), record["expected_sha256"]):
            status, established = "verification_passed", "content_digest_agreement"
        else:
            status, established = "verification_failed", "none"
        freshness = ("not_yet_valid" if as_of < record["observed_at"] else
                     "stale" if as_of > record["valid_until"] else "within_declared_window")
        discrepancy = False
        if key[0] == "incidence":
            present = key[1] in graph.deps[key[2]]
            discrepancy = (record["claim"] == "present") != present
        groups.setdefault(key, []).append((name, record["claim"]))
        results.append({"id": name, "origin": record["origin"],
                        "verification_method": method, "verification_status": status,
                        "established_property": established, "freshness": freshness,
                        "model_discrepancy": discrepancy,
                        "claim_status": "not_established", "source_authentication": "not_established",
                        "independence_status": "not_established"})
    conflicts = []
    for key, members in sorted(groups.items()):
        if len({claim for _, claim in members}) > 1:
            conflicts.append({"subject_key": list(key), "evidence_ids": sorted(name for name, _ in members)})
    conflicted = {name for row in conflicts for name in row["evidence_ids"]}
    for row in results:
        row["conflicting"] = row["id"] in conflicted
    # Never add/remove incidence or promote a caller's evidence to verified facts.
    # Preserve original declared coverage; the conservative projection may only downgrade.
    projected = read_document(inv, "dependency_inventory")
    if arch["unresolved_dependencies"] or conflicts or any(
        row["model_discrepancy"] or row["freshness"] != "within_declared_window"
        or row["verification_status"] in ("verification_failed", "unsupported")
        for row in results
    ):
        projected["dependency_coverage"] = "incomplete"
    return {"schema_version": "1.0.0", "scope_id": inv["scope_id"], "as_of": as_of,
            "evaluations": results, "conflicts": conflicts,
            "unresolved_dependencies": arch["unresolved_dependencies"],
            "declared_coverage": inv["dependency_coverage"],
            "dependency_inventory": normalize(projected),
            "operational_assurance": "not_established"}


def redacted_summary(architecture: Input, evidence: Input, *, as_of: int,
                     content: Mapping[str, bytes] | None = None) -> Document:
    """Return counts only; no identifiers, digests, incidence or payloads."""
    result = evaluate_evidence(architecture, evidence, as_of=as_of, content=content)
    counts = {}
    for row in result["evaluations"]:
        status = row["verification_status"]
        counts[status] = counts.get(status, 0) + 1
    return {"schema_version": "1.0.0", "verification_counts": counts,
            "conflict_count": len(result["conflicts"]),
            "unresolved_count": len(result["unresolved_dependencies"]),
            "stale_count": sum(row["freshness"] == "stale" for row in result["evaluations"]),
            "operational_assurance": "not_established"}
