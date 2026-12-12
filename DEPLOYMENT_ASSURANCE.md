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

## 10F · Migration, recovery and a limit of fixed lineage

Run `python experiments/phase10/operations.py /absolute/path/to/verified/bitcoind` under the same conditions as 10C. [Implementation](experiments/phase10/operations.py) · [live log](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49016788140/job/150768691227). The authorization binds the hash of the unsigned transaction through the challenge. A common outage and stale responses each failed quorum. With one worker stopped, two votes remained. The child writer exited after flushing the authorization and before acknowledging it. The parent reloaded the journal against its retained digest. An altered snapshot, duplicate events, stale evidence and a value change were rejected. The parent, its checkpoint and Core remained live. Whole-host recovery, checkpoint rollback together with the journal and power-loss durability are untested.

| Observed projection | Live predecessor (sats) | Pending subset (sats) | Live successor (sats) |
|---|---:|---:|---:|
| Initial |5,000,000,000|0|0|
| Recovered authorization |5,000,000,000|5,000,000,000|0|
| Confirmed |0|0|5,000,000,000|

Confirmed UTXO reads matched the single live representative. Pending is the controller's authorized amount, not mempool stock. The observed transfer changed the destination and retained the same script type. No migration to a quantum-resistant script occurred. The SDK agreed with independent per-coordinate replay on the declared projection before reversal. J₁ = 1 initiating root, J₂ = 4 assigned hours and J₃ = 20,000,000,000 satoshi-hours. Only the empty initiating trajectory was allowed. These are synthetic model scores, not observed elapsed time, real adversary optima or loss estimates.

**Counterexample F1.** After one and then two confirmations, local invalidation and three replacement blocks restored the predecessor and removed the successor. The reporting probe withdrew the projection. Fixed-lineage rollback was rejected. This is an intentionally forced fork, with no evidence about a natural reorg rate or durable finality.

### Open proof obligations and boundaries for review

- **EXT-1** Define value flows with fees, multiple inputs, change and splits. Prove conservation including exits and specify attribution before comparing exposure. The changed-value rejection used a synthetic event, not an observed fee estimate.
- **EXT-2** Define branch-indexed lineage, checkpoint invalidation and reward reversal. Prove a unique active representative per branch and demonstrate replay equivalence under switches before post-reorg reporting.
- **EXT-3** Bind independently administered observations, trusted time, authenticated checkpoints and deployment binaries to the precise script and authority inventory. Establish the relevant event equivalence in both directions. Model replacement, revocation, recovery and correlated faults. The separate evidence and process experiments do not supply this end-to-end link.

These remain outside CSTRAT. The scoped experiment supports a conditional engineering argument only. Shared physical dependencies, actual architecture membership, exhaustive Python refinement, production security and any integrated A verdict remain unresolved. Campaign III requires independent scientific review.

## Engineering handoff

[Machine-readable observations and job IDs](experiments/phase10/observations.json) record implementation head `4716b6d6e0665c769703f52f7a47c57da905fec8` and PR checkout `1ab4dbe4a17a8ea12f220b63d150aa39db055e77`. All applicable workflows passed. The Lean job reproduced the frozen axiom JSON. The pre-existing formal job used Z3 4.13.3. The new finite relation checks were run with Python. Each SDK job on Python 3.11.18, 3.12.16, 3.13.18 and 3.14.10 passed 130 tests on each installed distribution. The Regtest job passed 13 Phase 10 methods and the three live drivers. The archival mainnet job was skipped. The Campaign II gate is qualified within this single-host laboratory scope only.

Reproduce from a clean checkout of the recorded head using the four workflows and their pinned inputs. For the Phase 10 subset install the project in an isolated CPython 3.12 environment with cryptography 45.0.5, then run the discovery command and the three drivers above. Compare normalized observations, excluding temporary identifiers and elapsed times. A repeated run checks reproducibility of the same fixtures. The hosted image and transitive dependencies are not fully pinned. No release or merge is part of this handoff.

