# Phase 17 — Verification Report and Reproducibility Record

**Author:** Don Michael Feeney Jr. · Member of Information Physics Institute  
**Research Branch:** `feat/phase17-complementary-authorization`  
**Base Commit:** `ea65e26a23acc4c9868ed8002a258c87cc9af918` (`origin/main`, v1.6.0 + PR #34)  
**Theoretical Reference Baseline:** `3f6caa8919ac279f8e5f0733fb69470b24ea9e86` (Phases 11–16B)  
**Forthcoming Manuscript DOI (Author-Reserved; Publication Not Confirmed):** [`10.5281/zenodo.25250528`](https://doi.org/10.5281/zenodo.25250528) *(distinct from any subsequent `v1.7.0` software archival DOI)*  
**Provenance Record:** [PROVENANCE_RECORD.md](PROVENANCE_RECORD.md) · [PROVENANCE_RECORD.json](PROVENANCE_RECORD.json)

---

## 1. Software Environment & Observed Tool Versions

| Component | Exact Observed Version / Identifier |
|---|---|
| Python | `3.13.13` (conda-forge, Clang 19.1.7, standard library only for Phase 17 code) |
| Lean 4 | `Lean (version 4.19.0, arm64-apple-darwin23.6.0, commit 6caaee842e94, Release)` |
| Z3 Solver | `Z3 version 4.16.0 - 64 bit` |
| Bitcoin Core | `Bitcoin Core daemon version v30.2.0` (`/Satoshi:30.2.0/`) |

---

## 2. Executed Verification Suites & Observed Outcomes

1. **Lean 4.19.0 Kernel Proof Audit (`verification/phase17/audit.py`):**
   - Compiled [Phase17Proofs.lean](../../verification/phase17/Phase17Proofs.lean) with `-DwarningAsError=true` and `import Std` only.
   - **Result:** `34` named theorem declarations compiled and audited cleanly; zero `sorry`/`axiom`/`admit`/`native_decide`; transitive axioms strictly within `{propext, Classical.choice, Quot.sound}`. Includes Phase 17B non-circular initiation correspondence, slot alignment, non-vacuous vault clawback, complete-history recovery union, and heterogeneous policy collapse proofs ([PHASE17B_CORRECTIVE_AUDIT.md](PHASE17B_CORRECTIVE_AUDIT.md)).
2. **Z3 4.16.0 SMT-LIB2 Verification (`verification/phase17/smt.py`):**
   - Verified [obligations.smt2](../../verification/phase17/obligations.smt2) (`QF_LIA`, byte-identical to generator `smt_script()`).
   - **Result:** `30` ordered `sat`/`unsat` verdicts matched expected values with exit code `0` and empty stderr (13 baseline + 11 Phase 17B corrective/non-vacuity + 6 release-candidate hardening obligations).
3. **Deterministic Dual-Seed Simulation & Exhaustive Enumeration (`experiments/phase17/run_phase17.py`):**
   - Executed under `PYTHONHASHSEED=1` and `PYTHONHASHSEED=2` and verified exact byte identity via `diff -u`.
   - **Result:** Identical SHA-256 digests across seeds for [RESULTS.json](RESULTS.json), [EXHAUSTIVE_ENUMERATION.json](EXHAUSTIVE_ENUMERATION.json), [COUNTEREXAMPLES.json](COUNTEREXAMPLES.json), and [CLAIM_MANIFEST.json](CLAIM_MANIFEST.json).
   - **Coverage:** `20` comparative/corrective scenarios (`S01`–`S15` core + `S16`–`S20` Phase 17B regressions across Architectures A, B, C1, C2); `512` bounded root-closure topologies; `4,355` quorum parameter tuples ($n \le 10$); `2,401` bounded 4-step traces per architecture variant (`6` variants).
4. **Automated Unit & Tool-Mutation Tests (`experiments/phase17/test_phase17.py`):**
   - Executed with `PHASE17_REQUIRE_TOOLS=1 python3 -m unittest experiments.phase17.test_phase17 -v`.
   - **Result:** `14` test methods passed (`OK`), covering WOTS lifecycle reuse prevention (`ManagedWotsSigner` / `MerkleWotsTree` / atomic `WotsPersistenceWAL` crash-orphan & rollback guards + `k=2` scaled & `k=24` full 67-chain forgery without `secret_seed`), canonical field binding, malformation guards, heterogeneous policy transitions, anchored watermarks, governed recovery union (`V1_normal ∨ V1_recovery`), all 20 scenarios, and negative mutation tests rejecting injected Lean `sorry`, tampered SMT files, and manifest mismatches.
5. **Isolated Bitcoin Core `v30.2.0` Regtest Consensus Experiments (`experiments/phase17/regtest_experiments.py`):**
   - Executed against temporary local disconnected Regtest node (`-networkactive=0 -listen=0 -dnsseed=0`).
   - **Result:** All `5` block-level consensus experiments (`R1`–`R5`, adding `R5_multi_input_all_inputs_consensus`) passed and were archived in [REGTEST_RESULTS.json](REGTEST_RESULTS.json).
6. **Repository Integrity Index Check (`experiments.phase7f_package verify`):**
   - Reconciled only `README.md` and `CITATION.cff` entries plus enclosing index digest for `v1.7.0` metadata and reserved manuscript DOI `10.5281/zenodo.25250528`; all prior frozen releases, historical hashes, published DOIs, and evidence artifacts remain unmodified.
7. **Provenance Record (`experiments/phase17/PROVENANCE_RECORD.json`, `PROVENANCE_RECORD.md`):**
   - Records the evaluated source revision, GitHub Actions workflow run IDs, SHA-256 evidence manifests, preserved tag targets (`v1.0.0`–`v1.6.0`), and scientific qualification without embedding any commit's own hash inside itself. Post-merge `v1.7.0` release verification must confirm `v1.7.0` resolves to the exact merged `main` commit rather than any pre-merge candidate commit.

---

## 3. Reproducibility Commands

Run from repository root (with Lean `4.19.0`, Z3 `4.16.0`, and optionally `bitcoind` `v30.2.0` on `PATH`):

```bash
# 1. Lean 4.19.0 and Z3 4.16.0 formal audits
python3 verification/phase17/audit.py --out /tmp/crv-17-audit
python3 verification/phase17/smt.py --out /tmp/crv-17-audit

# 2. Dual-seed deterministic replay
PYTHONHASHSEED=1 python3 experiments/phase17/run_phase17.py --out /tmp/p17-seed1
PYTHONHASHSEED=2 python3 experiments/phase17/run_phase17.py --out /tmp/p17-seed2
diff -qr /tmp/p17-seed1 /tmp/p17-seed2
for f in RESULTS.json EXHAUSTIVE_ENUMERATION.json COUNTEREXAMPLES.json CLAIM_MANIFEST.json; do
  cmp -s "/tmp/p17-seed1/$f" "experiments/phase17/$f"
done

# 3. Full automated unit & tool-mutation tests
PHASE17_REQUIRE_TOOLS=1 python3 -O -m unittest discover -s experiments/phase17 -p 'test_*.py' -v

# 4. Isolated Bitcoin Core 30.2.0 Regtest experiments
python3 experiments/phase17/regtest_experiments.py "$(command -v bitcoind)"

# 5. Verify SHA-256 artifact manifest and Phase 7F integrity
shasum -a 256 -c experiments/phase17/SHA256SUMS.txt
python3 -m experiments.phase7f_package verify
```

---

## 4. Explicit Limitations & Unverified Scope

- **Non-Replayable Random Regtest Nonces/Txids:** `REGTEST_RESULTS.json` records an observed run whose randomized wallet addresses/blockhashes vary per `bitcoind` execution while consensus boolean verdicts remain invariant.
- **No Production Key Custody or Mainnet Interaction:** All scripts, WOTS-SHA256 keys, and secp256k1 keys are disposable synthetic research artifacts.
- **Python-to-Lean & Hardware WOTS NV-Counter Refinement:** Lean proofs formalize mathematical abstractions; formal extraction/refinement from Lean to Python or Bitcoin Core C++ remains unverified, and defending WOTS OTS signers against physical storage/VM snapshot rollback requires hardware monotonic NV-counters / HSM enforcement beyond software WAL files.
- **External Peer Review & Physical Custody Audits:** Independent cryptographer review, physical root isolation audits, and Bitcoin consensus activation studies remain open.

## Phase 17C qualification boundary

The counts and successful executions above refer to the frozen Phase 17B baseline. The v1.7.1 candidate proposes 48 scoped static SMT obligations, 17 separate abstract transition obligations and receipt schema 2; see [SMT_VERIFICATION_AUDIT.md](SMT_VERIFICATION_AUDIT.md). New results require pinned hosted CI; no full dynamic or implementation-refinement proof is asserted. See [transition model scope](TRANSITION_MODEL_QUALIFICATION.md).
