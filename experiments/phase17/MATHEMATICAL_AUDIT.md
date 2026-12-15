# Phase 17 — Independent Mathematical Audit of the Complementary Authorization Architecture

**Author:** Don Michael Feeney Jr. · Member of Information Physics Institute  
**Baseline Audited:** Repository `origin/main` at [`ea65e26`](../../README.md) (v1.6.0 + PR #34) and frozen verification commit `3f6caa8919ac279f8e5f0733fb69470b24ea9e86` (Phases 11–16B)  
**Target Subject:** Proposed *Complementary Authorization Architecture for Bitcoin* (uploaded poster and [README proposition](../../README.md))  

---

## 1. Executive Audit Determination

The proposed Complementary Authorization Architecture is **not mathematically consistent as stated without qualification**, because three critical gaps break the target implication $V_2(T,s)=1 \implies V_1(x_T,t,s)=1$ under the infographic's stated abstractions:

1. **Type 1 / Type 2 Enforcement Separation:** An off-chain institutional pairing $V_1$ (Strand A $\land$ Strand B) exerts **zero unavoidable control** over an independent external Bitcoin verifier $V_2 = V_{\mathrm{BTC}}$ whenever any consensus-accepted spending path (classical `secp256k1` under $Q$, Taproot key-path, static hash-lock, or Strand-B-only quorum) bypasses Strand A or Strand B at Type 2.
2. **Temporal Unbinding and Stateless Revocation:** Even with post-quantum conjunctive signatures on both strands, $V_1(x,t,s)$ leaves authorization time $t$ decoupled from settlement time $t_s$. A stateless external verifier $V_{\mathrm{BTC}}$ cannot evaluate institutional revocation $R(x_T, t_s, s_{\text{inst}}(t_s))$ or post-authorization watermark updates $\omega_{t_s}$, so **initiation-time correspondence** does not imply **settlement-time correspondence**.
3. **Invariant Over-Simplifications:** Several poster invariants are either insufficient under full dependency models ($\mathcal R_A \cap \mathcal R_B = \varnothing$ fails under transitive shared roots; $g(b)+P < q \le n-f$ fails under adversarial withholding, honest quorum intersection, and unseparated cross-epoch overlap), overly restrictive ($\omega_{t+1} > \omega_t$ deadlocks same-block concurrency), or orthogonal to authorization ($Y_t+Z_t+e_t=Y_0+G_t$ holds identically for unauthorized classical theft).

Once these defects are repaired by (a) separating institutional state $s_{\text{inst}}$ from chain state $s_{\text{btc}}$, (b) distinguishing initiation-time correspondence from settlement-time correspondence, (c) enforcing domain-separated conjunctive post-quantum authorization over canonical total transaction digests (`SIGHASH_ALL` + context) on key-pathless outputs, (d) replacing nominal root disjointness with closure disjointness, (e) upgrading threshold and watermark inequalities, and (f) adding either delayed vault clawback (`OP_CSV` + PQ sweep) or consensus-stateful revocation, the **corrected architecture becomes mathematically sound under explicit, clearly scoped assumptions**.

---

## 2. Reconciling Existing Research Foundations (Phases 7–16B & v1.6.0)

| Existing Component | Location | Status for Phase 17 | Exact Scope & Gaps |
|---|---|---|---|
| **CSTRAT (Phase 9)** | [CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md](../../CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md) | **Applies conditionally; requires extension** | Proves cut/hitting equivalence, lineage conservation, and trace extrema for *fixed schedules* with *static declared dependencies*. Does not model interactive two-strand Type 1/Type 2 protocol enforcement, adaptive revocation, or Bitcoin consensus script verification. |
| **CSTDAF (Phase 10)** | [DEPLOYMENT_ASSURANCE.md](../../DEPLOYMENT_ASSURANCE.md) | **Applies directly as assurance gate** | Provides the $A = M \land E \land P \land I \land O$ evidence discipline, authenticated inventory schema checks (`10B`), and live Regtest protocol separation (`10C`/`10F`). Confirms external labels are absent from unmodified Bitcoin consensus. |
| **Phase 10H–10K** | [experiments/phase10k/MATHEMATICS.md](../phase10k/MATHEMATICS.md) | **Supports conservation, reorgs & root cuts** | `I1`–`I2` establish branch-local stock conservation and LCA rewind across reorgs; `J1`–`J2` establish joint persistent-root cost $\rho(S)$ and discrepancy hitting; `K1`–`K5` establish projection/audit bounds. Does not model two-strand complementary signature binding or post-auth revocation. |
| **Phases 11–16B** (`3f6caa8`) | Frozen commit `3f6caa89` (parent suite) | **Supports residual cuts, quorum windows & maintenance** | `Theorem 1–2` define $\rho_Q(S)$ and $\min_j \rho_Q(\{j\}) > b$; `quorumWindow` checks $G+P<q\le n-A$; `M1–M8` prove $4d+8$ vs $6d+8$ clean-start maintenance; `Theorem 13g` proves reactive reset minimax. `Phase 11` (`ARCHITECTURE.md`, `regtest_epoch.py`) already flagged Type 2 bypass under P2WPKH. Phase 17 extends this to the full Strand A/B paired architecture, canonical intent binding, withholding/intersection regimes, Taproot key-path NUMS bypass, and C1/C2 enforcement models. |
| **Companion v1.6.0** | [companions/btc_pq_containment/README.md](../../companions/btc_pq_containment/README.md) | **Directly reused for route & exposure baseline** | Supplies exact finite-world witnesses at $b=0$ (`34%`/`66%`, BIP-360, SHRINCS `548 B` vs `5,777 B`, BIP-361 Phase A/B, Type 1 3-of-5 overlay counterexample). Phase 17 tests the missing two-strand pairing, intent binding, revocation, and real Regtest consensus primitives. |
| **Phase 8C / 8C.1** | [PHASE8C_UTXO_EXPOSURE_INVENTORY.md](../../docs/PHASE8C_UTXO_EXPOSURE_INVENTORY.md), [PHASE8C1_EMPIRICAL_RESULTS.md](../../docs/PHASE8C1_EMPIRICAL_RESULTS.md) | **Qualifies empirical vs modeled supply metrics** | Height-100 archival census observed 100% P2PK (5,000 BTC) with 1% next-block maturity; clarifies that `34%` in the infographic is an aggregate modeled cohort weight, not a CRV mainnet census or probability. |

---

## 3. Audit of the Formal Model ($V_1$, $V_2$, and Settlement Correspondence)

The infographic defines:
$$V_1(x,t,s) = L_A(x,s) \land W_B(x,t,s) \land C_{AB}(x,t,s) \land F(x,t,s) \land \neg R(x,t,s),$$
$$V_2(T,s) = V_{\mathrm{BTC}}(T,s), \qquad V_2(T,s)=1 \implies V_1(x_T, t, s)=1.$$

### Six Formal Defects Identified

1. **Defect A1 — State-Space Conflation ($s$):**
   Writing the same variable $s$ in both $V_1$ and $V_2$ implies they inspect a common state. In reality, institutional state $s_{\text{inst}} = (\mathcal L_A, \text{policy}, \omega, \text{epoch}, \text{versions}_B, R_{\text{rev}})$ is disjoint from Bitcoin consensus state $s_{\text{btc}} = (\text{UTXO}, h_{\text{chain}}, \text{MTP}, \text{rules})$. Under existing Bitcoin rules, $V_{\mathrm{BTC}}$ reads only $(T, s_{\text{btc}})$ and is invariant under arbitrary mutations to $s_{\text{inst}}$.
2. **Defect A2 — Unbound Time Parameter $t$ (Initiation vs. Settlement):**
   The implication leaves $t$ unquantified. We must distinguish:
   - **Initiation-Time Correspondence:** $\forall h \in \mathcal H_b, \forall t_s, \forall T \in \mathcal T_G:\ \operatorname{Accept}_2(T,h,t_s) \implies \exists t_a \le t_s:\ V_1^{\text{init}}(x_T, t_a, s_{\text{inst}}(t_a)) = 1$.
   - **Settlement-Time Correspondence:** $\forall h \in \mathcal H_b, \forall t_s, \forall T \in \mathcal T_G:\ \operatorname{Accept}_2(T,h,t_s) \implies V_1^{\text{settle}}(x_T, t_s, s_{\text{inst}}(t_s)) = 1$.
   Under stateless Type 2 verification (even with post-quantum conjunctive signatures, Architecture `C1`), Initiation-Time Correspondence can hold (`0/2,401` violations in bounded scan) while **Settlement-Time Correspondence fails** (`24/2,401` violations; counterexample `CE-06` and Regtest `R1`).
3. **Defect A3 — Uniqueness & Totality of $x_T$:**
   The notation $x_T$ assumes a unique, injective semantic correspondence between Bitcoin transaction $T$ and institutional intent $x_T$. Under non-exhaustive `SIGHASH` flags (`SIGHASH_NONE`, `SIGHASH_SINGLE`, `SIGHASH_ANYONECANPAY`) or incomplete intent digests omitting fee, change, locktime, or secondary outputs, $T \mapsto \operatorname{proj}(T)$ collides (`CE-11`, Lean theorem `canonical_intent_ambiguity_refutation`).
4. **Defect A4 — Classical-Route Bypass under $Q$:**
   Under classical signature break $Q$ (`secp256k1` ECDSA/Schnorr forgeability), any UTXO in $\mathcal U_G$ admitting a classical-only spend path—including P2PK, reused P2PKH/P2WPKH, **and P2TR Taproot outputs whose internal key discrete log (even a NUMS point) falls to Shor's algorithm** (`CE-12`, Regtest `R2`)—has $\rho_Q = 0$ and fails correspondence immediately.
5. **Defect A5 — Unilateral Strand B Decoupling:**
   If $V_2$ verifies only Strand B's keys (or classical threshold without Strand A's mandatory post-quantum witness), a rogue or compromised Strand B produces $V_2(T,s)=1$ with $L_A(x_T,s)=0$ (`CE-02`), falsifying symmetric non-unilateralism.
