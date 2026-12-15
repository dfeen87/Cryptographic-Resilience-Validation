# Phase 17C — Scoped single-intent transition model

The separate [generator](../../verification/phase17/transition_model.py), [SMT artifact](../../verification/phase17/transition_model.smt2) and [manifest](../../verification/phase17/transition_manifest.json) define 17 proposed QF_LIA obligations, pending pinned hosted verification. They are separate from the 48 static checks.

## State and independently specified relations

One abstract governed asset/intent has height, current epoch, signed authorization epoch and watermark, recorded trigger height, revocation and pre-delay revocation flags, status (live / normal settlement / recovery), and terminal receipt fields. Fixed parameters are stateful or vault mode, positive delay, and pinned recovery destination. The explicit actions are tick, authorize, trigger, revoke, normal stateful settlement, vault settlement, governed recovery, watermark advancement and epoch rotation. Frame conditions preserve every unaffected field. An integer action selects exactly one transition.

The invariant is specified separately from Init and Step: monetary settlement is abstracted away; a normal terminal receipt has matching issuance and settlement epochs, no stateful revocation or pre-delay vault revocation; a recovery receipt has the pinned destination; the watermark is nonnegative and no greater than height, and pre-delay revoked live vaults remain before the deadline.

**Strong assumption:** tick progress cannot cross the vault deadline while a pre-delay revocation remains live. This explicitly models mandatory timely preemption, not an independently proved watchtower liveness guarantee. A recovery transition is possible with the abstract recovery credential; eventual recovery is not guaranteed. Authorization and recovery credentials are abstract and independent root security is assumed, not verified. The signed watermark is simplified to a single integer; the full lexicographic protocol is outside this model.

## Proof and falsification discipline

The solver checks Init satisfiability, the base case Init and not Inv, and the inductive step Inv and Step and not Inv(next) over all admissible abstract actions with mutation disabled. If both are UNSAT, induction establishes unbounded invariant preservation for this model only. A separate one-step obligation checks nondecreasing epoch and watermark.

Fixed bounded traces (maximum six actions, delay two, single asset) test legitimate stateful settlement, pre-delay recovery, late vault settlement after revocation, and attempted unsafe settlement, stale epoch, future watermark, and wrong recovery destination. Five mutations remove one concrete guard each: timely-preemption scheduling, stateful revocation, epoch, height anchor, or pinned destination. A SAT violation is expected for each corresponding mutant. These traces are witnesses or challenges, not exhaustive model checking of all histories up to six steps.

## Limits

No separate per-strand issuance/slot synchronization transition, reorganization, multi-asset accounting, cryptographic adversary, physical trust-domain model, or Lean-to-Python/C++ refinement is implemented here. Static strand synchronization checks remain separate. No operational liveness, deployed Bitcoin consensus behavior or implementation correctness is inferred. Solver timeout: 60 seconds for the entire transition artifact, version exactly Z3 4.16.0. Actual invocation metadata is separate from canonical evidence; hosted verification is required for release qualification.
