# Phase 10H — Conditional model correspondence and conservative resilience bounds

**Research candidate.** Extends the abstract objective ordering in [CSTRAT](../../CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md), especially THM-008, to different finite root universes and adverse predicates. The order argument uses established monotone abstraction and extremum reasoning. Novelty and external review are open.

## Definitions and hypotheses

Let D and M be finite concrete and abstract **models**, not a verified physical deployment. Each has a finite nonempty root set, finite nonempty initiating-state family, all initial states available, stage-indexed transitions with self-loops and common horizon N≥2. The clocks h_t, positive cut threshold τ and per-stage named assets with nonnegative integer values match exactly. Use the same root-count unit and unrestricted residual query A=R as in DEF-007. Require a total root map p:R_D→R_M; it need not be injective or surjective. Write p[F] for the set image.

At each stage, every governance or asset adverse predicate is given by a finite family of root clauses C:

    ψ_C(F) = 1 iff some c in C satisfies c ⊆ F.

This is a monotone DNF over initiating roots. It represents every finite monotone predicate, including the binary-reduction/OR-incidence CSTRAT cases (conversion of arbitrary source models is a separate obligation). Empty clause = always true; empty family = never true. For these predicates the exact residual cut is

    κ_C(F) = min_{c∈C} |c \ F|,  min ∅ = +∞.

Proof: a residual initiator set X succeeds iff some c⊆F∪X, equivalently c\F⊆X. The set c\F itself is allowed and attains the size. This representation can be exponential; no efficient extraction from large graphs is claimed.

The certificate requires:

- **H-C1 (behaviors):** every concrete state image belongs to the abstract state family and every concrete stage edge maps to an abstract edge.
- **H-C2 (events):** for each concrete clause c of each corresponding governance/asset event, an abstract clause b exists with b⊆p[c].
- **H-C3 (units and accounting):** matched clock, threshold, asset IDs, values and horizon. Each stage-wide event is the OR of governance and all live asset events. Both models use exact cuts and stage-local rewards of DEF-007.
- **H-C4 (external correspondence, not certified here):** before applying results to an actual system, independently substantiate that D captures all relevant concrete behaviors, roots, event predicates, values and time. This is not a software boolean or assumed physical fact.

H-C2 is necessary and sufficient for ψ_D(F)⇒ψ_M(p[F]) for every F⊆R_D: necessity by choosing F=c, sufficiency by monotonicity. This is implication, not equivalence.

## Proposition 10H-1 — residual cut transfer

For any concrete root set F and corresponding event, κ_M(p[F])≤κ_D(F).

If the concrete cut is finite, choose a minimizing concrete clause c. By H-C2 choose b⊆p[c]. Then b\p[F]⊆p[c\F], and |p[c\F]|≤|c\F| because a set image cannot increase cardinality. Therefore κ_M(p[F])≤|b\p[F]|≤κ_D(F). If the concrete cut is infinite the inequality is immediate. The argument includes zero and noninjective mappings. The same implication holds for stage-wide OR events by the union of families.

The unrestricted additional-root premise matters: restricted abstract initiator sets would require preservation of allowed residual witnesses.

## Proposition 10H-2 — conditional structural-temporal transfer

For each admissible concrete trajectory α=(F_0,…,F_{N−1}), H-C1 implies its pointwise image pα is an admissible abstract trajectory. By 10H-1, each abstract stage-wide and per-asset residual cut is at most its concrete counterpart. With common τ, nonnegative dwell and matched nonnegative values, the abstract below-threshold duration and weighted rewards dominate the concrete rewards pointwise.

Define l(α)=min_{1≤t<N} k_t(F_t), d(α)=sum_t h_t 1[k_t(F_t)<τ], w(α)=sum_t h_t sum_u v(u)1[k_{u,t}(F_t)<τ]. For every α:

    l_M(pα) ≤ l_D(α)
    d_M(pα) ≥ d_D(α)
    w_M(pα) ≥ w_D(α).

Choose a concrete attaining trace separately for each objective; its image is an abstract candidate. Taking the abstract minimum or maxima respectively proves

    J1_M ≤ J1_D,   J2_D ≤ J2_M,   J3_D ≤ J3_M.

These are conservative numerical model-to-model bounds, not estimates of loss or probabilities. They can be strict even if the abstraction has no extra trace, because root collapse or weaker events may decrease cuts. No common attaining witness is assumed.

## Corollary — coordinatewise exactness

For any coordinate, equality holds iff there exists a concrete trace whose payoff equals the abstract extremum and whose image attains that abstract extremum. Sufficiency follows from the transfer inequality and concrete extremization. Necessity follows by taking a concrete optimum and squeezing its image payoff between the abstract optimum and the equal concrete payoff (also valid for extended infinity in J1). Separate traces may be required. A stronger sufficient condition is exact payoff preservation plus surjectivity onto abstract traces; neither is required for conservative bounds.

## Falsification controls

- Omit an adverse clause and an abstract model can return infinity and zero exposure while the concrete event occurs. The certificate must reject this.
- With two states {a},{b}, three unit stages and rotating singleton events a,b,a for a 100-satoshi asset, the mobile model achieves J=(0,3,300). Omitting switching edges and keeping only self-loops yields (0,2,200), a false upper bound. The certificate rejects the omission.
- A noninjective root map can conservatively reduce a two-root cut to one. In the zero-value, dwell (0,1,0), threshold two example the vectors are (2,0,0) and (1,1,0). Duration may change without asset-weighted exposure.

## Relation to CSTDAF

This supplies a candidate mathematical transfer obligation for M and a concrete semantic target for E/P/I/O. It does not turn five stipulated positive appraisals into verified security. A physical application needs evidence for the complete concrete model, correspondence from actual deployment behavior into D, and independently assessed protocol and implementation semantics. Authentication, source agreement, claim identity and passing finite tests alone cannot establish those premises. No deployment-level verdict is changed from unknown.

The executable certificate, exact dynamic program and exhaustive oracle are separate from the installed SDK. See [registered protocol](PROTOCOL.md) for evaluation scope; new CI evidence is required before qualification.
