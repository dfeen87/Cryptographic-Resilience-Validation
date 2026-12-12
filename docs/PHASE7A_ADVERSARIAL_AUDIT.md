# Phase 7A adversarial audit

**Classification:** Proposed / Modeled  
**Specification:** frozen Version 5, printed pp. 37–63, Appendices B–D. [Manuscript DOI](https://doi.org/10.5281/zenodo.25109083)  
**Baseline:** `51b9a206631f5dc2d6128eb4f4afeb6d4ad6efcc`. [Historical CI](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48920473066)

Design Top-Down. Verify Bottom-Up. Iterate Across.

## Findings

The core cut algorithms survived the bounded independent checks on declared graphs. Both still shared the engine's unary reduction closure. A mutation that removed propagation caused both solvers to agree on an incomplete witness set, which the separate whole-set reference rejected. The proofs of (B.5), (C.7) and (D.2)–(D.3) are consistent with the mathematical definitions in their stated domains.

The baseline failed checks for cut-query input validation, fresh uncertainty-root construction, migration infinity, verified remediation, per-output path scope, containment exposure, checkpoint identity and tuple selection, and acceptance-envelope evidence. In a two-stage empty-clutter model, both migration implementations agreed on J₁ = 999,999 and falsely recorded both hours below the target of 1,000,000. With an explicit infinity, J₁ is infinite and J₂ is zero. The baseline also accepted a D7 envelope built solely from asserted booleans and an unbound J₃ scalar. The corrected result is `NOT_ESTABLISHED`.

The reconstructed D6 rotation bottleneck and D7's two-replica uncertainty counterexample survived. D7's modeled baseline remains 3. Adding a possible shared root over two replicas lowers the conservative cut to 2 while (C.10a) still holds at F = ∅. At budget 1, one further known initiating failure can complete a target with that uncertainty root, so (C.10a) fails for some allowed F. This differs from the unconditional baseline check.

The [counterexample registry](../reports/phase7a_counterexamples.json) records minimal inputs, old and corrected observations, manuscript references, regression entry points and remaining assumptions. The [execution report](../reports/phase7a_experiment.json) records tool versions, hashes, baseline and candidate executions, oracle counts and named Z3 results. The same-named 65-page local PDF used for extraction matched the attachment's size and checked text on pp. 37, 45, 48, 57 and 62. Its local SHA-256 was `287819769889a1b37f07d5632e4d9989b71999f80b9277228e9c92a4f9dc8cb0`. Byte identity with the attached copy was unverified.

The pinned run passed 16 engine tests, one formal harness test, seven Node fixture comparisons, 150 randomized dual-solver queries and all 12 Z3 outcomes. The candidate passed 35 Python tests and 17 additional named Z3 obligations, including six mutation controls. The independent reference checked 62,720 cut-and-witness queries over 1,568 graphs, 6,272 worst-case budget queries, 320 path queries, 1,168 uncertainty completions, all 150 seeded cut inputs and 1,669 admissible traces over 72 randomized migration scenarios.

## Manuscript-to-code conformance matrix

| V5 clause | Code or independent check | Result within the modeled scope |
| --- | --- | --- |
| B.1–B.5, pp. 37–38 — unary closure, cardinality and conditional cuts | `HypergraphSpec`, both exact cut solvers, `truth_table` and `reference_cut` | Whole-set saturation evaluates ψ directly. Exhaustive small graphs cover cycles, overlapping targets, multiple tied witnesses, unusable restrictions, zero and infinity. Unknown failures and restrictions are rejected before early returns. The API enumerates all minimum-cardinality residual witnesses; it does not emit the entire inclusion-minimal clutter. |
| Proposition B.1 and (C.7)–(C.7b), pp. 38, 48–49 — worst-case residual cut | `check_all_small_cuts`, `check_random_migrations` | Verified `max(0,k−b)` for unrestricted budgeted root families, retaining infinity for empty clutters. A restricted static family can produce a higher floor, and remediation or acquisition constraints can reduce cumulative exposure from its stagewise upper bound. |
| B.6 and Prop. C.1, pp. 39, 44–45 — path availability | `availability_hypergraph`, declared fixture outage dependencies, certified-checkpoint and payload controls | Reconstructed graphs distinguish modeled outages from safety compromise. Byzantine payload effects are asserted outcomes for specified operations in the fixture. General availability, alternative progress paths and persistent liveness remain open. |
| B.7–B.8, B.4–B.5, pp. 40–42 — safe/admissible migration | `ContainmentStateMachine`, stage evaluator, transition obligations | Partial. Epoch regression and retired-credential re-enablement are guarded. The optimizer evaluates a supplied schedule, while admissible rotation, bootstrap, safe containment across budgets, downtime, cost and terminal live availability require further models. |
| B.9–B.10, C.4–C.7b, pp. 41, 48–49 — J₁ and J₂ | `solve_exact_adaptive_migration` and `migration_reference` | J₁ covers post-initial stages 1 through T. J₂ accumulates weighted dwell from stage 0 through T. Static failure sets remain fixed. Adaptive roots obey the per-stage budget, persist unless released by a declared remediation transition, and honor an optional constant acquisition-rate cap for t ≥ 1. F(0) is freely selected within budget. |
| C.1–C.3, pp. 44–47 — checkpoint estimators | `run_exhaustive_byzantine_checkpoint_audit`, `select_certified_checkpoint`, independent slot intersections | Masking and dissemination thresholds reproduced for the enumerated sizes. The selector preserves one complete certified tuple. Conflicting certified tuples for a sequence and duplicate identities fail closed. Table C1b uses representative controls. Selection alone only checks certificate/context flags in the idealized model. |
| C.8–C.9, p. 49 — typed cuts | `evaluate_architecture_cuts`, reference restricted witnesses | Restricts additional initiating roots. Assumed failures and derived consequences may cross the allowed additional-root set. The implementation uses unweighted cardinality. |
| C.10–C.10a, pp. 49–50 — open world | `evaluate_open_world_uncertainty`, all permissible radii on bounded cases | The augmentation uses a fresh root with trivial closure. The bracket and the audit condition are distinct. D.12 checks the audit condition over budgeted F by finding the cut on targets with Cunk removed. |
| C.11–C.11c, pp. 50–51 — containment and persistent exposure | `ContainmentStateMachine`, named Z3 recovery/restart obligations | Wallet release evaluates the supplied restored governance topology or the unchanged topology if no replacement is supplied. Layer-1 exposure survives wallet release and continues accruing. The abstract authorization-integrity predicate treats active membership as a fixture proxy for cryptographic validity. Restart and evidence flags are modeled. |
| C.12–C.12b, D.9–D.10, pp. 51, 60 — canonicalization and transport | Canonicalization outage fixture | Open. Cross-runtime representation, semantic and input-domain agreement and transport properties require independent runtime testing. |
| B.11, D.1–D.3, pp. 42–43, 57–58 — path disjunction | Separate path families and unified solver; finite truth tables in Z3 | Weakest path and budget-floor equivalence checked under unit-cost unrestricted budgets and declared targets. Completeness of authority-bearing entry and escalation paths remains an assumption. The composite takeover/spend objective is wider than a per-UTXO spend. |
| D.4–D.6, p. 59 — quorum, commit and restore | Quorum grid, `restore_valid`, named Z3 obligations | Derived abstract state updates require distinct durable matching acknowledgments and reject old restore candidates. Authenticated membership, safe reconfiguration, consensus progress and durable storage need separate evidence. |
| D.7–D.8, p. 60 — hardware | `evaluate_eq_D12_envelope` | Duplicate device rows cannot add signing capacity. Enrollment-to-quorum identity, trustworthy anchors, measurements and real key custody remain unverified. |
| D.11, pp. 61–62 — Layer-1 boundary | State augmentation and confirmation controls | The pre-migration script stays in effect until the supplied confirmation stage. Post-confirmation predicates are hypothetical fixtures. No actual transaction, confirmation or reorg engine is evaluated. |
| D.13–D.14, p. 62 — J₃ | Stage inventory, output-specific safety predicates, independent trajectory scorer | Counts exposed satoshis once per UTXO per stage; uses exact integer satoshi-hours. Explicit output scope can exclude unrelated takeover routes; legacy fixtures retain an all-governance-paths assumption. Asset conservation, transaction identity and fixed script commitments across stage rows remain unverified. |
| D.12, p. 62 — acceptance | Eight three-valued checks below | A violated conjunct rejects. Remaining unknowns prevent acceptance. |
| D.6–D.7, pp. 62–63 — ablations and assurance | `evaluate_null_hypotheses`, legacy JS verification | The D0→D1 negative result persists in the reconstructed total cut. H03 preserves singleton root changes and H05 preserves the ECC-failure subset comparison. Manuscript hypothesis conclusions across the complete program remain open. H02 and H06 require matched comparisons; H04 needs actual parser runs. |

## A1–A8 assumption audit

| Assumption | Checked boundary and remaining obligation |
| --- | --- |
| A1 identity | Response IDs are distinct in the finite quorum enumerator. Duplicate responses fail selection. Enrollment and authentication are abstract. |
| A2 faults | Enumerated identities remain faulty across one write–read interval. Independent overlap checks include f = 2. Mobile faults and root-to-replica failure mapping remain open. |
| A3 durability | The enumerator supplies retained checkpoints to honest writers. The new SMT action requires durable, matching acknowledgment slots. Real persistence and crash recovery remain open. |
| A4 ordering | The model uses a fixed ordered checkpoint generation. A same-sequence conflicting tuple fails selection. Concurrent writes and protocol-level non-equivocation remain open. |
| A5 retention | Honest members of the latest write quorum report the latest tuple in the fixture. Removing latest retention permits stale selection. Multi-epoch retention and failure across restart remain open. |
| A6 context | Wallet ID, epoch and policy digest are matched. Sequence and complete fields are selected atomically under symbolic certification. Canonical serialization, enrollment and signatures over the full domain-separated payload remain open. |
| A7 sound commitment | The finite generator issues a valid flag only for committed candidates. The selector uses the flag and context rather than the hidden `actually_committed` bit. A valid-marked uncommitted candidate defeats the selector in the negative control. |
| A8 communication | The model supplies a write set and distinct read responses. A below-quorum response set fails selection. Eventual delivery, synchrony and retry progress remain open. |

## D.12 predicate audit

| Predicate | Executable determination | Remaining proof obligation |
| --- | --- | --- |
| StructuralSafe | Recomputes six path cuts and applicable declared stratum minima for the supplied graph. | Complete outcome and path inventory with justified threat roots. |
| AvailabilityValid | Reports a violation where a declared modeled path falls below its threshold. | Separate outage semantics, accepted Byzantine payload consequences, admissible traces and complete path inventory. |
| QuorumValid | Rejects invalid arithmetic or domains for quorum sizes and f. | Distinct authenticated membership, explicit root-to-replica fault map and protocol assumptions. |
| HardwareValid | Detects shortages among distinct valid-looking fixture devices. | Bind valid attestations to the enrolled authorizing quorum, trust anchors and current state. |
| UncertaintyBounded | Checks both the augmented budget-adjusted cut and (C.10a) for all budgeted F. | Evidence for Cunk and the at-most-one-added-root completion family. |
| TemporalSafe | Negative modeled evidence can reject; successful assertion alone is inconclusive. | Every admissible trace must satisfy epoch, revocation, non-bypassable containment and make-before-break conditions. |
| RecoveryValid | Checks particular release/restore transitions in the executable suite and symbolic abstraction. A caller assertion cannot establish the envelope predicate. | Universal release-guard preservation with real continuity and revocation enforcement over applicable verifiers. |
| ExposureBounded | A supplied modeled exceedance refutes the asserted bound. A small scalar alone is inconclusive. | Bind full trajectory exploration or justified upper bound to the same schedule, inventory and threat model. |

## Formal results and interpretation

| Historical v4 queries | Classification and finding |
| --- | --- |
| Q1–Q2 | Conditional safety. Q1 follows from accepted-certificate soundness and constrained candidate watermarks. Q2 also needs retention, honest write–read intersection and exact maximum selection. The one-hot selector presupposes selectable input; Q3 supplies one satisfiable setting. |
| Q3, Q7, Q10 | Existential feasibility. A responding Byzantine trace, a release and a conjunctive envelope are each satisfiable. None of these quantifies over protocol runs or establishes progress. |
| Q4, Q6 | Modeled counterexamples. Maximum aggregation can stall a specified next operation, and restored wallet governance can coexist with Layer-1 exposure. |
| Q5 | Guard implication. The release relation derives K′ from inputs, but the violated conjuncts repeat guard inputs; actual revocation, epoch and key state effects were absent. |
| Q8 | Conditional arithmetic consistency. The residual inequality used to derive the safety floor is assumed. |
| Q9 | Definitional consistency. Reasserting a false conjunct contradicts acceptance by definition; predicate correctness is outside the query. |
| Q11–Q12 | Bounded control witnesses. The detached epoch mutation and concrete two-root arithmetic establish only their modeled cases. |

[Phase 7A SMT obligations](../verification/phase7a_transition_obligations.smt2) derive release safety from actual abstract post-state changes, enforce matching durable acknowledgments, compare applied restore state to the checkpoint, and derive (D.3) for arbitrary monotone two-path Boolean functions on three roots. The epoch, revocation-update, bound-acknowledgment, stale-history, omitted-path and missing-durability controls return SAT. Their unmutated safety counterparts return UNSAT within the stated model. Reachability controls prevent treating inconsistent preconditions as safety. Python and Z3 remain separate bounded models without machine-checked implementation refinement.

## Reproduction and interpretation

```sh
node scripts/check_original_js_fixtures.cjs
python3 -m unittest -v
python3 appendix_bcd_validation_engine.py --seed 20261211 --summary-only --json-out validation_report.json
python3 scripts/phase7a_report.py --baseline /path/to/pinned-checkout --output phase7a_report.json
```

The report command can omit the baseline path to run only current checks. `scripts/phase7a_legacy_repro.py` runs the legacy counterexample inputs directly against the pinned sources. The complete engine JSON exports stage inputs, cuts and exposure witnesses for inspection. The exact trajectory optimizer rejects a failure-state family larger than 2,000 before running; that outcome is a search limit. Individual cut enumeration and large horizon resource bounds remain research obligations.

The remaining evidence requirements include physical trust-domain independence, implemented protocol liveness, transaction-valid migration, actual hardware custody and attestation, native Bitcoin post-quantum security, quantitative deployment resilience and independent scientific replication. All results in this audit are Proposed / Modeled.