## 10G · Independent scientific qualification

### Scope and provenance

The baseline was PR #28 head `bf7f69df864e570746b9ba96a4b0479c30f21ef7`, eleven commits ahead of Phase 9 base `cdf6b81e38df2cc4d8bb69e5c73441ccfc36c2c9`. The changed surface at intake was the Phase 10 directory, this record and the Regtest workflow. The normative mathematics and historical artifacts were outside the diff. This was AI-assisted reanalysis with separately checked sources and decision rules. Independent human review remains open. The Paper III DOI is pending.

[The Campaign III protocol](experiments/phase10/QUALIFICATION_PROTOCOL.md) fixes the qualification rules. [The machine-readable record](experiments/phase10/qualification_record.json) records source and Git blob digests, per-condition reasoning, scenario decisions, controls, workflow jobs and locally executed checks. The frozen [obligation matrix](experiments/phase10/matrix.psv) was cross-checked against Phase 9: 7 hypotheses, 9 definitions, 4 lemmas, 14 theorems and 11 principles. Of 45 rows, 15 are direct checks on supplied data, 27 are conditional and 3 are hypothetical. Every row starts with deployment status unknown. An obligation reference points to a method or model rather than attesting that a deployment satisfies it.

### Mathematical and implementation findings

CSTRAT composes the residual hitting-set equivalence and exact or separately bounded search, fixed-lineage conservation and prefix extrema, and optimization over declared matched families. Its four conclusions rely on different subsets of H1–H7. For deployment, H1 and H5 need a supported dependency and asset inventory, H2 a matched adverse-event definition, H3 a causal and value-preserving fixed schedule, H4 sufficient state and a nonempty finite trace family, H6 successful exact computation where invoked, and H7 matched comparison inputs. A joint trigger, changing target semantics, a reopened lineage, an omitted dependency or an incomplete exact search violates or leaves open the corresponding premise. The Phase 9 replay matched its published source-record digest, 640 cells and 221,368 trace occurrences and all six structural intervals. These are prior computational checks reproduced here.

The selected Lean results cover relational closure, residual eligibility and cut relationships, arithmetic on a representative map, attained extrema and selected recurrence/trace/order/dominance/refinement results. Candidate job [150769283036](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49016970266/job/150769283036) compiled with Lean 4.19.0. Reappraising the 25 printed declarations reproduced the archived axiom JSON byte for byte. Fourteen declarations had no axiom dependencies and eleven used only approved logical axioms. A1 still matters: the actual declaration types and Phase 9 §9.7 give the scope for THM-008, 011, 012 and 013. The full unified theorem, lineage bijection, general search, horizon induction and Python refinement have wider obligations than those types.

Local checks covered 1,024 valid status vectors, 15,360 one-coordinate replacements, 256 eligibility masks and 2,048 single-field unknown substitutions, 648 transitions with six admitted, eight distinct structural states and 32 SDK witness profiles. The replacement test now verifies the resulting status in each case. The two boundary optima are 1 for the disjunctive fixture and 3 for its conjunctive control. The static oracle computes each coordinate from the residual root requirements and checks attained witnesses, with explicit rejection outside the registered three-stage static domain. These profiles are deterministic reference comparisons, and repeated evaluations of the same state or fixture add no independent empirical observation.

### The five-condition criterion

CSTDAF is a structured assurance argument with an executable qualification rule. Its conjunction says which evidence conditions are jointly necessary for the prescribed report. Establishing the conditions requires external appraisal and a claim-specific argument. A four-status order gives precedence to a supported violation, followed by unknown, out of scope and satisfaction within scope. Five positive inputs suffice for the reducer only when each matches the exact claim and remains current.

The typed claim binds architecture, policy, build, threat, adverse event, closed observation interval, asset population and verification domain. Each appraisal also carries a validity interval, reason and reference. The reducer checks exact identity and validity, preserves a supported contradiction, and withholds satisfaction on invalid, mismatched, stale or missing input. It cannot substantiate a source reference, attest a clock, prove inclusion between different scope identifiers or prove that a supplied appraisal covers all obligations of a condition. Duplicate agreeing appraisals have no extra weight. Supported sub-results remain scoped. Reports after resource exhaustion carry unknown unless independently certified bounds address the exact claim.

