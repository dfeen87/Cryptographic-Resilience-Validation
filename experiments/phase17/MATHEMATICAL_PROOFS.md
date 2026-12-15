# Phase 17 — Mathematical Proofs, Qualifications, and Machine-Verified Scope

**Author:** Don Michael Feeney Jr. · Member of Information Physics Institute  
**Formal Artifacts:** [Phase17Proofs.lean](../../verification/phase17/Phase17Proofs.lean) (27 Lean 4.19.0 declarations) · [obligations.smt2](../../verification/phase17/obligations.smt2) (13 Z3 4.16.0 checks)  

---

## 1. Formal System Model

Let $\mathcal R$ be a finite universe of dependency roots equipped with a transitive closure operator $\operatorname{cl}: 2^{\mathcal R} \to 2^{\mathcal R}$ (extensive, monotone, idempotent). Let $\mathcal U_G$ be the governed UTXO domain and $\mathcal T_G$ the governed transaction domain over a rooted tree of blockchain prefixes $P(v)$. Each reachable history $h \in \mathcal H_b$ consists of:

- An admissible candidate world $w \in \mathcal W$ fixing initial knowledge $K_0(Q)$ (containing all classical `secp256k1` ECDSA/Schnorr signing capabilities under granted break $Q$), discrepancy scopes $\mathcal D_w$, and UTXO spend routes $\operatorname{Routes}_2(u)$;
- A persistent fault set $B \subseteq \mathcal R$ hitting every discrepancy in $\mathcal D_w$ with $|B| \le b$;
- A mobile acquisition schedule $(X_s)_{s \ge 0}$ with $|X_s| \le c_s$ and peak active window compromise $P$;
- Institutional state trajectory $s_{\text{inst}}(t)$ and blockchain state trajectory $s_{\text{btc}}(t)$.

Define canonical total transaction-intent correspondence $\operatorname{Canon}(T, \kappa)$ mapping a transaction $T$ and context $\kappa = (\text{domain}, \text{network}, \text{policy\_digest}, \text{epoch}, \omega_{\text{ext}}, \nu, \text{branch\_tip})$ deterministically and injectively (`SIGHASH_ALL` over all input outpoints, input amounts, input scripts, sequences, outputs, fee, locktime, and context).

---

## 2. Correspondence Theorems (§4)

### Theorem 17.1 (Conditional Complementary Initiation-Time Correspondence)
*Status: Mathematically proven · Formally machine-verified (`Phase17.complementary_initiation_soundness`, Z3 `conjunctive_soundness_blocked`).*

**Hypotheses:**
1. *(Unavoidable conjunctive Type 2 enforcement)* For every $h \in \mathcal H_b$, settlement time $t_s$, and governed transaction $T \in \mathcal T_G$, $\operatorname{Accept}_2(T, h, t_s)$ implies existence of valid witnesses $(w_A, w_B)$ verifying against $\operatorname{Canon}(T, \kappa_{h,t_s})$ under domain-separated predicates $\operatorname{Verify}_A$ and $\operatorname{Verify}_B$.
2. *(PQ unforgeability & context-first signing)* Within budget $b$ and mobile capacity $P$, no history $h \in \mathcal H_b$ produces valid $(w_A, w_B)$ on $x = \operatorname{Canon}(T, \kappa)$ unless there existed an initiation time $t_a \le t_s$ at which $V_1(x, t_a, s_{\text{inst}}(t_a)) = 1$.

**Conclusion:**
$$\forall h \in \mathcal H_b,\ \forall t_s,\ \forall T \in \mathcal T_G:\quad \operatorname{Accept}_2(T, h, t_s) \implies \exists t_a \le t_s:\ V_1(\operatorname{Canon}(T, \kappa_{h,t_s}), t_a, s_{\text{inst}}(t_a)) = 1.$$

*Proof:* Immediate composition of Hypotheses 1 and 2; any acceptance at $t_s$ yields verified witnesses on the canonical intent, whose unforgeability forces a prior honest Type-1 authorization event at some $t_a \le t_s$. $\square$

### Theorem 17.2 (Classical-Route Bypass Impossibility under $Q$)
*Status: Mathematically proven · Formally machine-verified (`Phase17.classical_route_bypass_refutes_correspondence`, Z3 `classical_bypass_counterexample`).*

If $V_2$ admits any spending route $\pi \in \operatorname{Routes}_2(u)$ whose capability requirement $\operatorname{Req}(\pi) \subseteq K_0(Q)$ (e.g., P2PK, P2PKH, P2WPKH, or P2TR key-path under Shor recovery of internal key $P$), then $\operatorname{Accept}_2(T, h, t_s) = 1$ holds for unauthenticated transactions $T$ with $\forall t,\ V_1(x_T, t, s) = 0$. $\square$

### Theorem 17.3 (Stateless Revocation Separation & Vault Clawback Restoration)
*Status: Mathematically proven · Formally machine-verified (`Phase17.stateless_post_revocation_separation`, `Phase17.vault_clawback_restores_settlement_correspondence`; Z3 `stateless_post_revocation_bypass`, `vault_clawback_prevents_revoked_settlement`).*

