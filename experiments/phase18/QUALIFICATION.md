# Comparative computational qualification

## Structural

For monotone route-failure predicates F_N(C), F_R(C) on a finite root set with positive additive costs and attainable minima, define K_N and K_R as minimum individual failure costs. The minimum either-route failure cost is min(K_N,K_R). The joint failure cut satisfies max(K_N,K_R) <= K_joint <= K_N+K_R: the lower bound follows by feasibility for both individual objectives, and the union of individual minimizing sets is a joint witness by monotonicity. These are elementary set-cost deductions, not newly mechanized Phase 17C theorems or a novelty claim.

| Synthetic topology | Normal | Recovery | Either | Both |
|---|---:|---:|---:|---:|
| v2.0 | 1 | 1 | 1 | 1 |
| v3.0 | 1 | 1 | 1 | 2 |

Each archive evaluated 64 subsets of six roots. v2.0 RECOVERY_OPS reaches B2 and B3 and breaks both modeled routes; the evaluator nevertheless reports CONTAINED and accepts a proposal with zero residual cuts. v3.0 separates that particular failure path, but individual cuts remain one. The reported combined-cut field changes meaning between versions (joint in v2.0; either-domain custody failure in v3.0). v3.0 also excludes timing failure from its isolated recovery cut. Compare normalized predicates at the timing-safe baseline only. These cuts concern modeled threshold, availability and enforcement failures, not necessarily unauthorized settlement cuts in Theorem T7.

## Temporal

v2.0 latency T = b + U + dc Xc + dp Xp + dg Xg, independent U uniform on [0,10) and independent Bernoulli events. Conditional survival is the clipped linear function (b + event delays + 10 - delta)/10, weighted by the eight event probabilities. Baseline b=34, delays (36,60,48), probabilities (.20,.10,.05). v3.0 T=b+L(U1+U2)/2+dX; for independent U1,U2 uniform on [0,1), X Bernoulli(p), normalized triangular survival H(z) is 1 for z<=0, 1-2z^2 for 0<z<=1/2, 2(1-z)^2 for 1/2<z<1, and 0 otherwise. For L>0 the mixture is (1-p)H((delta-b)/L)+pH((delta-b-d)/L). L=0 gives the corresponding weighted point-mass indicators. Baseline b=34, L=24, d=72, p=.12.

| Version | Window | Failures / 50,000 | Continuous analytical rate |
|---|---:|---:|---:|
| v2 | 72 | 13977 | .2818 |
| v2 | 96 | 4632 | .0938 |
| v2 | 120 | 1500 | .0312 |
| v2 | 144 | 195 | .0042 |
| v2 | 168 | 41 | .001 |
| v2 | 192 | 0 | 0 |
| v2 stress | 144 | 3710 | .0736 |
| v3 | 72 | 6189 | .12 |
| v3 | 96 | 6189 | .12 |
| v3 | 108 | 6097 | .1183333333333 |
| v3 | 120 | 2105 | .0416666666667 |
| v3 | 128 | 74 | .0016666666667 |
| v3 | 130 | 0 | 0 |
| v3 | 144 | 0 | 0 |
| v3 stress | 120 | 20132 | .40 |

750,000 trial evaluations in 15 configurations reuse seed 17071; these are not mutually independent samples. See the archived configurations for every input. The stress settings change probabilities (v2: .60,.40,.20; v3: p=.40 and d=120). The continuous idealization and finite pseudorandom generator are not identical probability spaces. The zero-failure regimes follow from bounded support, not empirical Bitcoin network guarantees. This investigates Theorem T5's operational timely-preemption assumption without discharging it. Use remaining intervention time if recovery starts after trigger.

## Settlement and verification

Archived v2/v3 regression suites report 14 assertions each, with six/seven mutation witnesses respectively (overlapping suites, not 13 distinct proofs). v3.0 has six supplied traces comprising 21 transitions, with seven runtime invariant checks. The audit also preserves accepted unbound normal destination, recovery without explicit quorum proof, revoked finalization in a modified intermediate state, mutable delay, epoch/watermark reset with failed assertion, suspended credential and height-overflow counterexamples. These are modeled behavior; deliberate intermediate-state modification is not proof of exploitability in a deployed wallet. Runtime checks do not prove induction or completeness. The counterexamples illustrate why immutable contextual commitments and independent specifications are necessary (P2, T5–T8).

The archived tamper checks found that v2's verifier accepts some missing tests, false statistics and false provenance, while v3 rejects missing required scenario IDs and inconsistent source hashes but accepts certain empty traces and false statistical/revocation metadata. A recomputed digest is not authenticity or correctness; agreement between implementations can preserve the same omitted security predicate. The portable replay strengthens checks on archived outputs and simulation statistics but is not a complete evidence verifier. The v3 browser script parsing failure also remains open. No actual Bitcoin spends, cryptographic signature verification, Lean/Z3 reruns, independent human peer review, production security or Tier E7 refinement are asserted by Phase 18.

## Release boundaries

Archive historical source and results instead of silently patching evidence. Before future claims of a hardened implementation, bind full settlement intent and delay, require recovery authorization, validate credential lifecycle and integer bounds, reject invariant-violating transitions, normalize route predicates, repair HTML parsing and independently reconstruct evidence completeness and all transition traces. Keep the existing Phase 17C formal baseline and all 22 schema 1.0.0 contracts intact.