**G1, malformed reducer input.** The raw status reducer previously assumed every supplied value could participate in set construction. It now rejects values outside the declared enumeration, including mixed valid and unsupported values. Claim-aware qualification is a separate layer and preserves the low-level reducer for existing finite checks.

**G2, evidence watermarks.** The prior implementation advanced its clock before signature and stream admission. Both in-memory watermarks now advance together after authentication, identity, freshness and strict serial checks. A same-stream authenticated fresh envelope still consumes its serial even if later appraisal fails or exhausts resources. Rejection before admission leaves state unchanged. This narrows the state contract and leaves time provisioning, coordinated rollback, crash durability and cross-process continuity as external premises.

**G3, recovery interpretation.** Historical logs call the modification of a journal under a retained digest `checkpoint_rollback_rejected`. The observation establishes mismatch rejection. Retaining the digest in the still-running parent and restoring the original bytes do not test paired checkpoint and journal rollback. The driver now names the measured outcome precisely. The historical output remains attached to its original revision.

### Authenticated observations and protocol correspondence

B1 survived qualification. Separate code paths checked the detached Ed25519 signature, strict canonical JSON, anchored scope and epoch, content bytes and observer incidence. A matching observer that repeats the same omission leaves truth and membership unknown. Supplemental incidence contradicting the claim supports an E violation. Within the fixture, all eight declared architectures retain their historical cut intervals. Signer and observer errors can be correlated by host, software, upstream inventory or administrator. Anchor retirement is externally provisioned, and the tests prove no organizational key history or trusted-clock chain. Software hashes compare supplied bytes. Toolchain integrity and the identity of the running binary need additional evidence.

The Bitcoin correspondence was checked against Core tag v30.2 at `4d7d5f6b79d4c11c47e7a828d81296918fd11d4d` and BIPs 141 and 143. The selected native v0 key-hash program checks witness structure, key hash and ECDSA. Maturity uses the candidate block height and creation height. The absolute height lock compares strictly for the chosen nonfinal sequence. Relay policy checks a local mempool under that node's settings. C1 confirms that a zero-fee rejection can coexist with inclusion in a valid locally generated block. Confirmation reflects the active chain at observation time, and F1 records its reversal. Script-level locks, other witness paths, alternative authority routes and live-chain finality require separate qualification. The full source correspondence and bounds are in [the protocol](experiments/phase10/PROTOCOL.md).

The boundary-minimum identity follows from the union of feasible additional-root sets under one common graph, allowed and prior sets, cost and context. The corresponding event is a loss-of-either-control alarm. A false approval, possession of effective signing authority, a signed transaction, block inclusion and an unauthorized settlement outcome are distinct facts. The alarm cut does not give the cut for conjunction or guarantee the feasibility, inclusion or persistence of a spend. Instantiating the actual event in both directions is open.

### Operational evidence and integrated findings

CI replay at intake job [150769282964](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49016970246/job/150769282964) agreed with all three normalized Campaign I/II outputs originally logged in [job 150768691227](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49016788140/job/150768691227). The candidate checkout was `694182a905bec94c995dabe032b5499b5679ff22`. The failed FIFO job had no exact vote count and remains part of the record. A local replay of all eighteen process cells through the same OS pipe harness matched the archived votes. Loopback binding was denied before local Core startup, so the Bitcoin results come from hosted Regtest and checked logs. There were no independently operated hosts. The successful local qualification covered 17 Phase 10 methods and 130 SDK tests against the source tree. Candidate installed SDK checks also passed. Mainnet archival work was skipped in the cited PR runs.

