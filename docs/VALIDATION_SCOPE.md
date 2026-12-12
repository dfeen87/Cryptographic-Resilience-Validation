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
