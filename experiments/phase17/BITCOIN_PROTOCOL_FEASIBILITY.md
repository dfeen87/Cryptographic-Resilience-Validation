# Phase 17 — Bitcoin Protocol-Level Feasibility and Consensus Boundaries

**Author:** Don Michael Feeney Jr. · Member of Information Physics Institute  
**Evidence Files:** [REGTEST_RESULTS.json](REGTEST_RESULTS.json) · [regtest_experiments.py](regtest_experiments.py) · [Companion Routes](../../companions/btc_pq_containment/btc_pq_containment/routes.py)

---

## 1. Independent Verification of the `~34%` Exposed-Key Supply Figure

The infographic states `≈ 34% of modeled Bitcoin supply (aggregate)` under `Exposed-key UTXO (legacy route active)` and `100% exposure per UTXO`. Auditing the repository and published literature establishes the exact provenance, denominators, and scope limits:

1. **Repository Provenance:** In [routes.py](../../companions/btc_pq_containment/btc_pq_containment/routes.py), `COHORT_EXPOSED_KEY = Fraction(34, 100)` and `COHORT_HASH_HIDDEN = Fraction(66, 100)` are **explicitly parameterized modeled cohort weights** summarizing external Bitcoin UTXO supply studies, paired with unit-normalized at-rest cut $\rho = 0$ (`34%` exposed) vs. $\rho = 1$ (`66%` hash-hidden at rest, dropping to $\rho = 0$ during the mempool spend window).
2. **Comparison with Published Chain Censuses & CRV Empirical Baseline:**
   - **Deloitte (2020/2022):** Earlier census (~25% of circulating BTC, $>4\text{M BTC}$) counted primarily `P2PK` and reused `P2PKH` outputs prior to Taproot adoption.
   - **Post-Taproot Supply Analyses (Project Eleven *Bitcoin Risq List* / Coin Metrics / Glassnode / industry reports, 2025–2026):** Estimate ~6.7–6.9 million BTC (~33–35% of ~19.8–20M circulating BTC) in outputs with on-chain public keys: ~1.8–1.9M BTC structurally exposed (`P2PK` including early coinbase outputs + `P2TR` key-path tweaked output keys) plus ~4.8–5.0M BTC operationally exposed via address reuse (`P2PKH`, `P2SH`, `P2WPKH`, `P2WSH`). Active corporate custody migrations fluctuate this share dynamically.
   - **CRV Empirical Census ([PHASE8C1_EMPIRICAL_RESULTS.md](../../docs/PHASE8C1_EMPIRICAL_RESULTS.md)):** Verified mainnet blocks `1..100` (`5,000 BTC` in `100` `P2PK` outputs): `100%` had exposed keys, while only `1%` (`50 BTC`) satisfied the 100-block coinbase maturity gate at height `101`.
3. **Denominator & Interpretation Rules:**
   - The denominator of `~34%` is **total circulating BTC value** across unspent outputs at an assumed snapshot, *not* UTXO count share, active economic velocity, or probability of theft.
   - Under $Q$, `100%` of an individual exposed-key UTXO's value is exposed at $b=0$; `66%` hash-hidden supply retains $\rho=1$ **only at rest** and drops to $\rho=0$ (`100%` aggregate spend-window exposure) whenever a classical-only spend reveals the public key in the mempool before confirmation.

---

## 2. Consensus Capability & Post-Quantum Proposal Analysis

| Mechanism / Proposal | At-Rest Key Hiding | Spend-Window Protection under $Q$ | Two-Strand / Revocation Support | Consensus Status |
|---|---|---|---|---|
| **P2PK / Reused P2PKH / P2WPKH** | None ($\rho=0$) | None ($\rho=0$) | None off-chain (`R1`) | Deployed |
| **Fresh Unreused P2WPKH / P2WSH** | Hash-hidden ($\rho=1$) | Fails in mempool ($\rho=0$); static hash-lock hijacked (`R3`) | No transaction-bound PQ signature without `OP_CAT` or PQ opcode | Deployed |
| **BIP-341 Taproot (P2TR)** | None ($\rho=0$, output key $Q_{\text{tap}}$ visible) | Key-path bypasses Tapscript leaves under $Q$ even with NUMS (`R2`) | Key-path cannot be disabled against a CRQC | Deployed |
| **BIP-360 Pay-to-Merkle-Root (P2MR)** | Yes ($\rho=1$, removes key-path) | **Only if leaf script uses PQ signature**; classical leaf still $\rho=0$ | Provides key-pathless container; requires PQ opcode for spend safety | Draft BIP |
| **SHRINCS (Stateful/Stateless Hybrid)** | With P2MR/hash-lock ($\rho=1$) | Yes (`548 B` stateful WOTS+C vs `5,777 B` stateless fallback) | Stateful counter rollback creates `Theorem 4` reuse exposure (`8.5 BTC` at $N=8,d=4,r=1$) | Draft / Research |
| **BIP-361 Legacy Sunset** | N/A | Phase A halts new legacy deposits (`34%` still exposed); Phase B sunsets legacy `Q`-spends (`0%` exposed, freezes unmigrated coins) | Consensus policy roadmap; does not add institutional $L_A$ or $\neg R$ | Draft BIP |
| **BIP-345 (`OP_VAULT`) / `OP_CSV` Vault** | Only if key-pathless + PQ | Delays withdrawal by $\Delta$ blocks; allows PQ recovery clawback | **Bridges C1 to pre-delay revocation (`R4`)** without full stateful consensus | Draft BIP (`OP_VAULT`) / Deployed (`OP_CSV`) |
| **BIP-347 (`OP_CAT`) / PQ Opcodes** | With P2MR | Enables transaction-bound Lamport/WOTS or native `OP_CHECKSHRINCS`/`OP_CHECKSIGFROMSTACK` | Enables **C1** conjunctive `Strand A ∧ Strand B` at consensus | Draft BIPs |

