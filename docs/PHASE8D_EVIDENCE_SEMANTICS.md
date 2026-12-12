# Phase 8D.1 — Evidence semantics

The dependency_evidence 1.0.0 contract is a scope-bound bundle. A record contains an opaque ID and source ID, acquisition method, declared or observed origin (caller-reported), a structured subject, claim, observation time and validity end, verification method, optional expected digest and explicit limitation codes. Times are integer Unix UTC seconds; evaluation time is explicitly supplied and is not a trusted clock.

Supported claims:

- Incidence: a declared root and component, with present/absent claim.
- Root pair: two distinct declared roots, a descriptive dependency dimension and independent/shared claim. Pair order does not affect conflict grouping. This does not establish independence or create an equivalence relation.

The evidence evaluator separately reports origin, verification status, established property, freshness, model discrepancy, conflicts, claim status, source authentication and independence status. A SHA-256 match establishes only content agreement with the specified digest, not the accuracy of the claim, provenance of the digest, source authentication or completeness. A mismatch fails that check. A missing payload or no verification method is not established; all other methods are unsupported (including signature and attestation verification). No caller boolean can establish verification.

Freshness is relative to the declared inclusive interval and caller evaluation time, with stale and not-yet-valid states. Opposite claims for the same structured subject are retained as conflicts even when one is stale, failed or unsupported. Conflicts indicate incompatible submitted claims, not adjudicated truth. Incidence claims differing from the declared graph are marked discrepancies, including present claims missing from incomplete inventories. No absence claim proves absence. Root-pair claims never change incidence.

The conservative projection preserves the original dependency graph and boundary declarations, and can only downgrade dependency coverage. No evidence elevates operational assurance. Content is in-memory only and never returned. The count-only summary removes detailed metadata, but counts may still disclose information. Versioned structural assessment receipts, additional verification methods and model completion policies are deferred to subsequent stages.
