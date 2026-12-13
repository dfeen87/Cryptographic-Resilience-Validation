# Phase 10H — prospective correspondence campaign

Baseline: v1.4.1, `57cba86b1dd072c5d6d3c71c355c79fdf8ff4e83`. Preserve Phase 9, Phase 10A–G, released tags and the installed SDK. This is a proposed mathematical extension and synthetic verification campaign, not a claim of actual deployment correspondence.

## Research question

Can a conservative abstraction of a concrete finite failure/transition model transfer lower bounds on residual resilience and upper bounds on temporal and asset-weighted exposure? Separate this from evidence that a physical deployment is represented by the concrete model.

## Frozen acceptance criteria

1. Specify finite, nonempty root universes and static root mapping; monotone adverse events as finite disjunctions of conjunctions of roots; same clock, threshold and matched per-stage asset identities/values. Residual queries permit all additional roots (as in CSTRAT migration). The concrete and abstract universes may differ. No fee/reorg extension here.
2. Check every concrete initial state and stage edge under the root image, plus adverse-event implication for each governance and matched asset clause. Reject incomplete maps, mismatched clocks/values/thresholds, omitted events and unmatched states/edges. An abstraction with extra behaviors or collapsed roots is permitted.
3. Prove the cut transfer and the three objective inequalities with separate witnesses. State a coordinatewise exactness criterion; do not assert a common optimum trace.
4. Compare independent exhaustive subset/trace enumeration with a residual-clause/finite-state dynamic-programming implementation. Freeze 128 constructive paired fixtures, four seeds (10, 29, 73, 101), 32 per seed, three stages, three concrete roots and two or three abstract roots, two assets; finite state sets with self-loops; clocks, thresholds, values, events, edges and root maps vary. Include both injective and noninjective maps, extra model edges/states and weakened model events. Exact Python integer arithmetic and explicit infinity. Report counts, coordinate strictness and oracle agreement; fixture replays are not independent population observations.
5. Retain deliberate negative controls: root map omission, omitted abstract initial/state, missing mapped edge, omitted governance clause, omitted asset clause, clock mismatch, threshold mismatch, asset identity/value mismatch, malformed data and empty trajectory domain. Include an explicit false bound if event preservation or trace inclusion is ignored. Include infinity, zero cuts and zero dwell/value cases; strictness and equality controls.
6. A successful certificate qualifies only the specified finite synthetic pair, not source authentication, completeness of real dependency inventory, trusted clocks, physical independence or deployment security. No operational signing, new mainnet permissions, production claims or SDK API changes. Do not promote the abstract theorem to independent human peer review or novel general theory.

## Stop conditions

Any accepted pair violating the independent oracle bounds, any unexpected control acceptance or oracle disagreement blocks qualification. Retain and explain failed cases before changing a registered rule. Distinguish mathematical proof, finite computation and actual deployment evidence. CI must verify the new campaign and existing applicable regressions. Publication/merge require author approval.
