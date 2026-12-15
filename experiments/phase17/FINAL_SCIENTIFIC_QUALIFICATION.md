# Phase 17 — Final Scientific Qualification and Assessment

**Author:** Don Michael Feeney Jr. · Member of Information Physics Institute  
**Forthcoming Manuscript DOI (Author-Reserved; Publication Not Confirmed):** [`10.5281/zenodo.25250528`](https://doi.org/10.5281/zenodo.25250528) *(distinct from any subsequent `v1.7.0` software archival DOI and preserved prior DOIs)*  
**Provenance Record:** [PROVENANCE_RECORD.md](PROVENANCE_RECORD.md) · [PROVENANCE_RECORD.json](PROVENANCE_RECORD.json)  
**Claim Registry:** [CLAIM_MANIFEST.json](CLAIM_MANIFEST.json)

---

## 1. Classification Register (Section 10 Discipline)

| Result / Claim | Classification | Evidence Reference |
|---|---|---|
| Initiation-time soundness (`C1`), classical-bypass impossibility, unilateral decoupling, stateless-revocation separation, vault pre-delay clawback restoration (non-vacuous), complete-history recovery union (`V1_normal ∨ V1_recovery`), policy-collapse refutation, closure-disjoint additivity, static quorum iff bounds, branch conservation & orthogonality, residual cut iff & vacuity, lexicographic watermark properties | **Formally machine-verified** (and **Mathematically proven**, separated into composition, arithmetic feasibility, and impossibility lemmas) | [Phase17Proofs.lean](../../verification/phase17/Phase17Proofs.lean) (`34` declarations), [obligations.smt2](../../verification/phase17/obligations.smt2) (`30` checks) |
| Root-closure collapse (`512` topologies), quorum regime scans (`4,355` tuples, $n \le 10$), bounded 4-step state-machine exhaustiveness (`2,401` traces $\times 6$ architectures) | **Computationally verified within stated bounds** | [EXHAUSTIVE_ENUMERATION.json](EXHAUSTIVE_ENUMERATION.json), [exhaustive_audit.py](exhaustive_audit.py) |
| Comparative & Phase 17B corrective 20-scenario reference verifier suite (`A`, `B`, `C1`, `C2` under `MerkleWotsTree` + `secp256k1`, plus WOTS key-reuse forgery) and live Bitcoin Core 30.2.0 consensus tests (`R1`–`R5`) | **Experimentally demonstrated** (`C1`/`C2` are Python reference models; `R1`–`R5` test actual Bitcoin Core consensus) | [RESULTS.json](RESULTS.json), [REGTEST_RESULTS.json](REGTEST_RESULTS.json), [PHASE17B_CORRECTIVE_AUDIT.md](PHASE17B_CORRECTIVE_AUDIT.md) |
| Complete containment under $Q$ at budget $b$ on governed UTXOs | **Conditionally established** | Requires `C1`/`C2` Type 2 enforcement + $\min_j \rho_Q(\{j\}) > b$ + $\operatorname{cl}(\mathcal R_A) \cap \operatorname{cl}(\mathcal R_B) = \varnothing$ + PQ unforgeability + SHA-256 CR |
| Unmodified off-chain Type 1 correspondence (`V2 => V1`), nominal `R_A ∩ R_B = ∅` sufficiency, `g(b)+P < q <= n-f` under withholding/intersection, strict `w_{t+1} > w_t` concurrency, stateless transaction-time revocation `¬R`, conservation-implies-auth, P2TR NUMS survival under $Q$, plus Phase 17B baseline flaws (`CE-B01`–`CE-B10`) | **Falsified by counterexample** (and fixed in Phase 17B reference code/proofs) | [COUNTEREXAMPLES.json](COUNTEREXAMPLES.json) (`CE-01`–`CE-12`, `CE-B01`–`CE-B10`), [ADVERSARIAL_COUNTEREXAMPLES.md](ADVERSARIAL_COUNTEREXAMPLES.md), [PHASE17B_CORRECTIVE_AUDIT.md](PHASE17B_CORRECTIVE_AUDIT.md) |
| Real-world physical root independence (`CSTDAF` $E$), hardware enclave attestation, hardware WOTS NV-counter monotonicity against storage/VM snapshot rollback, Bitcoin soft-fork consensus activation (`BIP-360`/`SHRINCS`/`OP_CAT`/`OP_VAULT`), witness aggregation economics, Lean-to-C++ correspondence | **Unresolved research obligation** | Outside current formal & experimental proof boundary |

---

## 2. Explicit Answers to the Nine Assessment Questions (§14)

1. **Is the proposed complementary authorization architecture mathematically consistent?**
   **Not as originally written in the infographic; yes once corrected.** The raw poster conflates institutional state with chain state, leaves $t$ unbound in $V_2(T,s)=1 \implies V_1(x_T,t,s)=1$, misattributes root disjointness to Theorem 1 without closure, omits withholding and intersection terms in $g(b)+P<q\le n-f$, and specifies a deadlocking $\omega_{t+1} > \omega_t$. Our [corrected specification](COMPLEMENTARY_AUTHORIZATION_ARCHITECTURE.md#6-corrected-architectural-specification-poster-revision-guide) removes these inconsistencies.

2. **Which of its security properties can actually be proven?**
   Under explicit conjunctive post-quantum enforcement over canonical `SIGHASH_ALL` intents on key-pathless outputs (`C1`), we machine-verify **Initiation-Time Correspondence** ($\operatorname{Accept}_2 \implies \exists t_a \le t_s:\ V_1(t_a)=1$), **symmetric non-unilateralism**, **closure-disjoint cut additivity**, **exact quorum feasibility bounds** ($2(g+P)+f < n$ and $3(g+P)+2f < n$), **branch-local conservation**, and **lexicographic freshness**. Under `OP_CSV` vault delay + responsive PQ clawback (`C2_vault`), we additionally prove **pre-delay revocation soundness**.

3. **Does complementary authorization provide measurable resilience beyond established alternatives?**
   **Structurally yes, cryptographically conditional.** Compared to homogeneous $q$-of-$n$ multisig or standalone hybrid PQ signatures (RFC 9794), coupling an internal ledger/freshness/reconciliation strand (`A`) with modular replaceable PQ lanes (`B`) enforces canonical policy-context gating (*PAM-first*), preserves per-lane attribution and non-interactive single-lane excision (`S14`), and detects unauthorized settlement via reconciliation (`S01`). However, in pure static cut terms $\rho_Q$, `A ∧ B` only increases cut above standalone `B` if $\operatorname{cl}(\mathcal R_A) \cap \operatorname{cl}(\mathcal R_B) = \varnothing$ **and** Type 2 enforces `A`'s witness unavoidably.

4. **Under what assumptions does it survive complete classical signature failure ($Q$)?**
   Only when: (i) **every** spending path of every governed UTXO requires PQ witnesses from both Strand A and $q$ of $n$ Strand B lanes with domain separation ($\tau_A \ne \tau_B$) and epoch binding; (ii) **zero** classical-only or Taproot key-path routes exist (`BIP-360` P2MR-style removal, `R2`); (iii) canonical `SIGHASH_ALL` + context digests prevent substitution; (iv) $\operatorname{cl}(\mathcal R_A) \cap \operatorname{cl}(\mathcal R_B) = \varnothing$ and $\min_j \rho_Q(\{j\}) > b$; (v) the chosen PQ primitive (e.g., SHA-256 WOTS/SHRINCS) remains unforgeable; and (vi) for post-authorization revocation, `C2` vault clawback or stateful consensus holds.

5. **Can existing Bitcoin consensus enforce the desired authorization correspondence?**
   **No.** Under current Bitcoin consensus: (a) classical `secp256k1` routes (`P2PK`, `P2PKH`, `P2WPKH`, `P2TR` key-path) remain spendable under $Q$ (`R1`, `R2`); (b) unmodified Script lacks `OP_CAT` or PQ opcodes to bind post-quantum signatures to the spending transaction (`R3` proves static `OP_SHA256` hash-locks are hijacked in the mempool); and (c) Bitcoin consensus is stateless regarding off-chain revocation $R$ (`R1`) and vulnerable to pre-finality reorgs (`R4`).

6. **What architectural or consensus changes would be necessary?**
   - *Cryptographic & Consensus:* Key-pathless output containers (`BIP-360` P2MR), transaction-bound post-quantum verification opcodes (`OP_CHECKSHRINCS`, `OP_CHECKSIGFROMSTACK`+`OP_TXHASH`, or `BIP-347` `OP_CAT` for Script WOTS/Lamport), and eventually legacy sunset (`BIP-361`) for vulnerable existing UTXOs.
   - *Settlement-Time Revocation:* Either `OP_VAULT` (`BIP-345`) / `OP_CSV` relative-delay vaults + PQ watchtower clawback (`C2_vault`), or a new consensus-stateful epoch/revocation accumulator (`C2_stateful`).
   - *Architectural:* Mandatory Strand A PQ witness at Type 2, closure-disjoint hardware/admin/recovery roots, Byzantine threshold sizing ($3(g+P)+2f < n$), and lexicographic watermarks $(\omega_{\text{ext}}, \nu)$.

7. **What counterexamples establish the boundaries of the architecture?**
   Twelve Phase 17A architectural counterexamples (`CE-01`–`CE-12`), ten adjudicated Phase 17B audit counterexamples (`CE-B01`–`CE-B10`), six release-candidate hardening controls (`H1`–`H6` fixed in [PHASE17B_CORRECTIVE_AUDIT.md](PHASE17B_CORRECTIVE_AUDIT.md)), and five live Regtest proofs (`R1`–`R5`), notably: `CE-01`/`R1` (off-chain bypass), `CE-02` (Strand B decoupling), `CE-03` (transitive root collapse in `238/512` topologies), `CE-04`/`CE-05` (withholding/intersection failure in `470`/`631` of `4,355` tuples), `CE-06` (stateless post-auth revocation bypass in `24/2,401` traces), `CE-07` (strict watermark deadlock), `CE-08` (conservation without authorization), `CE-10` (cross-epoch accumulation), `CE-12`/`R2` (P2TR NUMS key-path DLP bypass under $Q$), and `R5` (Bitcoin Core native validation across all multi-input UTXOs vs Phase 17A primary-only bug `CE-B01`).

8. **What is the strongest scientifically defensible contribution supported by the completed investigation?**
   A **machine-verified enforcement-boundary theory and corrective falsification suite** proving exact necessary and sufficient conditions distinguishing *institutional initiation governance* (`Type 1`), *stateless conjunctive PQ enforcement* (`C1` reference model), and *settlement-time revocation security* (`C2` reference model), backed by `34` Lean 4.19.0 declarations, `30` Z3 4.16.0 verdicts, `20` Python reference scenarios, `14` automated unittest methods, exhaustive bounded verification, and `5` live Bitcoin Core 30.2.0 consensus demonstrations (`R1`–`R5`).

9. **Which questions should external researchers investigate next?**
   - Zero-knowledge/STARK witness aggregation for multi-lane conjunctive PQ spending under Bitcoin block-weight limits;
   - Reorg-safe external time anchoring and watchtower liveness bounds under adversarial miner censorship (`C2_vault` censorship bounds);
   - Optimal dynamic committee maintenance under heterogeneous lane replacement costs and Byzantine withholding (extending Phase 16B `M1–M8`);
   - Formal extraction/verification connecting Bitcoin Core Script validation semantics directly to the Lean 4 correspondence proofs.

---

## 3. Provenance, Reserved Manuscript DOI, and Release Verification Boundary

- **Reserved Manuscript DOI:** [`10.5281/zenodo.25250528`](https://doi.org/10.5281/zenodo.25250528) is reserved by the author for the forthcoming Phase 17/17B research manuscript until publication is confirmed. It does **not** assert publication, is distinct from any subsequent `v1.7.0` software archival DOI, and preserves all prior manuscript identifiers (`10.5281/zenodo.25109083`, `10.5281/zenodo.25114601`, `10.5281/zenodo.25134613`) and software DOI (`10.5281/zenodo.25015276`).
- **Provenance & Release Integrity:** Evaluated source revisions, GitHub Actions verification workflow IDs, integrity manifests, and preserved release tag targets (`v1.0.0`–`v1.6.0`) are recorded in [PROVENANCE_RECORD.json](PROVENANCE_RECORD.json) and [PROVENANCE_RECORD.md](PROVENANCE_RECORD.md) without embedding any commit's own hash inside itself. Following authorized merge of PR #35 to `main`, release tagging must verify that `v1.7.0` resolves to the exact merged release commit rather than any pre-merge candidate commit.

## Phase 17C clarification

The preceding evidence counts refer to the published v1.7.0 baseline. The v1.7.1 candidate refines static SMT constraints and execution receipts. Assumed implications are specification consistency checks, not independent implementation-security proofs. See [SMT_VERIFICATION_AUDIT.md](SMT_VERIFICATION_AUDIT.md) for classification, new obligations pending hosted verification and [separate abstract transition model](TRANSITION_MODEL_QUALIFICATION.md) and unresolved full transition-system and implementation-refinement work.
