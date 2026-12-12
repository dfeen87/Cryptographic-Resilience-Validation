# Conditional Structural-Temporal Deployment Assurance: Architectural Evidence, Protocol Correspondence and Operational Validation

Don Michael Feeney Jr. · Member of Information Physics Institute  
Phase 10 research protocol v1 · 2026-12-12 · Standalone Phase 9 DOI pending publication

## Question and qualification

When do a declared dependency graph, adverse event and value-preserving schedule correspond to an observed migration? A signed graph may omit a common administrator. A governance failure may leave a script unspendable. A confirmed transfer may reverse. Each would defeat a different inference from a mathematically correct calculation.

The author-designated normative source is [the audited Phase 9 revision](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/cdf6b81e38df2cc4d8bb69e5c73441ccfc36c2c9/CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md), Git blob `62832675561631446aad5867a02a1177e8161277`, SHA-256 `bce765f56895bd09919100b4ff9d9399060830dd3d91acc28e9b8a8429fd4da2`. PR #27 stays separate. The audit in §§9.1–9.9 corrects the horizon, initial lineage, ties and comparison domains. Timing dominance needs inclusion on augmented sets. The originality assessment supports a conditional integration of existing methods. External peer review, independent deployment replication and priority remain open. The historical 9F register predates these revisions.

The written ledger has nine definitions, H1–H7, four lemmas, fourteen theorems including CSTRAT and eleven supported laws. [Lean scope](verification/lean/proof_manifest.json) and [per-declaration axioms](reports/phase9e/verified_axioms.json) govern every formal claim. Replaying audit.py on the 25 reports from [job 150760442910](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49014232638/job/150760442910) reproduced the archive byte for byte. Lean 4.19.0, 14 without axioms and 11 with only listed standard axioms. No local kernel rerun implied. CSTRAT composition, exact enumeration, bounded search, lineage bijection, full horizon induction and Python refinement remain outside this kernel evidence.

The Phase 9 head had successful computational, SDK, Lean and Regtest runs 49014232612, 49014232619, 49014232638 and 49014232959. Local CPython 3.12.8 passed 130 installed SDK tests. The independent Phase 9 replay matched six intervals and SHA-256 `3e9e4bf7779666e4032b0e353091496e7fd93de39a3946985309a9537c907b90` across 640 cells with 221,368 trace occurrences. These checks qualify reuse only.

## Proposed assurance argument

For one fixed claim, architecture digest, policy, time window, software build, event and cohort, require A = M ∧ E ∧ P ∧ I ∧ O. This is a reporting criterion. Each condition takes one of satisfied within scope, violated, unknown, out of scope. A witnessed contradiction takes precedence. Any missing, expired or unevaluated requirement prevents satisfaction. An excluded required domain prevents an integrated claim. Only five supported satisfactions for that same claim would suffice. No numeric confidence, automatic promotion or transaction permission follows.

| Condition | Necessary evidence and procedure | Defeater or unresolved premise |
|---|---|---|
| M | Match the pinned proof ledger, verify applicable hypotheses and check the specific theorem conclusion | Wrong quantifier, unmatched domain or absent hypothesis |
| E | Authenticate current inventories against external anchors, reconcile with independent observations and validate membership or bound explicit completions | Conflict, replay, missing dependency or unverified membership |
| P | Bind actual script, chain context and modeled predicate, test both decisions on Core | Additional route, counterexample or untested equivalence direction |
| I | Trace each operation to a specification, check state and witness against independent semantics within stated bounds | Truncation, invalid witness, unexplained deviation or unproved coverage |
| O | Match isolated event logs to a fixed schedule, verify restart, availability, confirmation and independent accounting | Rollback, lost state, unresolved value or missing fault evidence |

## Prospective protocol and stopping rules

Use a census of the following fixed cases. No statistical sampling, RNG seed or independent repeats. Ephemeral keys and chain IDs vary. Compare decisions and integer amounts, never randomized identifiers. Retain discrepant cases and rerun after fixes as paired checks. A missing result is unknown. Commit corrections separately from the frozen mathematics.

