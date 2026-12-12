# Phase 8F.2 — Seeded randomized experiments and architectural ablations

## Prospective registered protocol

Baseline: merged Phase 8F.1 commit 83c776bc4b445640ed1aa31a6529d8df6b801f2c; PR #23 SDK 49005872285, formal 49005872329 and Regtest 49005872310 all passed. Post-release validation; the published v1.2.0 tag is not changed.

Freeze five integer seeds 2026121201–2026121205 and eight trials per seed before candidate execution. A SHA-256 counter generator uses rejection sampling of 64-bit words for exact bounded draws; this is a reproducible fixture generator, not a security RNG or statistical model of real systems. Per trial generate four to eight roots (some mathematical, others infrastructure), two to four governance components, two settlement components, random nonempty incidence, optional acyclic mathematical reductions, two positive asset values, three positive dwell intervals and target cut 1–3. Reserve one infrastructure root with no baseline incidence. Add that root to every governance component as the matched architectural ablation; leave settlement incidence, roots, reductions, targets and all other inputs unchanged.

For each architecture evaluate two value-preserving schedules with the same terminal policy: both outputs confirm at stage one versus stage three. The successor settlement target is a superset of the initial target; governance stays fixed. Cross these four variants with static budget zero, static budget one, persistent budget one and mobile budget one (irreversible mathematical failures). These are nested feasible trace families under the existing semantics; compare adjacent profiles only. Every draw is retained. No rejection based on results, no post-hoc seed changes, and no probability or real-world representativeness claim.

## Falsification criteria

1. Shared governance incidence must not increase the governance cut; it makes the modeled cut one. Direct settlement cut must remain identical.
2. Added incidence can only expand blast radii at a fixed failure set, so J1 cannot increase and J2/J3 cannot decrease. Equality is allowed.
3. Earlier replacement by a superset settlement compromise target cannot reduce residual cut or increase time/value below threshold at a fixed failure trace; the corresponding worst-case objective inequalities follow. This is a controlled fixed-policy result, not a general claim about faster migration.
4. For nested adversaries, J1 is nonincreasing and J2/J3 nondecreasing. Check each coordinate; fail on any contradiction.
5. Tracked value remains constant; both terminal pending values are zero; pending at stage one differs according to confirmation timing. Confirmed-transition flow equals initial tracked value for these one-transition-per-lineage fixtures. All three witnesses must replay.

Forty base architectures, 160 architecture/schedule variants and 640 assessment cells. Expected comparison counts: 320 shared-incidence, 320 timing, 480 nested-adversary comparisons (1,120 vector comparisons, 3,360 coordinate checks). These are counts of paired comparisons, not independent samples. No minimum frequency of strict improvement is imposed. Record strict coordinate changes and per-trial metrics, including ties. A counterexample fails the run; preserve the seed/trial and failing objective context in CI and investigate before changing the protocol. No claim of independent global optimality; Phase 8F.3 extends independent reference checks.

## Reproduction

```sh
python -m pip install .
python examples/randomized_validation.py
```

CI runs four new regression methods on installed wheel/sdist, then computes the full registered campaign and compares output bytes. Upload synthetic report only. Record actual counts, digests and execution metadata after successful CI. The current protocol and numerical expectations are prospective, not yet results. No changes to solver, schemas, published tags, mainnet permissions, historical artifacts or SDK version.
