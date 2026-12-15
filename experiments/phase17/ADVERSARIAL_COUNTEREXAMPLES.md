# Phase 17 — Adversarial Counterexamples and Exhaustive Falsification Boundaries

**Author:** Don Michael Feeney Jr. · Member of Information Physics Institute  
**Machine-Readable Evidence:** [COUNTEREXAMPLES.json](COUNTEREXAMPLES.json) · [EXHAUSTIVE_ENUMERATION.json](EXHAUSTIVE_ENUMERATION.json) · [REGTEST_RESULTS.json](REGTEST_RESULTS.json) · [PHASE17B_CORRECTIVE_AUDIT.md](PHASE17B_CORRECTIVE_AUDIT.md)

---

## 1. Preserved Counterexamples (`CE-01` through `CE-12`)

Every material counterexample discovered during Phase 17 is preserved below without suppression, including counterexamples falsifying naive interpretations of the proposed architecture.

| ID | Falsified Claim / Target | Minimal Witness | Executable Evidence |
|---|---|---|---|
| `CE-01_TYPE2_CLASSICAL_BYPASS` | Off-chain Type 1 pairing prevents unauthorized settlement under $Q$. | `P2WPKH` spend forged under $Q$ with `V1=0` settles (`346/2,401` traces in Arch B). | `S01`, `EXHAUSTIVE_ENUMERATION.json`, Regtest `R1`, SMT `classical_bypass_counterexample` |
| `CE-02_UNILATERAL_STRAND_B_DECOUPLING` | Neither strand alone can authorize settlement. | Rogue Strand B settles on Type 2 without `L_A` when Strand A is off-chain only. | `S03`, Lean `unilateral_strand_decoupling_refutation` |
| `CE-03_TRANSITIVE_ROOT_COLLAPSE` | $\mathcal R_A \cap \mathcal R_B = \varnothing$ guarantees independent compromise costs. | Nominal `{a0,a1} ∩ {b0,b1} = ∅` collapses to cut `1` via shared infra `s1 -> {a0,a1,b0,b1}` (`238/512` topologies). | `S04`, `EXHAUSTIVE_ENUMERATION.json`, Lean `nominal_disjointness_insufficient_on_closure`, SMT `transitive_shared_root_collapse` |
| `CE-04_WITHHOLDING_LIVENESS_FAILURE` | $g(b)+P < q \le n-f$ ensures liveness and safety. | `n=5, g=1, P=1, f=1, q=3` passes nominal (`2<3<=4`) yet deadlocks with 2 withholding + 1 offline (`470/4,355` tuples; min `n=2,g=0,P=1,f=0`). | `S12`, Lean `quorum_withholding_counterexample`, SMT `quorum_nominal_passes_withholding_fails` |
| `CE-05_HONEST_INTERSECTION_FAILURE` | $g(b)+P < q \le n-f$ gives honest quorum intersection. | `631/4,355` tuples pass nominal while failing Byzantine honest intersection (`min n=2,g=0,P=0,f=1`). | `EXHAUSTIVE_ENUMERATION.json`, SMT `quorum_byzantine_intersection_exact` |
| `CE-06_POST_AUTH_STATELESS_REVOCATION_BYPASS` | Transaction-time $\neg R(x,t,s)$ prevents settlement of revoked txs. | Trace `["auth_honest","auth_honest","revoke","settle"]` succeeds on stateless C1 (`24/2,401` traces) and unmodified Regtest. | `S08`, `EXHAUSTIVE_ENUMERATION.json`, Regtest `R1`, Lean `stateless_post_revocation_separation` |
| `CE-07_STRICT_WATERMARK_CONCURRENCY_DEADLOCK` | Strict $\omega_{t+1} > \omega_t$ supports concurrent operations. | Two txs in block `101` (`w1 = w2 = 101`) deadlock on `strict_external`. | `S11`, Lean `strict_same_block_watermark_deadlock`, SMT `strict_same_block_watermark_deadlock` |
| `CE-08_CONSERVATION_WITHOUT_AUTHORIZATION` | $Y_t + Z_t + e_t = Y_0 + G_t$ proves authorization integrity. | Classical-break theft `Z_t = 99,990,000, e_t = 10,000` satisfies `Y_t + Z_t + e_t = Y_0 + G_t` (`conserved=True`). | `S01`, Lean `conservation_without_authorization`, SMT `conservation_without_authorization_sat` |
| `CE-09_REORG_SIBLING_SUM_OVERSTATEMENT` | Ledger balances remain valid across reorgs without LCA rewind. | Sibling exit sum gives `Z_sats = 199,970,000 > rhs = 100,000,000` (`conserved=False`). | `S10`, Lean `reorg_sibling_sum_overstatement` |
| `CE-10_CROSS_EPOCH_ACCUMULATION` | Threshold $q$ resists accumulation across rotating epochs. | Capturing `2` shares in epoch 1 and `1` in epoch 2 reaches `q=3` without epoch separation. | `S13`, Lean `cross_epoch_accumulation_split_horizon`, SMT `cross_epoch_accumulation_unseparated` |
| `CE-11_PARTIAL_SIGHASH_INTENT_SUBSTITUTION` | Partial tx commitments / `ANYONECANPAY` bind settlement. | Appending `49,980,000` sats attacker output passes `SIGHASH_ANYONECANPAY` in Arch B. | `S06`, Lean `canonical_intent_ambiguity_refutation` |
| `CE-12_P2TR_NUMS_KEYPATH_Q_BYPASS` | Taproot script-tree conditions survive $Q$ via NUMS internal key. | Shor recovers `dlog(P)` for internal key $P$, computing tweaked key $Q_{\text{tap}}$ and spending via key-path, bypassing `<hashA>` leaf. | `S15`, Regtest `R2` |