1. **10A** Cross-check every hypothesis, definition, lemma, theorem and law against the pinned ledger. Require a closed dependency graph, evidence source, procedure, scope and limitation per entry. Reject missing, altered and circular references.
2. **10B** Reuse 8D validation, record checks, bounded completions and reference witnesses. Compare the eight fixed 8D.3 architectures. Test valid and altered signatures, unknown or retired keys, time boundaries, replay, scope substitution, contradictory, incomplete and authentically false records. Independently compare inventory edges and software digests. An unsupported elevation of truth, physical independence or completeness falsifies the design.
3. **10C** Reuse the disconnected 8B node and 8C.1 eligibility controls. Compare unsigned and signed native witness spends, pre/post maturity and absolute lock boundaries, zero-fee policy versus block acceptance, external governance denied versus permitted. Require expected rejection reasons, accepted block observations and explicit limits on the OR interpretation. Run the four existing regression workflows excluding the unrelated archival acquisition. Stop before II unless I passes.
4. **10D** Before any deployment trial, enumerate finite assurance states and transitions, compare an independent reference and record uncovered refinement obligations. Reject an approval with any unsatisfied premise, broken witness, unhandled resource limit or invalid temporal transition.
5. **10E** Compare shared and separate process dependencies on the same host where available. Control one signer outage, common outage, interrupted channel, clock lapse and recovery. Require predicted quorum, persistence and authentication decisions. Record unavailable host and hardware boundaries as unknown.
6. **10F** Compare confirmed, interrupted, restarted, duplicate, stale, rolled back and reorganized transfers against the initial cohort. Require independent replay and exact one-to-one accounting before objective comparison. Reject mismatched fees, lineage or reorgs from theorem scope and log new proof obligations. Require all applicable workflows before closing II.

Campaign III and scientific closure are reserved for independent review. No live mainnet observation, production credentials, distribution release or execution path in the SDK. Test only disposable disconnected Regtest nodes and synthetic evidence. Hardware attestation is unsupported.

Design Top-Down. Verify Bottom-Up. Iterate Across.

## 10A · Traceability

[Contract v1](experiments/phase10/matrix.psv) uses UTF-8 pipe-separated fields. H1–H7 expand CRV-HYP-001. Each row names an engineering check, its required evidence, a reference at the pinned commit, its primary condition, scope, limitations and prerequisite IDs. References locate existing methods, never evidence of a deployment. Dependencies are trace links, including optional comparisons and bounded cases. Apply §9F A–D separately. Direct checks cover submitted data. Conditional checks require additional correspondence. Hypothetical entries retain unobserved coverage assumptions. All deployment statuses start unknown.

**Scope discrepancy A1.** The frozen manifest lists the right declarations but the descriptions of THM-008, 011, 012 and 013 respectively describe recurrence, overstate explicit augmentation, describe predicate inclusion and describe dominance. For Phase 10 use §9E and [Lean statements](verification/lean/CRV.lean) at lines 248, 359, 368–388 and 389. They establish nested attained extrema, generic predicate inclusion as a premise to residual ordering, integer dominance and ties with a separate fiber lemma, and finite-valued completion contraction. The written argument supplies augmentation. This resolves the metadata ambiguity here without changing any Phase 9 bytes. The audit was AI-assisted reanalysis, with no independent institutional review claimed.

Run `python3 experiments/phase10/contract.py` and `python3 -m unittest discover -s experiments/phase10 -v` from the repository root. CPython 3.12.8 validated all 45 entries, five pinned digests and the axiom inventory. Duplicate, missing, elevated, dangling, cyclic and altered cases were rejected. The first protocol commit passed all four CI workflows. Job 150765082226 confirmed the archival census was skipped.

## 10B · Authenticated inventory v1

[Verifier](experiments/phase10/evidence.py) and [test vectors](experiments/phase10/test_evidence.py) extend the 8D.2 engine outside the installed SDK. Install the SDK and `cryptography==45.0.5` in a research environment. Use the 10A discovery command. No new SDK dependency.

Wire format is bounded canonical ASCII JSON (sorted keys, compact separators, integer numbers only, no duplicate keys) with exactly FIELDS, schema version 1.0.0 and a detached 64-byte Ed25519 signature over DOMAIN followed by the exact bytes. One producer authenticates the complete architecture, evidence bundle, completion policy and software manifest. Each record must bind the same source and match supplied bytes through 8D. The separately supplied Anchor fixes the public key, enabled flag, source, scope, epoch, validity and SHA-256 of the canonical architecture/policy pair. Revoke by withdrawing the anchor. Rotation requires a new pinned epoch and retirement of the previous verifier. Trust distribution, trusted time, durable checkpoints, collection integrity and observer independence are external premises.