1. **Separation:** Whenever $V_2$ is stateless with respect to institutional revocations $R$, Initiation-Time Correspondence can hold while Settlement-Time Correspondence ($\operatorname{Accept}_2(T,h,t_s) \implies \neg R(x_T, t_s, s_{\text{inst}}(t_s))$) is **false**. Proof by explicit witness: authorize at $t_a = 0$, revoke at $t_r = 1$, settle at $t_s = 1$.
2. **Delayed Vault Restoration:** Suppose $V_2^{\text{vault}}$ requires an on-chain trigger at $t_{\text{trig}}$, a mandatory consensus delay $t_s \ge t_{\text{trig}} + \Delta$, and no prior sweep of the UTXO before $t_s$. If every revocation occurring prior to $t_{\text{trig}} + \Delta$ causes an unbroken PQ recovery key to execute an on-chain clawback sweep at some $t_{\text{claw}} < t_{\text{trig}} + \Delta$, then $\operatorname{Accept}_2^{\text{vault}}(T, h, t_s)$ implies no pre-delay revocation occurred. Proof: if revoked, $t_{\text{claw}} < t_{\text{trig}} + \Delta \le t_s$, contradicting unspent status at $t_s$. (Note: revocations occurring strictly *after* $t_{\text{trig}} + \Delta$ remain unprotected unless consensus directly checks $R$, as confirmed by `EXHAUSTIVE_ENUMERATION.json`.) $\square$

---

## 3. Architectural Invariant Proofs & Qualifications (§5.1–§5.6)

### §5.1 Complementary Authorization & Symmetric Non-Unilateralism
*Status: Formally machine-verified (`Phase17.symmetric_non_unilateralism`, `Phase17.unilateral_strand_decoupling_refutation`, `Phase17.domain_separation_prevents_cross_strand_replay`).*

- Under domain-separated conjunctive verification $\operatorname{Verify}_A(\tau_A \| d, \sigma_A) \land \operatorname{Verify}_B(\tau_B \| d, \sigma_B)$ with $\tau_A \ne \tau_B$, compromising $\operatorname{cl}(\mathcal R_A)$ alone cannot produce $\sigma_B$, and compromising $\operatorname{cl}(\mathcal R_B)$ alone cannot produce $\sigma_A$; hence neither strand can unilaterally cause $V_2 = 1$.
- If $V_2$ verifies only Strand B, a single rogue Strand B action achieves $V_2 = 1$ with $L_A = 0$.
- **Cut Bounds:** For any two strand route families on the same canonical intent,
  $$\max(\rho_Q(A), \rho_Q(B)) \le \rho_Q(A \land B) \le \rho_Q(A) + \rho_Q(B),$$
  while disjunctive composition satisfies $\rho_Q(A \lor B) = \min(\rho_Q(A), \rho_Q(B))$.

### §5.2 Root Independence ($\mathcal R_A \cap \mathcal R_B = \varnothing$)
*Status: Formally machine-verified (`Phase17.nominal_disjointness_insufficient_on_closure`, `Phase17.disjoint_closure_additive_cut`; Z3 `transitive_shared_root_collapse`, `disjoint_closure_blocks_single_root`).*

1. **Insufficiency of Nominal Disjointness:** $\mathcal R_A^{\text{decl}} \cap \mathcal R_B^{\text{decl}} = \varnothing$ allows $\exists r \in \operatorname{cl}(\mathcal R_A^{\text{decl}}) \cap \operatorname{cl}(\mathcal R_B^{\text{decl}})$, collapsing $\rho_Q(A \land B)$ to $1$ (`238/512` bounded topologies).
2. **Closure-Disjoint Additivity:** If every root in minimal hitting sets of $A$ lies in partition $P_A$ and of $B$ lies in disjoint partition $P_B$ ($P_A \cap P_B = \varnothing$), then any hitting set $S$ satisfying both $A$ and $B$ satisfies $|S| = |S \cap P_A| + |S \cap P_B| \ge \rho_Q(A) + \rho_Q(B)$ (`disjoint_closure_additive_cut`). Combined with the union upper bound, $\rho_Q(A \land B) = \rho_Q(A) + \rho_Q(B)$.

### §5.3 Threshold Authorization Across Regimes
*Status: Formally machine-verified (`quorum_*` Lean theorems; Z3 checks; verified exhaustively for $n \le 10$, 4,355 tuples).*

Let $g = g(b) = \max_{|B| \le b} |\operatorname{cov}(B)|$, $P$ be active mobile compromises, $q \in \{1,\dots,n\}$ be the threshold, and $f$ be unavailable honest lanes:

