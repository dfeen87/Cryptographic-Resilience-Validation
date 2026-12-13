# Phase 10H–K · Evidence, replay and open obligations

**Scope.** These are deterministic synthetic calculations on finite inputs. They assess the [mathematical claims](MATHEMATICS.md) under stated hypotheses. They neither sample production deployments nor measure an attack rate, loss, natural reversal rate or elapsed migration time. The Phase 10A–G qualification remains unchanged. [Prior work and novelty assessment](RELATED_WORK.md).

## Start with the counterexample

Run `python3 experiments/phase10k/example.py` from the repository root. Three successive active views expose the same candidate unit. One model allows a common reporting domain. The other allows any of three pair-scoped domains. The discrepancy budget is one and all reports say clear. Feasible worlds include those where the clear reports are wrong on any subset of a failed domain's reports. The unit remains on a shared prefix and each sibling spends only an untagged marker.

| Output | Common domain | Pair-scoped domains |
|---|---:|---:|
| Minimum post-initial cut | 0 | 0 |
| Maximum below-threshold hours | 3 | 2 |
| Maximum tagged unit-hours | 3 | 2 |
| Persistent budget needed for all three exposures | 1 | 2 |

The comparison frontier contains 011, 101 and 110. The only minimal obstruction contains observations 0, 1 and 2. Every projection on a pair is attainable. A weight of 1/2 on each comparison row covers 111. A price of 1/2 per coordinate caps every comparison score at one and values 111 at 3/2. These two checks prove sharpness for the chosen direction.

## Reproduction

Use Python 3.12 or later and the standard library. Run the two experiments from their own entry points. The Phase 10H script has its original module layout. These commands write only to a fresh temporary directory.

```bash
set -euo pipefail
out="$(mktemp -d)"
python3 -m unittest discover -s experiments/phase10h -v
python3 -m unittest discover -s experiments/phase10k -v
for seed in 1 2; do
  PYTHONHASHSEED="$seed" python3 experiments/phase10h/campaign.py > "$out/h-$seed.json"
  PYTHONHASHSEED="$seed" python3 experiments/phase10k/verify.py > "$out/k-$seed.json"
  PYTHONHASHSEED="$seed" python3 experiments/phase10k/extensions.py > "$out/x-$seed.json"
done
for key in h k x; do
  cmp "$out/$key-1.json" "$out/$key-2.json"
done
cmp "$out/k-1.json" experiments/phase10k/RESULTS.json
cmp "$out/x-1.json" experiments/phase10k/EXTENSIONS.json
shasum -a 256 "$out/"*-1.json
```

The [workflow](../../.github/workflows/phase10h.yml) runs the same comparisons on Linux using `sha256sum`. Results use exact integers, rational certificates and distinguished infinity. Counts of infinite answers are included. JSON witnesses encode fractions as strings.

| Record | SHA-256 including final newline |
|---|---|
| Historical 10H replay | `561e36411a8c2dc0d7be1eed53476e6d369fc83a3a1fa4eb5aab5e29a8e37f70` |
| [Main matrix](RESULTS.json) | `7ecbdd67056c52b745e24eb8d6cfdb7f49ea97f35e952ecc1bc08452ba0ed06f` |
| [Exploratory inversion](EXTENSIONS.json) | `710c7834ae0f3a3800eebdafbd12dd44e60855b2414186435963139a1c055b9a` |

## What was compared

The [plan](PROTOCOL.md) is commit `0d26366d7726f7d59b497041d1b622922a631b35`, before the implementation in `ae7eecff1625c1a1371bf98a53b6eff5a08df277`. These were pushed together with the first verification changes. The grid, inverse audit, symmetric family and transport calculation are exploratory. The grid is present in the first result file. The two JSON files are regression targets, not inputs to the optimizers.