---

## 1B. Preserved Phase 17B Audit Counterexamples & Verified Fixes (`CE-B01` through `CE-B10`)

Every defect confirmed during the Phase 17B audit was reproduced against baseline `e95aa69` prior to remediation, verified rejected by the corrected artifacts, and archived in [COUNTEREXAMPLES.json](COUNTEREXAMPLES.json) (`S16`–`S20`, [PHASE17B_CORRECTIVE_AUDIT.md](PHASE17B_CORRECTIVE_AUDIT.md)):

- **`CE-B01` (Multi-input primary-only bypass):** Unverified 2nd input accepted in Phase 17A -> rejected (`missing_per_input_witnesses` / `input_1:...`, `S16`, Z3 `multi_input_*`, Regtest `R5`).
- **`CE-B02` (Unauthenticated wrapper watermark):** Stale signed intent paired with spoofed `claimed_watermark=(999,1)` -> rejected (`rejected_c2_watermark_mismatch`, `S17`, Z3 `authenticated_watermark_blocks`).
- **`CE-B03` (Caller `trigger_block` bypass):** Untriggered vault finalized with caller `trigger_block=0` -> rejected (`rejected_c2_vault_not_triggered`, `S18`, Z3 `stateful_trigger_blocks`).
- **`CE-B04` (WOTS key reuse):** Repeated distinct signings on same `WotsKeypair` + two-signature / multi-sig forgery without `secret_seed` -> blocked via `ManagedWotsSigner`, `MerkleWotsTree`, and `consumed_ots_leaves` (`S19`).
- **`CE-B05` / `CE-B06` (Lean vacuity & circular provenance):** Unconditional `noClawbackBefore` derived `False`; combined `pqUnforgeable` skipped per-strand/slot proof -> fixed with non-vacuity and desync Lean theorems (`Phase17Proofs.lean`).
- **`CE-B07` (Omitted classical hybrid check):** Empty `classical_sigs` accepted in `C1`/`C2` -> rejected (`invalid_classical_hybrid_sig`, `S20`).
- **`CE-B08` (Missing `tx_version` / `nSequence` / prevout binding):** Fixed via structural injective `encode_*_bytes()` + SHA-256 (`S20`, unit regression).
- **`CE-B09` (Unconstrained recovery dest, single-lane `bump_epoch=True`, missing `G_sats`, reorgs):** Pinned `recovery_dest` (`S17`), full committee epoch rotation (`S07`), external inflows in `G_sats` excluding spent overlap (`S20`/`S10`), and chain `reorg_to` (`S18`).
- **`CE-B10` (Documentation overstatement):** Audited and bounded explicitly across Phase 17 manuscripts (`PHASE17B_CORRECTIVE_AUDIT.md`).

### Release-Candidate Hardening Boundaries (`H1`–`H6`)

Additional counterexamples isolated and blocked during release-candidate hardening (`Phase17Proofs.lean`, `obligations.smt2`, `test_phase17.TestHardeningObligations`):
- **`H1` Malformation Rejection:** Duplicate inputs (`duplicate_input`), invalid monetary ranges (`<= 0` or `> MAX_MONEY_SATS`), invalid `locktime`/`tx_version`, malformed thresholds, and unsupported architectures/routes.
- **`H2` Heterogeneous Input Policy Collapse:** Silently inheriting `inputs[0]` policy downgrades higher-assurance inputs (`policy_collapse_without_heterogeneous_check` in Lean; `heterogeneous_policy_collapse_bypass` in Z3); explicit non-downgrade `target_policy` rules reject policy stripping.
- **`H3` Future Unanchored Watermarks:** Unanchored `wm=(250, 1)` at chain height `101` (`S17`: `future_unanchored_watermark`, Z3 `future_unanchored_watermark_bypass` -> blocked by `AuthenticatedChainAnchor`).
- **`H4` WOTS WAL & Rollback Boundary:** Atomic `WotsPersistenceWAL` blocks leaf reuse across crashes and stale snapshot restores (`allow_wal_forward_sync=False`), while storage/VM rollback resistance requires hardware monotonic NV-counters beyond software WAL files.
- **`H5` Governed Recovery Union (`Authorized_1 = V1_normal ∨ V1_recovery`):** Unapproved cold-custody sweeps register `"UNAUTHORIZED"` with `discrepancy=True` until cleared by `authorize_recovery_intent`; single-key recovery cuts collapse to `1` (`recovery_single_admin_cut_collapse`).

---

## 2. Bounded 4-Step Exhaustive State-Machine Findings

Across all `2,401` (`7^4`) bounded 4-step histories over actions `{auth_honest, revoke, forge_Q, rogue_B, advance_block, clawback, settle}`:

| Architecture | Settled Traces | Initiation Violations | Total Settlement Violations | Pre-Delay Revocation Violations | Late Post-Delay Revocation Violations |
|---|---:|---:|---:|---:|---:|
| **A (Classical)** | 657 | 346 | 370 | 23 | 1 |
| **B (Off-chain Type 1 + Standard Type 2)** | 657 | 346 | 370 | 23 | 1 |
| **C1 (Stateless Conjunctive PQ)** | 267 | **0** | 24 | 23 | 1 |
| **C2 (Vault Unmonitored)** | 24 | **0** | 2 | 1 | 1 |
| **C2 (Vault + Responsive Watchtower)** | 23 | **0** | 1 | **0** | 1 |
| **C2 (Consensus-Stateful)** | 242 | **0** | **0** | **0** | **0** |

**Distinction from General Proof:** Bounded 4-step enumeration covers finite action sequences of length 4 on a single UTXO state machine; general properties across unbounded horizons are established by our Lean 4 inductive theorems (Theorem 17.1–17.10) rather than finite enumeration alone.