The live fixture used one 5,000,000,000-satoshi predecessor, one equal successor, no fee and a native witness condition before and after. Approval votes bind the proposed unsigned transaction digest in the controlled driver. A child exited after flushing and synchronizing journal contents while the parent, digest and Core stayed live. The separately stipulated freshness and duplicate controls rejected incompatible transitions. The pre-reversal stock table conserves value at every stage. Its pending value is part of the predecessor's tracked stock. With dwell (0, 3, 1) hours and target cut 2, independent static scoring gives one additional initiating root, four assigned hours and 20,000,000,000 satoshi-hours. Reversal restores the predecessor, removes the successor and withdraws the old projection. The original lineage does not define a post-reversal objective. Observed expirations, process termination and ledger amounts have different epistemic status from stipulated tick and hour values.

| Reviewed claim | M | E | P | I | O | Field judgment |
|---|---|---|---|---|---|---|
| Signed agreement establishes deployment membership | Y | U | U | Y | U | Unknown |
| Inventory agrees with supplemental incidence | Y | N | U | Y | Y | Violated |
| Policy rejection entails block invalidity | — | Y | N | Y | Y | Violated |
| Alarm cut applies to this deployment | Y | U | — | U | U | Unknown |
| Separate responders retain two votes after one child stops | Y | Y | — | — | Y | Out of scope for full criterion |
| Three child responders supply three physical domains | U | N | — | U | N | Violated |
| Pre-reversal fixture establishes deployment assurance | Y | U | Y | U | Y | Unknown |
| Confirmed projection remains valid after reversal | — | U | N | Y | Y | Violated |

Y denotes supported within the indicated local scope, N a witnessed contradiction, U unknown and — outside the evaluated domain. These are descriptive reviewer judgments for distinct named claims. Per-condition evidence, reasons and boundaries are recorded in the machine-readable companion. Thirteen synthetic reducer cases produced eleven unknown, one violation and one positive control. The synthetic positive uses stipulated appraisals. The deployment-level verdict remains **unknown**.

### Comparative assessment and scientific contribution