---

## 3. Live Bitcoin Core `v30.2.0` Regtest Consensus Evidence

Executed against an isolated, disconnected `bitcoind v30.2.0` node ([REGTEST_RESULTS.json](REGTEST_RESULTS.json)):

1. **`R1_offchain_revocation_bypass`:** A valid `P2WPKH` spend marked `REVOKED` by Type 1 institutional governance was mined by `generateblock` into block consensus with `confirmations = 1`. **Confirms off-chain Type 1 revocation exerts zero consensus control.**
2. **`R2_p2tr_keypath_Q_bypass`:** A `P2TR` output containing a Tapscript leaf requiring `OP_SHA256 <hashA> OP_EQUALVERIFY <leaf_pk> OP_CHECKSIG` was spent **directly via key-path** into block consensus using the CRQC-recovered internal key scalar—never revealing `<preimageA>` or `<leaf_sk>`. **Confirms why BIP-360 key-path removal is structurally mandatory.**
3. **`R3_p2wsh_static_hash_mempool_substitution`:** A `P2WSH` output requiring `OP_SHA256 <hash> OP_EQUALVERIFY <pk_B> OP_CHECKSIG` blocked $Q$ at rest (`Script failed an OP_EQUALVERIFY operation`), **but once broadcast in the mempool**, extracting the revealed preimage and forging ECDSA under $Q$ allowed a hijacked transaction paying the attacker to confirm while evicting the honest transaction. **Confirms static hash-locks in unmodified Script cannot replace transaction-bound PQ signatures.**
4. **`R4_csv_vault_clawback_and_reorg_replay`:** A two-branch `OP_CSV` (`nSequence = 6`) P2WSH vault rejected early withdrawal (`bad-txns-nonfinal`), confirmed instant `ELSE`-branch clawback before delay expiry, **and after `invalidateblock` + 5 empty blocks**, accepted the previously superseded withdrawal transaction in block consensus. **Confirms both the power of delayed vault clawback and its vulnerability to deep reorgs before confirmation finality.**
5. **`R5_multi_input_all_inputs_consensus`:** A 2-input P2WSH transaction combining an immediately spendable mature input 0 with an immature `OP_CSV` (`nSequence = 6`) input 1 was **rejected by block consensus at depth 1** (`bad-txns-nonfinal`) and **accepted at depth 6** (`confirmations = 1`)—confirming Bitcoin Core consensus validates every input (`inputs[0:]`) rather than only `inputs[0]` (contrasting directly with Phase 17A `CE-B01`).

*(See [REGTEST_RESULTS.json](REGTEST_RESULTS.json) for the exact latest observed txids, error diagnostics, and blockhashes from the isolated `bitcoind v30.2.0` run.)*

---

## 4. Five-Tier Classification of Protocol Requirements

1. **Enforceable Using Current Bitcoin Consensus:**
   - `OP_CSV` / `OP_CLTV` relative and absolute timelocks; two-branch delayed vault / instant recovery structures; UTXO outpoint single-spend uniqueness on a fixed chain tip; `SIGHASH_ALL` BIP-143/341 input-and-output commitment; classical `m-of-n` threshold multisig (`OP_CHECKMULTISIG`, `OP_CHECKSIGADD`); `OP_SHA256` static hash-locks (vulnerable in mempool under $Q$).
2. **Achievable Through Off-Chain Institutional Governance Only:**
   - Strand A canonical intent validation, policy digests, branch-local conservation reconciliation (`Y_t+Z_t+e_t=Y_0+G_t`), discrepancy logging, context-first gating, lexicographic watermarks $(\omega_{\text{ext}}, \nu)$, and Type 1 threshold gating ($2(g+P)+f < n$).
3. **Requiring New Cryptographic Constructions (Above Existing Script):**
   - Compact stateful/stateless PQ signatures (e.g. SHRINCS, SLH-DSA, ML-DSA) with explicit strand, epoch, lane, and version domain separation; threshold PQ signing or explicit multi-lane witness aggregation (e.g. STARKs) to contain script weight.
4. **Requiring Bitcoin Consensus Changes (Soft Forks):**
   - Elimination of `secp256k1` key-path spend (`BIP-360` P2MR); transaction-bound PQ verification opcodes (`OP_CHECKSHRINCS` / `OP_CHECKSIGFROMSTACK` + `OP_TXHASH`, or `BIP-347` `OP_CAT` with Script WOTS/Lamport); legacy spend sunset (`BIP-361` Phase B) to prevent `34%` unmigrated UTXO theft; consensus-enforced `OP_VAULT` (`BIP-345`) or stateful epoch/revocation accumulators (`C2_stateful`).
5. **Mathematically or Technically Unresolved:**
   - Consensus-acceptable stateless-vs-stateful revocation accumulators without prohibitive UTXO bloat; cross-chain/global rollback-proof external time anchors resistant to adversarial mining reorgs; full block-space fee-market economics for $n$-lane conjunctive PQ witnesses across institutional custody; formal verification of Bitcoin Core C++ Script interpreter equivalence to `Phase17Proofs.lean`.