| Check | Scope and observed result |
|---|---|
| H1 | All 20 monotone functions on three roots against all 6 on two or 20 on three, including both constants, and all total maps. 11,760 predicate/map cases, 94,080 prior checks, 4,589 accepted. Clause tests, truth tables and subset-search cut order agree. |
| H2 | 256 model comparisons from the original 128 pairs. Direct stage minimum agrees with the old recurrence. The original strictness counts remain 0, 7 and 27. The [first failed coverage assertion](../phase10h/EXECUTION_NOTES.md) is retained. |
| I1 | 490 capacity/tag cases and 1,511 different routings. Bounded integer splits agree with permutations of labelled units. Checks include a merge with inflow, fee and exit, double spending, a tag-only change and competing siblings. |
| I2 | After the same prefix, views m, alt, m with dwells 4, 2, 4 yield 24 operational tagged unit-hours. Separate branch replays assigning one hour to each node give 3 on m and 0 on alt. The earlier m handle is stale after returning to m. |
| I3 | All 729 ordered pairs of three-bin histograms with entries 0–2. Prefix deficiency agrees with a recursive choice of individual unit partners, with an attaining finite threshold for every positive deficit. Infinity and split supplies have separate controls. |
| J1 | 3,200 joint event and discrepancy cuts, including 312 infinite results. All match direct subset enumeration. 24 changing-view fixtures with seeds 0–23 and 1,352 trace occurrences have matching frontiers and separate extrema. |
| K1–K3 | All 361 ordered pairs of nonempty binary antichains on three coordinates. 153 require infinite factors. All finite factors agree with independently enumerated packing vertices. Additional rational and nonbinary examples, malformed inputs and altered witnesses are checked. |
| Evidence and windows | All 109 covering families on three views. Budgets 0–3 yield 3,488 diagnosis comparisons, 17,738 trace occurrences, 436 factor checks and 415 complete one-domain window projections. The factors at budget one occur 64 times at 1, 8 at 3/2, 36 at 2 and once at 3. |
| Uniform family | All 21 pairs with 1 ≤ k ≤ n ≤ 6. Complete projected pattern equality on the k-windows and exact factor n/k. The n=1 case checks only the combinatorics with one coordinate. |
| K4 | Grids 2×2, 2×3 and 3×3 yield joint factors 4, 6 and 9. The separate changes in the 2×3 case give exposure maxima 3 and 2 against the original 6, with joint maximum 1. |
| J2 and K2 | 832 joint requirements across 28 fixtures against direct search across budgets, with 8,821 trace occurrences counting repeated budgets. Another 872 minimum costs against direct window unions. Among 109 families, maximum obstruction size is zero for 64, two for 37 and three for 8. |
| K5 | Five small symmetric incidence systems compare closed forms with exact LP factors and enumeration of the first full-cover budget. At six domains, three per report and budget three, the factor is 20/19. |

**No discrepancies were detected in these comparisons.** Each mismatch raises before a successful report is emitted. Cases, repeated valuations, priors and trajectories are not independent samples. There are no confidence intervals or population claims.

[Forward model](dynamics.py) and [inverse model](obligations.py) use different recurrences. The [small-instance references](reference.py) use root subsets, explicit state products, unconsumed outputs, unit permutations and active-constraint intersections via determinants. They share fixture definitions and read the ledger's parent path. The forward replay also reuses the per-transfer update, so its independent check is the separate creation-minus-consumption calculation on valid histories. The [LP implementation](transfer.py) checks feasibility of each cover, its dual, equality of objectives or an infinity ray. Vertex enumeration uses no simplex pivots. The H2 structural check shares the historical stage reward evaluator. The H1 check instead evaluates clauses directly. These are independent calculations within one research effort. They do not constitute an independent team replication.

## Formal verification and provenance

Use the same Lean 4.19.0 distribution as the [existing workflow](../../.github/workflows/lean.yml). The new module is separate from the Phase 9 register.

```bash
set -euo pipefail
out="$(mktemp -d)"
cd verification/phase10k
lean -o "$out/Transfer.olean" Transfer.lean 2>&1 | tee "$out/axioms.txt"
python3 audit.py "$out/axioms.txt"
```