[GSN v3](https://scsc.uk/r1386.pdf) and [OMG SACM 2.3](https://www.omg.org/spec/SACM/2.3) structure evidence-backed arguments. [NIST SP 800-160 Vol. 1 Rev. 1](https://doi.org/10.6028/NIST.SP.800-160v1r1) places assurance in security engineering. CSTDAF applies these ideas to aligning a model, route semantics and time-bound observations for each migration claim. [RFC 9334](https://www.rfc-editor.org/rfc/rfc9334.html) separates evidence appraisal, reference values and freshness. B1 demonstrates why appraisal needs independently grounded observations. The [Fault Tree Handbook](https://www.nrc.gov/regulations-legislation/nureg-series-publications/publications-prepared-by-nrc-staff/sr0492) supplies cut-set reasoning, while [Byzantine quorum systems](https://doi.org/10.1007/s004460050050) characterize quorum properties under declared faults. The process fixture measures a narrower availability contrast. [Refinement mappings](https://doi.org/10.1016/0304-3975(91)90224-P) require behavior correspondence. Agreement on registered finite cases supplies bounded evidence for that obligation.

[Crypto agility guidance](https://doi.org/10.6028/NIST.CSWP.39-upd1) and [NIST IR 8547](https://doi.org/10.6028/NIST.IR.8547) address inventories and transitions. [Loebenberger et al.](https://doi.org/10.1007/978-3-032-28946-9_5) model migration cost and lower bounds. [Fukuda and Matsuo](https://eprint.iacr.org/2026/952) address signature transition in proof-of-work settings under a different adversary and success event. Here the question is whether a conditional structural-temporal result supports a deployment claim over matching assets, time and failure semantics. [Bitcoin backbone analysis](https://eprint.iacr.org/2014/765) studies chain properties under network and hashing assumptions. Forced Regtest reversal instead tests whether an assessment is withdrawn when its chain premise fails. Operational and temporal checks are compatible with established fault injection and state-machine recovery methods, and expose limits of taking a successful exercise as qualification of an entire system.

Matched comparisons reused each selected case's recorded inputs. A structural screen consumes a declared positive cut, authentication a passing envelope, protocol a supporting decision tuple, fixed-state accounting a consistent inventory snapshot, and an operational screen a passing registered exercise. Each is evaluated only where the input exists and is applicable. In B1 a cut and a signature can meet their own checks without establishing membership. In C1 the included block distinguishes policy from validity. The pre-reversal ledger and operational run pass their scoped checks while full correspondence stays open. The last verified fixed-state snapshot survives as historical evidence but no longer describes the active chain after F1. These comparisons are descriptive, with no error rates or empirical ranking. Scientific contribution is a reproducible application-specific integration and set of falsification cases. Priority, a general assurance theorem and an end-to-end implementation refinement are unestablished.

### Remaining research obligations

- **EXT-1: Stock and flow.** Define tagged inflows, exits and fees with a conservation identity for multi-input and multi-output transfers. Supply an attribution rule with conserved shares under change, splits and merges. Prove unique accounting under partial ownership and external flows. This qualification establishes only the equal-value one-to-one case.
- **EXT-2: Branch-indexed lineage.** Parameterize projected inventory by active branch and block coordinate and preserve identity across rollback/reapplication. Develop separate estimands for branch-recomputed exposure and exposure along the operational sequence of active views. Elapsed real history survives reversal. Define atomic chain snapshots, checkpoint invalidation and proof obligations before permitting post-reversal estimates.
- **EXT-3: Correspondence.** Bind named scopes to verifiable builds, independently administered evidence, actual policies and spending conditions, trusted time and durable checkpoints. Establish both directions of required predicate correspondence. Test credential rotation, retirement, split observations and paired rollback. Study resource-aware refinement and verification of elaborated formal statements. Establish whether the true architecture belongs to any proposed completion family.

These extensions are prospective. The verified conclusion of Campaign III is that a defensible deployment claim requires jointly supported, scope-matched conditions. The finite models and controlled observations justify narrower reports and explicit withdrawals under contradictory or missing evidence.


## Integration correction — v1.4.1 candidate

The original Phase 10A–10G qualification above is historical, including its DOI status at intake. The author has reserved Paper III DOI [10.5281/zenodo.25134613](https://doi.org/10.5281/zenodo.25134613); publication is not independently confirmed. PR #27 merged to main at `cd894ccaf683fd2076e9ce7e761add4792f768d0`; PR #28 merged to the Phase 9 branch at `9903bc1dd4883c3d5f576590d87c014f28c47743`. Both published v1.3.0 and v1.4.0 tags point to the former commit, whose package is 1.3.0 and which lacks Phase 10. PR #29 integrates the latter branch into main. No historical tag is moved.

The original integrity gate rejected the editorially revised mathematical source during [run 49031123914, job 150815112429](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49031123914/job/150815112429). Sixteen of seventeen Phase 10 tests passed; the subsequent live Phase 10 steps did not run. The other three workflows passed. Comparison of the original and revised source confirms identical proof body after removing only the affiliation/DOI header lines, and identical original 26 bibliography entries. Preserve the original audited SHA-256 `bce765f56895bd09919100b4ff9d9399060830dd3d91acc28e9b8a8429fd4da2`; require exactly the integrated revision SHA-256 `71d91f6830100777de4aaf44fc656c02987dd08c3dabcfcb312b576f2e341874` at runtime. The other pins and matrix digest are unchanged. The new regression rejects altered bytes for each active pin. No automatic refresh, allow-any-revision rule or relaxed integrity test is introduced.

[Integration record](experiments/phase10/INTEGRATION_RECORD.json) records this correction separately from the original observations and qualification record. Package 1.4.1 is a candidate; require fresh CI including the live drivers, then verify the actual main merge before publishing. The unrelated archival mainnet census is not part of the PR #29 Phase 10 campaign. The overall deployment assurance verdict remains unknown. This integration is not a new scientific qualification campaign or independent external review.
