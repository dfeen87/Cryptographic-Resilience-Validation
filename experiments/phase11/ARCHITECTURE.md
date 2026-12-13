# A conditional architecture and its failure boundary

**Don Michael Feeney Jr. · Phase 11**

[Mathematics](MATHEMATICS.md) · [Evidence](EVIDENCE.md) · [Threat profiles](scenarios.py) · [Regtest experiment](regtest_epoch.py)

## Two outcomes and two verifiers

1. A governed service can refuse to initiate a payment, issue an instruction or release a resource it exclusively controls.
2. An external settlement system can independently decide whether a supplied transaction spends an output.

For an outcome of type 1, the positive model assumes an unavoidable, stateful enforcement boundary. A physical interlock requiring independent live acknowledgments on separately protected inputs is an idealized example. The boundary itself, replacement authority, firmware, provisioning and emergency operation must be in the dependency model. A single override capable of producing the outcome is another accepted route. If no origin or state distinction survives the assumed break, the public simulation argument rules out containment with useful legitimate service.

For type 2, model the actual final acceptance rules. A wallet overlay that never issues a payment can still coexist with a valid spend at that boundary. Under [BIP 141](https://bips.dev/141/) and [BIP 143](https://bips.dev/143/), a native P2WPKH spend uses the matching public key, its signature and the applicable transaction and chain conditions. An external epoch or approval set in this experiment is absent from that rule. Given the matching public key, a defeated signature assumption and all other eligibility conditions, the classical route remains. A threshold made entirely of defeated signature checks also fails when all required public material is available. No modification to Bitcoin consensus, wallet implementation or real network is proposed or exercised.

## Reference contract for an exclusively governed resource

Treat this as a specification for a future implementation. Each transition below carries assumptions that need independent evidence. The synthetic model compiles selected effects into accepted routes. The Regtest demonstration implements only a narrow external receipt check.

| State or transition | Required enforcement | How to falsify a favorable assessment |
|---|---|---|
| Provision | Pin the resource, network, action schema, lane identities, failure scopes, active credential per lane, recovery rule and independent freshness reference. Establish why each grant is unavailable after the classical break. | A common build signer, custody operator, power controller, key source, reset service, verifier or auditor creates corresponding common roots or alternative routes. |
| Observe | Obtain the active chain and inventory, branch identity, policy generation and nondecreasing external watermark. Separate wall time from block position. | Conflicting observations share one persistent explanation. An empty admissible set, unknown anchor or missing current history prevents a favorable verdict. |
| Propose | Bind the full canonical intent to the domain and action, predecessor identifiers, amounts, outputs and destinations, change, fee, network, active policy digest, version vector, branch anchor, expiry and unique request identifier. | Ambiguous parsing, unspecified change or signed subsets can authorize a different outcome. Treat each such accepted outcome as a separate probe. |
| Approve | Count distinct currently eligible lanes on that exact intent. Require all mandatory mathematical and physical checks on the **same** action. Unknown or stale credentials contribute no vote. | Replaying one voter, mixing statements or counting two receipts under one compromised root invalidates the claimed margin. |
| Commit | Independently re-evaluate the active state and irreversible authority record. Atomically consume the identifier or reservation and control the resource effect. | Escaped pre-authorizations, competing commits and unmediated execution are alternate routes. Atomicity, crash recovery and exactly-once application need a concrete protocol. |
| Renew | Freeze or explicitly model overlap. Provision independently generated authority through a surviving channel. Retire old acceptance before reopening and advance a durable watermark. Keep the learned adversarial state. | Public derivation from old credentials, a copied seed, pending delegation, early provisioning exposure or restoring old policy state defeats the hard-reset premise. |
| Recover | Use an independently governed recovery rule bound to predecessor and successor configuration. Include every controller it can install and how long that power lasts. | A classical-only appointment or a single administrator over the required recovery quorum defeats independent primary lanes. |
| Reverse | Replay the active inventory from the common ancestor. Invalidate stale decisions, retain elapsed exposure and known information, and re-evaluate each restored output at the actual final verifier. | A returned output can be spendable with bytes already outside the service. A watermark controlled by the same snapshot may also rewind. |

The watermark contract requires a trustworthy reference outside the rollback set. Simple replay of a locally authenticated record provides no such guarantee. A design could quarantine on uncertain freshness, but must then account separately for service interruption and any time assets remain on an old route. Requiring a quorum and halting forever is excluded by the service requirement. The calculations establish existence of an honest route or an omission margin where stated. They do not implement distributed consensus, asynchronous reconfiguration or a liveness proof.

## What must really be independent?

* **Mathematics.** Separate predicates represent stated assumptions. [FIPS 204](https://doi.org/10.6028/NIST.FIPS.204) and [FIPS 205](https://doi.org/10.6028/NIST.FIPS.205) specify ML-DSA and SLH-DSA. The experiment assigns symbolic controls to illustrate distinct assumptions, a common verifier, or both already lost. It runs neither primitive. Neither standard establishes independence of installations.
* **Physical custody.** Identify which lane devices, interlocks, backup media, hardware roots, communication paths and provisioning sources one incident can influence. Include privileged state import, manufacturing and recovery. Independent failure labels require evidence.
* **Administration.** Trace who can change policy, software, identities, clocks, evidence or lane membership, including outsourced and emergency access. Separate processes or different key names can all share one authority.
* **Information.** Even independent operational scopes can carry deterministically related data. Test which observed functions reveal additional grants. The [linear example](INFORMATION.md) shows that a token outside the required route can determine the remaining answers.

A useful construction can use a surviving physical distinction without asserting a new cryptographic hardness assumption. It then depends on that physical and operational premise. Independent uniform private state in the guessing experiment likewise needs a private source and interface. Public governance alone cannot bootstrap unavailable authority from fully copied state.

## From CSTRAT to CSTDAF

Apply the five [CSTDAF conditions](../../DEPLOYMENT_ASSURANCE.md) to the **same** claim, time window, implementation, event and asset cohort. Mathematical correctness under a granted failure model supplies only part of the argument.

| Dimension | Evidence in this phase | Outstanding obligation |
|---|---|---|
| M · mathematics | Written conditional proofs, independent finite calculations, selected Lean statements | Review of the full proofs, formal matching, information model, optimizers and common-history assumptions |
| E · architecture | Explicit alternate worlds, common roots and contradiction tests | Authenticated complete deployment inventory, physical separation, real capacity bounds and trustworthiness of each source |
| P · protocol | Isolated P2WPKH counterexample to lifting external expiry to settlement | Full accepted-route semantics for any proposed resource, recovery path, pending operation, maturity and branch condition |
| I · implementation | Research code and independent small-instance oracles | Refinement of real verifier, concurrency, durable state, fresh provisioning and effects of actual cryptographic failures |
| O · operations | Disposable Regtest reversal and synthetic service/renewal comparisons | Observed outages, recovery, timing, active-chain monitoring and adversarial validation in a qualifying environment |

The specific claim that the tested external expiry invalidates the already signed transaction at settlement is **contradicted**. The integrated qualification of a proposed deployment is **unknown**. Both findings are compatible with a positive containment theorem about a different, exclusively governed endpoint.