- At `7dbdaa12d19f9bf479df9a6038dfed6f46a93db5`, the [first matrix](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49045363199/job/150861329267) and [nine initial declarations](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49045363254/job/150861329162) passed.
- At `48416a64555b2084b5340b68ab4caffe285c8ee4`, hosted checkout `479712a3b6771b01435dea55c4a58bb30d92ac30`, the [extended replay](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49045685104/job/150862408327) checked 5 historical and 14 new tests and reproduced all three digests. The [Lean job](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49045685183/job/150862408595) compiled all 11 declarations and checked the printed dependencies. Both candidate revisions passed all five applicable PR workflows.
- `274c4295dc3a87f9ca67c3f9c320028d5087795c` adds I3 and the end-to-end example. Local checks passed 16 new and 5 historical test methods. Replays on CPython 3.14.6 and 3.13.13 agreed. See [PR 30 checks](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/30/checks) for the current revision. Earlier hosted runs cover their own revisions only.

### Retained integration failure

The [historical inventory check](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49046444101/job/150864885243) rejected `778713c26f5c25c2a11227bb8bd6dd2c2d2812f2` because six lines linking the research from the root README changed a file pinned by the Phase 7F inventory. The [numerical replay](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49046444099/job/150864885733) passed all 21 methods and matched all three digests. The [Lean checks](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49046444057/job/150864885455) passed all 11 new declarations. The correction restores the root README's exact baseline Git blob `895795769d2a7bb73720804e56abecf9bd18938b` and moves navigation to [this directory](README.md). The historical index, its provenance, the verifier, model, proof sources and result files stay unchanged. This failure concerns the integrity of the packaged evidence and is retained independently of the mathematical outcomes.

The [Lean declarations](../../verification/phase10k/Transfer.lean) establish the following claims. The [audit](../../verification/phase10k/audit.py) checks declared names and printed axiom dependencies. The hosted 11-declaration log contains one with no axioms, two using only propositional extensionality, six also using quotient soundness and two using those plus classical choice.

| Declarations | Scope |
|---|---|
| dotMono, dotLinear, dotZero, dotScale, interchange | Finite natural-number sum identities and monotonicity |
| coverBound, priceLower | Scaled upper bound and exclusion of cheaper covers under a tight price with positive cap |
| stockStep, suffixChange | One component of the balance induction and scalar suffix arithmetic |
| windowCriterion | Necessity and sufficiency of covering entire obstructions assuming the given family is exact and minimal |
| combineGenerators | Set-theoretic conjunction of upward-closed requirements by combining generators |

These proofs do not establish LP dual existence, solver termination, rational serialization, generation of a complete obstruction family, ledger path induction, correctness of all Python functions or full CSTRAT/CSTDAF. No existing Lean declarations were reclassified.

## Open obligations

1. **EXT-1.** The model accounts for one fungible tag and its complement. Establish independent grounds for the tag assignment or the completeness of its possible assignments. Overlapping cohorts, pending reservations, partial fills and source-dependent routing need additional constraints.
2. **EXT-2.** Immutable prefixes and sequential observations are stipulated. Bind snapshots atomically to block identity, in-flight events, trusted clocks and a rollback-resistant checkpoint. Validate recovery across process and host failure and distinguish later reappraisal from contemporaneous evidence. No new live reversal experiment was performed.
3. **EXT-3.** Establish the true system's membership in the modeled family. Support domain incidence, actual policy and script correspondence, build identity, key rotation, revocation, and source independence with external evidence. A shared upstream omission may leave all supplied reports consistent with the wrong inventory.
4. **Dynamics and scale.** The inverse proof needs monotone persistent effects with mobile edges independent of persistent choices. Online response, removal of persistent faults, hidden transition resources and adaptive migration require enlarged state or other semantics. Root subsets, routing, histories, obstruction tables and LPs can all grow exponentially. No scalability guarantee follows.
5. **Review.** Independent human proof review, replication using separately authored fixtures and a broader literature review are outstanding. A successful numerical certificate covers its stated observables and price class only. No claim of release readiness, deployment certification or priority is made.
