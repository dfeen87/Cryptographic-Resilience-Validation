# Phase 8D.1 — Dependency evidence foundations

Status: implementation candidate; CI and review required. Baseline: `71e21078284cac5b6b2c3acf3668bbdbd432308d` (Phase 8C.1 merge).
Scope: foundational contracts, incidence preservation, bounded local content checks and conservative uncertainty signals. Phase 8D.2 will define completion families and integrated receipts; Phase 8D.3 will perform controlled experiments and Regtest validation. No change to frozen mathematical engine, historical research artifacts or publication identities.

## Architecture

The version 1.0.0 authorization_architecture envelope embeds exactly one existing dependency_inventory, unchanged in meaning. Root taxonomy metadata covers each root exactly once: mathematical, implementation, infrastructure, custody, governance, state_continuity. Categories are descriptive, not independence assertions. Components reference all incident roots directly. Mathematical reduction closure, prior failures, allowed roots, governance and settlement paths retain Phase 8A semantics. No equivalence-class collapse is performed. Recovery and containment paths remain declarations within the existing governance boundary; separately typed outcomes are deferred.

Root identifiers and component identifiers retain the existing namespaces. Evidence references are explicit and must exactly match a same-scope bundle. Unresolved relationships identify a component and optionally an existing root; an omitted root means its identity is unknown. An explicit unresolved relationship requires incomplete coverage. The absence of a relationship is not evidence of its absence.

## Evidence evaluation

See [evidence semantics](PHASE8D_EVIDENCE_SEMANTICS.md). The module `crv.dependencies` exposes `validate_architecture`, `evaluate_evidence`, and `redacted_summary`. The first validates and detaches the envelope; the second evaluates the local evidence and produces a conservative dependency_inventory projection usable by ResilienceEngine; the third emits counts without subject, source, graph, scope or digest identifiers. The evaluation output is an intermediate document, not a versioned structural receipt or an assurance certificate.

No evidence is used to add or remove edges, infer independence, or upgrade coverage. Contradictions, discrepancies, stale or future-dated records, failed content checks and unsupported methods downgrade projected coverage. Missing verification remains explicitly not established; declared completeness still means declared model completeness only.

## Bounds and privacy

Existing inventory limits remain: 24 roots, 64 components, eight paths per boundary, 32 target sets per path. The parser retains its 1 MiB JSON, depth 24 and 40,000-node limits per document. At most 128 records and 128 unresolved dependencies; at most 128 supplied payloads and 1 MiB aggregate payload bytes. Verification is limited to one SHA-256 per record. No external IO, credentials, executable recovery, signing or transaction authority. Payloads are never included in outputs. Users must supply authorized, non-secret evidence and opaque identifiers. No guarantee of anonymization from aggregate counts.

## Verification

Installed SDK unittest discovery includes the new controls: schema availability, digest agreement and mismatch, unsupported methods, caller flags, stale/conflicting records, cross references, independence claims, unresolved coverage, redaction, resource bounds, deterministic detached projection, and modeled singleton/non-transitive incidence tests using the existing solver. Test expectations are not evidence of a successful run. Existing CI is unchanged. Separate completion-family proofs, assessment duration controls for future multi-model search, formal receipts, exposure/recovery integration and Regtest remain outstanding.

No release or merge is authorized by this document.