1. **Nominal Benign Outages:** $(\exists q:\ g+P < q \le n-f) \iff g+P+f < n$.
2. **Adversarial Withholding (Byzantine Lanes):** Compromised lanes $g+P$ can simultaneously withhold signatures alongside $f$ benign outages, requiring $q \le n - (g+P) - f$:
   $$(\exists q:\ g+P < q \le n - g - P - f) \iff 2(g+P) + f < n.$$
   Counterexample: $n=5, g=1, P=1, f=1, q=3$ satisfies $2 < 3 \le 4$ yet leaves at most $2 < 3$ honest online lanes.
3. **Honest Quorum Intersection ($2q > n + g + P$):**
   - Benign outages: $(\exists q:\ g+P < q \le n-f \land 2q > n+g+P) \iff g+P+2f < n$ (take $q = n-f$).
   - Byzantine withholding: $(\exists q:\ g+P < q \le n-g-P-f \land 2q > n+g+P) \iff 3(g+P)+2f < n$ (take $q = n-g-P-f$; recovers $3t+1$ at $f=0$).
4. **Cross-Epoch Accumulation vs. Separation:** Without epoch domain separation, capturing $a < q$ shares in epoch 1 and $b < q$ shares in epoch 2 with $a+b \ge q$ yields a forged quorum (`cross_epoch_accumulation_split_horizon`). Strict epoch-tagged verification ensures $\forall e,\ \text{shares}(e) < q \implies \forall e,\ \neg(q \le \text{shares}(e))$. Multi-step maintenance downtime $d$ requires Phase 16B's $4d+8$ (revocation) and $6d+8$ (overlap) bounds for $b=a=1$.

### §5.4 Asset Conservation ($Y_t + Z_t + e_t = Y_0 + G_t$)
*Status: Formally machine-verified (`branch_conservation_step`, `reorg_sibling_sum_overstatement`, `conservation_without_authorization`; Z3 `conservation_without_authorization_sat`).*

- Along any single chain prefix $P(v)$, if a transaction consumes governed inputs $v_{\text{in}} \le Y_t$ with inflow $\Delta G$, governed change $v_{\text{out,live}}$, external exit $\Delta Z$, and fee $\Delta e$ satisfying $v_{\text{in}} + \Delta G = v_{\text{out,live}} + \Delta Z + \Delta e$, then $(Y_t - v_{\text{in}} + v_{\text{out,live}}) + (Z_t + \Delta Z) + (e_t + \Delta e) = Y_0 + (G_t + \Delta G)$.
- Across a reorg from tip $u$ to tip $v$, restoring the LCA state at $u \land v$ and replaying $P(u \land v \to v)$ preserves conservation, whereas retaining sibling exits $\Delta Z_a > 0$ violates equality strictly (`Y_b + Z_b + dz_a + e_b > Y_0 + G_b`).
- **Orthogonality:** Conservation holds identically (`0 + 99 + 1 = 100 + 0`) even when `authorized = false`; reconciliation against $L_A$ is strictly required to identify unauthorized exits.

### §5.5 Residual Containment ($\min_j \rho_Q(\{j\}) > b$)
*Status: Formally machine-verified (`residual_containment_iff`, `vacuous_empty_history_trap`).*

Under nonempty $\mathcal J$, $\rho_Q(\varnothing) \le b$, deterministic acquisition, and route completeness, $\forall j \in \mathcal J:\ \neg \operatorname{Enabled}(j, b) \iff \forall j \in \mathcal J:\ b < \rho_Q(\{j\})$. When $b < \rho_Q(\varnothing)$, the admissible history set $\mathcal H_b$ is empty and universal claims over $\mathcal H_b$ hold vacuously (`vacuous_empty_history_trap`).

### §5.6 Freshness and Lexicographic Watermark
*Status: Formally machine-verified (`strict_same_block_watermark_deadlock`, `lexicographic_watermark_allows_concurrency`, `lexicographic_watermark_rejects_replay`, `lexicographic_watermark_strict_transitive`).*

Strict inequality $\omega_{t+1} > \omega_t$ on external block heights deadlocks same-block concurrency ($\omega_1 = \omega_2 \implies \neg(\omega_1 < \omega_2)$). Replacing $\omega_t$ with the lexicographic pair $(\omega_{\text{ext}}(t), \nu_t)$ strictly orders both same-block transactions ($\nu_1 < \nu_2$) and cross-block transitions ($\omega_{\text{ext},1} < \omega_{\text{ext},2}$), is irreflexive (rejects replay), and is strictly transitive.

---

## 4. Formal Verification Scope Summary

All 27 theorems in [Phase17Proofs.lean](../../verification/phase17/Phase17Proofs.lean) compiled cleanly under Lean `4.19.0` (`6caaee842e94`, `-DwarningAsError=true`) using only standard Lean axioms (`propext`, `Classical.choice`, `Quot.sound`), and all 13 ordered `QF_LIA` checks in [obligations.smt2](../../verification/phase17/obligations.smt2) matched expected `sat`/`unsat` verdicts under Z3 `4.16.0`. Lean proofs verify the mathematical abstractions and invariants; Python implementation equivalence, physical root independence, and NIST/hash-based PQ hardness assumptions remain external to the Lean kernel.
