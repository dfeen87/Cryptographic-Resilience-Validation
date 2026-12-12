# Validation scope and outstanding obligations

## Corrected in this candidate

- Retain historical JS baseline safety fixtures separately from reconstructed plane models. Validate exact topology equality in Node.
- Reject unknown uncertainty-component IDs; evaluate the baseline uncertainty lower bound against the budget-adjusted target.
- Do not infer architecture-wide recovery, temporal or exposure evidence from unrelated standalone experiments.
- Export randomized graph queries, stage hypergraphs, UTXO script inputs, failure families and optimizing J3 exposure traces.
- Validate UTXO integer amounts, migration stages, duplicate credentials and failure budgets. Model explicitly conjunctive pre-migration roots as separate required components.
- Reject compromised or reused replacement credentials and release epoch regression; preserve original source and counterexamples.
- Complete the supplied truncated regression suite. Replace the old pytest assumptions about D6 acceptance with tests for the new evidence model.
- Formal v4: exact maximum, release relation derived from an abstract guard, mutation witness and bounded necessity witness; distinguish satisfiability from liveness.

## Not established / required before scientific release

- Full manuscript-to-code traceability audit against the frozen PDF (including page references). The supplied traceability table is a candidate, not independently certified.
- Original JS common-mode injection equivalence beyond the baseline fixtures; reconstructed ablations are distinct experiments.
- D7 policy completeness and independent assurance of every authority-bearing path. The OR-of-family-break/quorum-compromise targets are an explicit modeled assumption, not a derived real authorization policy.
- Separate availability propagation semantics, Byzantine protocol progress under synchrony and failure assumptions, actual signed durable checkpoint certificates, unique commitment per sequence and operational recovery.
- Containment state-machine refinement proof, real persistence across process restart, verified revocation at every applicable verifier, and explicit residual Layer-1 exposure accounting after release. Abstract guard inputs are not operational facts.
- Model migration as actual transactions and policy updates, with fixed on-chain scripts until confirmed replacement, asset conservation, reorgs, fee congestion and censorship. Current stage-specific script targets and sweep schedules are supplied experimental fixtures, not verified transaction schedules.
- Expand independent adversarial trajectory solvers and randomized inventory tests, include persistent compromise/recovery models and resource limits. Report unfinished searches distinctly from infinite cuts. Existing bounded DP is not a proof of production behavior.
- Independently evaluate every D.12 predicate with evidence bound to the specific architecture and admissible trajectories. Current evidence bundle accepts caller-supplied assumptions; never interpret modeled acceptance as operational certification.
- H01–H06 require exact manuscript criteria and matched controlled comparisons. H02 and H06 remain not established; other modeled deterministic comparisons are not broad empirical falsification.
- SMT Q1/Q2 use abstract commit-soundness and retention assumptions; Q3/Q7/Q10 are existential feasibility; Q5 checks an abstract transition guard; Q8 assumes the residual lower bound; Q9 checks the definition. Q11/Q12 are bounded counterexample controls. None establishes implementation conformance.
- Independent scientific replication, hardware custody and attestation, live cross-runtime parser tests, and production deployment assurance remain outstanding.

No changes to the frozen paper or AILEE v10.8.0 Observed evidence are authorized by this repository.

## Phase 7A audit status

The [Phase 7A audit and conformance matrix](PHASE7A_ADVERSARIAL_AUDIT.md) supersede earlier candidate claims about verification coverage. The [counterexample registry](../reports/phase7a_counterexamples.json) and [execution report](../reports/phase7a_experiment.json) preserve the observed behavior of the pinned computational baseline and the outcomes of the corrected modeled checks.

- An independent bounded oracle now evaluates raw dependency graphs and migration traces. The two production cut solvers still share a propagation implementation; their agreement is a regression check within that implementation.
- Availability fixtures explicitly model their outage dependencies. General availability and liveness, the authorization-path inventory, root-to-replica fault mapping and end-to-end Byzantine state-machine correctness remain open.
- The fixed-schedule migration evaluator enforces explicit modeled remediation and separates governance takeover from per-output spends when the fixture declares that scope. Bitcoin transactions, reorgs, durable continuity and verifier-wide revocation remain outside its model.
- The envelope evaluator rejects contradictions and retains unknown predicates where evidence remains unbound or incomplete. No H01–H06 manuscript-level falsification is claimed.
- SMT v4 remains the historical check set. Phase 7A adds bounded state-effect, restore, restart and cut obligations. Protocol liveness and a refinement proof relating the Python engine to the SMT abstraction remain open.

## Phase 7B scope

The [mathematical audit](PHASE7B_MATHEMATICAL_AUDIT.md) derives structural and temporal conditions independently and records qualifications to Proposition C.3(iii), the availability wording in B.3, and the numerical checkpoint soundness bound. The [frozen protocol](PHASE7B_EXPERIMENTAL_PROTOCOL.md) and [comparative results](PHASE7B_COMPARATIVE_RESULTS.md) document the new factorial models, seeded graph, trajectory and settlement experiments and preserve the historical provenance classes.

The frozen study supports controlled claims about declared graph incidences and short, modeled schedules. General search performance, physical root mappings, Byzantine protocol progress, actual Bitcoin scripts and settlement, concurrent state histories and proof of implementation refinement remain open. Larger root inventories are paired with small target families, and the stated bounds and wall-clock limits apply per query. The examination does not establish any manuscript-level H01–H06 verdict beyond NOT ESTABLISHED.

## Phase 7C scope

The [frozen confirmatory protocol](PHASE7C_CONFIRMATORY_PROTOCOL.md), [robustness results](PHASE7C_STATISTICAL_ROBUSTNESS.md), [sensitivity analysis](PHASE7C_SENSITIVITY_ANALYSIS.md) and [scientific findings](PHASE7C_SCIENTIFIC_FINDINGS.md) cover paired synthetic populations and 32 independent seed clusters. Timeouts based on candidate counts can limit witness enumeration separately from the optimum cardinality. Descriptive subgroup results are conditional on the generator and may combine resource or trajectory factors indexed by the same seed. Completion-conditioned comparisons omit incomplete pairs and must be interpreted alongside remaining assets and unconditional exposure. H01–H06 remain NOT ESTABLISHED. No synthetic result establishes physical independence, production assurance or native Bitcoin post-quantum enforcement.

## Phase 7D formal scope

The [frozen formal specification](PHASE7D_FORMAL_SPECIFICATION.md), [invariant report](PHASE7D_INDUCTIVE_INVARIANTS.md), [transition verification](PHASE7D_TRANSITION_VERIFICATION.md) and [implementation conformance](PHASE7D_IMPLEMENTATION_CONFORMANCE.md) establish conditional induction and finite projection evidence for wallet/settlement counters, checkpoint and recovery transitions. Direct settlement is exposed in a reachable counterexample even after successful wallet recovery. The finite quorum model distinguishes union fault bounds from per-operation budgets and does not prove real reconfiguration. Protocol liveness, arbitrary topology, real attestation, full transaction replay semantics, consensus reorganization and refinement against AILEE remain open. H01–H06 remain NOT ESTABLISHED. See the [scientific findings](PHASE7D_SCIENTIFIC_FINDINGS.md).