6. **Defect A6 — Static Predicates vs. Reachable History Model $\mathcal H_b$:**
   Reachable histories $h \in \mathcal H_b$ must be explicitly filtered by observation consistency ($\rho_Q(\varnothing) \le b$); otherwise an inconsistent observation model yields an empty $\mathcal H_b$ where $\forall h \in \mathcal H_b$ holds **vacuously** (`vacuous_empty_history_trap`).

---

## 4. Audit of Infographic Labels and Equations

| Infographic Element | Exact Stated Claim | Audit Verdict | Required Qualification / Correction |
|---|---|---|---|
| **Root independence (Theorem 1)** | $\mathcal R_A \cap \mathcal R_B = \varnothing$ | **Misattributed & Insufficient** | Phase 11/Companion Theorem 1 computes $\rho_Q(S)$ via Hall-deficiency hitting sets; it does not state $\mathcal R_A \cap \mathcal R_B = \varnothing$. Nominal label disjointness fails under transitive closures (`414/512` bounded topologies share infra; `238/512` collapse to cut 1). Must require closure disjointness $\operatorname{cl}(\mathcal R_A) \cap \operatorname{cl}(\mathcal R_B) = \varnothing$ plus $\min_j \rho_Q(\{j\}) > b$. |
| **Threshold authorization** | $g(b) + P < q \le n - f$ | **Incomplete outside benign single-epoch** | Holds only for single-epoch benign disjoint outages without honest intersection. Fails in `470/4,355` bounded tuples under adversarial withholding ($2(g(b)+P)+f < n$ needed) and `631/4,355` tuples under Byzantine intersection ($3(g(b)+P)+2f < n$ and $2q > n+g(b)+P$). Multi-epoch maintenance requires Phase 16B's $4d+8$ / $6d+8$ bounds and strict epoch separation. |
| **Asset conservation** | $Y_t + Z_t + e_t = Y_0 + G_t$ | **Valid branch identity; non-cryptographic** | Exact per chain prefix via LCA rewind on reorgs; fails if sibling exits are summed (`CE-09`). Orthogonal to authorization (`CE-08`). |
| **Residual containment (Theorem 2)** | $\min_j \rho_Q(\{j\}) > b$ | **Conditionally exact** | Necessary and sufficient for single-probe avoidance iff $\mathcal J \ne \varnothing$, $\rho_Q(\varnothing) \le b$, no guessing, and complete route coverage. Does not bound multi-probe exposure $E(b;w)$. |
| **Watermark monotonicity** | $\omega_{t+1} > \omega_t$ | **Falsified for same-block concurrency** | Deadlocks multiple transactions per block if $\omega_t$ is external height (`CE-07`), and is rollback-vulnerable if internal (`S09`). Replace with lexicographic $(\omega_{\text{ext}}(t), \nu_t)$ + UTXO consumption. |
| **Transaction-time revocation** | $\neg R(x,t,s)$ | **Type 1 only; false at stateless Type 2** | Cannot invalidate already-issued consensus-valid transactions under stateless Type 2 (`CE-06`, Regtest `R1`). Requires two-stage CSV vault delay + destination-pinned responsive clawback (`C2_vault`, pre-delay only) or consensus-stateful revocation (`C2_stateful`). |
| **Supply exposure** | `100%` exposed UTXO; `~34%` aggregate | **Conditional modeled cohort weights** | Matches `companions/btc_pq_containment` (`COHORT_EXPOSED_KEY = 34/100`, `COHORT_HASH_HIDDEN = 66/100`), derived from industry estimates (~6.7–6.9M BTC in P2PK, P2TR key-path, and reused scripts). Not a CRV mainnet census or attack probability. |