The verifier accepts inclusive integer UTC windows up to 300 seconds, checks record age, advances a serialized per-stream clock and consumes strictly increasing authenticated serials even for contradictory claims. A fresh process must restore the checkpoint or retire the epoch. Software checks compare all named artifact and dependency digests with separately supplied bytes. This supports identity agreement only. Supply an independent incidence set for reconciliation. Absence of observations keeps the result unknown. Hardware identity, build-chain certification and physical separation are unsupported.

**Results.** CPython 3.12.8 with cryptography 45.0.5 passed seven cumulative test methods. All eight 8D.3 fixtures agreed with bounded independent references. The governance intervals were [2,2] for separate declarations, [1,1] for each shared host, implementation, administrator, recovery or mathematical dependency, [1,2] for incomplete coverage and [3,3] for stronger governance. Settlement and declared disjunction stayed [1,1]. These are deterministic reuse checks. Tampering, wrong trust context, replay, clock rollback, scope change, record conflict, stale data and software mismatch failed closed.

**Counterexample B1.** A valid signature and a matching observer both omitted the same common host. Agreement passed. Supplying both hidden edges caused rejection while authentication remained satisfied. Neither result establishes physical truth. No automatic E satisfaction is implemented.

## 10C · Protocol qualification

[Source correspondence, assumptions and reproduction](experiments/phase10/PROTOCOL.md) · [Regtest driver](experiments/phase10/regtest.py). Local macOS denied the loopback bind before launch. [CI job 150766471492](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49016102501/job/150766471492) ran the actual probes on CPython 3.12.16 and the checksum-pinned Core 30.2 archive for head `014b2debcb53600447e153cbf01d20bfa0375c2b`, checkout `7764a0ef83a9f5b9107934b798c4b2e4a1589a66`.

| Probe | Observed decision |
|---|---|
| Coinbase depth 99 → 100 | premature spend → allowed |
| Unsigned native witness input | witness program hash mismatch |
| Candidate height equal to lock → above lock | non-final → allowed |
| Same signed spend labeled denied and approved externally | allowed in both policy probes |
| Zero fee | min relay fee not met, then included by generateblock with one confirmation |

**Counterexample C1.** Treating relay eligibility as block validity misclassifies the included zero-fee spend. External approval labels are a negative control for an input absent from the protocol. The observed vector supports the tested script and context only. THM-004 applies to a declared loss-of-either-control alarm. It cannot generally be used for actual unauthorized settlement. No observation establishes a cryptographic break, post-quantum settlement or a complete attack model.

**Campaign I gate.** The four head runs succeeded (49016102493 SDK, 49016102474 Lean, 49016102505 computational including formal, 49016102501 Regtest including the seven contract methods). Archival acquisition was skipped. The traceability, authentication, uncertainty, protocol and regression gate permits scoped Campaign II experiments. This gate does not satisfy A.

## 10D · Finite verification register

[Transition implementation](experiments/phase10/model.py) · [exhaustive checks](experiments/phase10/test_model.py) · [separate witness evaluator](experiments/phase10/oracle.py). CPython 3.12.8, SDK 1.2.0, 13 cumulative tests passed. Explicit finite enumeration with executable reference relations, no admitted axioms or new kernel proofs. Assumes Python semantics, trusted harness, exact integers and the specified finite domains.

