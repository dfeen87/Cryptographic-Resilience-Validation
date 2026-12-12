# Phase 8D.2 — Explicit dependency model completions

Implementation candidate based on Phase 8D.1 merge `800fe1e82be91bbe8554eeb755bface4e1470f0a`. No frozen engine modifications.

## Family and assumptions

The versioned dependency_completion_policy enumerates a nonempty finite family U (1–16 members) by additional roots and incidence relative to one validated architecture. The root catalog describes each permitted new initiating root, stratum and admissibility. Every catalog root must appear in at least one member; each included root must affect at least one existing component. Existing incidence is fixed, including incidence that is disputed; no deletion, substitution or new component, target, reduction, prior failure or authorization path is allowed. Prior failures and baseline allowed roots are fixed; each catalog root has explicitly declared admissibility. Root IDs, target sets, unit root cost and monotone failure/reduction semantics retain Phase 8A meaning. The legacy one-root uncertainty bracket is mutually exclusive with explicit families.

Optional required and forbidden incidences (arrays present even when empty) are **conditional modeling assumptions**, not facts established from record digests. Every family member must meet them; inconsistent constraints, empty or duplicate semantic members, unknown references and unsupported changes are rejected. Evidence conflicts are preserved, not adjudicated. The family is not inferred to contain the actual architecture. An absent edge in the base graph can be added by a member; a disputed existing edge cannot be removed under this policy. Such uncertainty is outside the implemented family.

For a fixed declared protected outcome, kappa(G) is the minimum number of additional admissible roots whose failure closure compromises any target in that outcome. Empty targets or unreachable targets have infinite cut. Out-of-scope boundaries are unknown. Let each computed per-model interval be [l_i,u_i]. The true minimum across the finite family lies in [min l_i,min u_i], and the true maximum lies in [max l_i,max u_i]. Consequently every member cut lies in [min l_i,max u_i]. If the actual architecture is in U and the declared protected outcome and failure semantics apply to it, its cut lies within that interval. Exact extrema require both extremum intervals to collapse; otherwise the result is bounded_extrema. Model uncertainty is separate from search uncertainty. The declared budget is evaluated against the outer interval (all_within, all_exceed, mixed_or_unresolved); it does not change the cut definition.

## Outcomes and continuity

Governance and settlement remain separate fixed declared path groups. Recovery and containment explicitly select governance path IDs; composite requires an explicit common outcome assumption ID and selected paths. The SDK never derives a cross-boundary composite automatically. Additional named outcomes are marked incomplete; every result is limited to fixed declared paths, including when the original or projected dependency coverage is incomplete. Empty declared paths yield infinity only for that empty modeled target family, not proof that no operational routes exist.

Optional continuity records describe recovery authority, authorization epoch, credential revocation, replacement enrollment, checkpoint, rollback resistance, recovery quorum and emergency route, referencing declared governance paths, optional roots/epochs and evidence IDs. They are declarations/observations/unresolved records, not verified recovery or state-transition logic. No change to settlement follows from them.

## Computation and independent reference

Reuse the Phase 8A bounded cut routine, pinned frozen engine, reduction closure and per-model resource limits. Independently enumerate combinations of up to eight usable roots from the raw graph, computing directed closure and target incidence without the production cut solver. Compare exact reference values to each production interval; independently check every finite witness's admissibility, residual status and target compromise even above the reference root cap. Above eight usable roots reference comparison is explicitly not run. The outer family is fully enumerated; no partial family bound is substituted if a resource limit is exceeded. The 30-second cooperative deadline is checked between assessments and reference cardinality layers, not a hard preemptive wall-clock guarantee. Parser limits, root/component/path limits and existing solver search caps are retained. Six optional named outcomes plus two boundary outcomes are permitted.

## SDK and receipt

```python
from crv.dependencies import DependencyEvidenceEngine
receipt = DependencyEvidenceEngine().assess(
    architecture=architecture, evidence=bundle, uncertainty=policy,
    as_of=5, content={"e1": b"fixture"},
)
local = receipt.to_dict()
print(receipt.redacted_summary())
```

Receipt schema evidence_conditioned_assessment 1.0.0 retains model policy, input digests, caller evaluation time, evidence evaluations, conflict and unresolved records, coverage, engine identity, per-outcome per-model cuts, witnesses and reference statuses, extrema and limitations. Stable JSON and digest depend on the explicit inputs; the digest does not authenticate the source. The local representation is sensitive. The count-only redacted summary excludes cut values, IDs, digests and output identities. No universal security score or external IO.

## Observed exposure binding

An optional Phase 8C ExposureInventory and explicitly selected outpoints must match the existing partial exposure projection's shared secp256k1-dlp root, hypothetical assumption, settlement paths and exact route incidence. No completion can modify those observed route components. The Phase 8C.1 WalletMeasurement is optional and must match source observation, evidence digest, threat profile, network, selected output identity/value and base route observations. Its temporal restrictions, coinbase state, disclosure and eligibility are preserved as observed report fields, not incorporated as a false spendability proof. This binding supports the existing controlled wallet interfaces; no individual historical mainnet census data, new RPC permissions or real transactions. Unprojected paths and actual operational eligibility remain unresolved.