---

## 5. Phase 17B Corrective Mathematical & Reference Verifier Audit

Post-PR #35 corrective review identified and resolved ten concrete formal, cryptographic, and reference-verifier gaps (`CE-B01`–`CE-B10`) plus six release-candidate hardening controls (`H1`–`H6` in [PHASE17B_CORRECTIVE_AUDIT.md](PHASE17B_CORRECTIVE_AUDIT.md)): enforcing per-input verification across all inputs (`inputs[0:]`), rejecting malformed inputs/thresholds/routes, preventing heterogeneous governed input policy collapse via explicit non-downgrade `target_policy` rules, authenticating and externally chain-anchoring `stateful_c2` watermarks, eliminating caller-controlled `trigger_block` bypasses via two-stage vault UTXO state transitions, wrapping WOTS keys in single-use Merkle OTS trees with atomic `WotsPersistenceWAL` crash/orphan/rollback guards, repairing vacuous/circular hypotheses and adding non-vacuity/desync/recovery/policy-transition proofs in `Phase17Proofs.lean` (`34` declarations, `30` Z3 checks), enforcing conjunctive classical Schnorr checks in `C1`/`C2`, separating length-prefixed injective encodings from SHA-256 CR (`tx_version`/`nSequence`/prevouts), quarantining/reconciling governed `vault_recover` transitions (`V1_normal ∨ V1_recovery`), synchronizing epoch-wide committee rotation, and adding mixed-input `G_sats` and chain reorg rollback handling.