| Statement and hypotheses | Verification and result | Exclusions |
|---|---|---|
| D1. Satisfaction iff every scoped input is satisfied. Replacing one input with any non-satisfaction cannot create satisfaction | All 1,024 vectors and 15,360 replacements matched an ordered reference | Abstract statuses cannot authenticate evidence. The criterion has no permission output. |
| D2. Require authenticity, identity, consistency, freshness, completeness, sufficient resources, a valid witness and matching boundary | All 256 masks and each one-field unknown substitution rejected whenever required. Only all true admits computation | Predicate extraction and trusted clock are assumptions. 10B exercises concrete negative cases. |
| D3. Accept exactly initial → authorized → confirmed with next serial, valid evidence and equal nonnegative amounts | Independent relation table over 648 combinations, values 0–2, serials 0–3, three stages, three event names and two validity states. Six accepted, all conserved live stock with pending as a subset | No split, reorg or concurrent schedules |
| D4. Under distinct unit roots a,b,s, governance a AND b and settlement s | Eight states give union cut 1 and conjunction cut 3 | Fixed alarm only |
| D5. Exact static witness attainment and optimum under DEF-007 | 32 SDK profiles with values 0/2, middle dwell 0/1, thresholds 1/2, predecessor a, successor a or a AND b and static budgets 0/1. Closed-form remaining-root counts and direct trace enumeration matched all three coordinates. Altered J1 values, traces and unknown results rejected | No dynamic adversary, reductions or general refinement |
| D6. Assessment code has no explicit imports of experimental execution modules | AST import check passed on the SDK and four assessment modules | Syntactic check only. No proof against dynamic execution or arbitrary code |

The check covers the selected Python functions on these finite inputs. It does not discharge full H1–H7 correspondence. Proceed to controlled process tests only.

## 10E · Process deployment and fault protocol

[Driver](experiments/phase10/processes.py). Run `python experiments/phase10/processes.py /absolute/path/to/verified/bitcoind`. Each case starts a new synthetic service group within the isolated node lifetime. One group colocates three HMAC responders in one child. The other spawns three separate children. A single coordinator knows all ephemeral keys. Use domain-separated request/reply MACs, distinct worker IDs, a random challenge, an epoch, a proposal, and a two-tick freshness limit. Count each identity once. Two of three responses are required. The parent and OS are common causes in both deployments.

Predictions are three valid votes in healthy and newly provisioned recovery cases, zero versus two after terminating the first child, zero after terminating all children, one when two replies are discarded and zero for stale, old-challenge or altered messages. Termination is real. Loss is injected at the pipe reader. The clock and approval services are fixtures. This experiment tests availability and message checks, never the ability to forge a signature or a value of the compromise cut. Recovery here is clean reprovisioning. Persistent migration recovery is a separate test.

**Failure E1, retained.** [Job 150767665660](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49016461286/job/150767665660) stopped on shared/lost. Skipping two reads left two replies in the same FIFO. The third read retrieved a differently addressed response and authentication rejected it. The failed job did not log an exact count. Preserve this as a separate queued-reply control predicting zero valid shared votes and one separate vote. In the original loss comparison consume and discard each selected reply so the remaining reader sees its own response. Keep the original one-vote expectation.

**Observed E2.** [Job 150767989098](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49016568105/job/150767989098), head `a69944a251d65376cb298bb7898f13875b3609a2`, checkout `011a2d46e465693b02567952fc3e6b3d04126dc2`, CPython 3.12.16. All 13 checks and both process configurations passed the corrected controls.

| Valid replies | Healthy | First process stopped | All stopped | Two lost | Two queued | Stale | Old challenge | Altered | Reprovisioned |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Shared |3|0|0|1|0|0|0|0|3|
| Separate |3|2|0|1|1|0|0|0|3|

Only separate workers retained quorum after a first-process outage. These are conditional counts for one deterministic design per cell. The single runner supplied process separation, no container, physical host, independent runtime, hardware or administrative separation. Network partition behavior and independent evidence producers remain unverified.

### 10F preregistered fixture

One 50 BTC synthetic P2WPKH coinbase after maturity, one equal P2WPKH successor, no fee, no split, stages initial, authorized and confirmed. Use manual block inclusion. Require 2 of 3 process votes on the unsigned transaction digest. Stop the journal writer after persisting authorization, restore from a separate checkpoint, reject duplicate, stale, changed-value and rollback cases. Require the predecessor to remain the sole live confirmed output until inclusion. Compare confirmations 1 and 2. Only before chain reversal compare SDK ledger and independent static zero-budget witness replay under one shared mathematical root, threshold 2 and assigned dwell [0,3,1] hours. Expect (1,4,20000000000) in model units. Invalidate the inclusion block and build an alternate branch. Require withdrawal of the confirmed projection. No post-reorg objective. Logical hours are stipulated, never derived from runner time.
