# Phase 17 — Verification Report and Reproducibility Record

**Author:** Don Michael Feeney Jr. · Member of Information Physics Institute  
**Research Branch:** `feat/phase17-complementary-authorization`  
**Base Commit:** `ea65e26a23acc4c9868ed8002a258c87cc9af918` (`origin/main`, v1.6.0 + PR #34)  
**Theoretical Reference Baseline:** `3f6caa8919ac279f8e5f0733fb69470b24ea9e86` (Phases 11–16B)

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
   - **Result:** `27` named theorem declarations compiled and audited cleanly; zero `sorry`/`axiom`/`admit`/`native_decide`; transitive axioms strictly within `{propext, Classical.choice, Quot.sound}`.
2. **Z3 4.16.0 SMT-LIB2 Verification (`verification/phase17/smt.py`):**
   - Verified [obligations.smt2](../../verification/phase17/obligations.smt2) (`QF_LIA`, byte-identical to generator `smt_script()`).
   - **Result:** `13` ordered `sat`/`unsat` verdicts matched expected values with exit code `0` and empty stderr.
3. **Deterministic Dual-Seed Simulation & Exhaustive Enumeration (`experiments/phase17/run_phase17.py`):**
   - Executed under `PYTHONHASHSEED=1` and `PYTHONHASHSEED=2` and verified exact byte identity via `diff -qr`.
   - **Result:** Identical SHA-256 digests across seeds for [RESULTS.json](RESULTS.json), [EXHAUSTIVE_ENUMERATION.json](EXHAUSTIVE_ENUMERATION.json), [COUNTEREXAMPLES.json](COUNTEREXAMPLES.json), and [CLAIM_MANIFEST.json](CLAIM_MANIFEST.json).
   - **Coverage:** 15 comparative adversarial scenarios across Architectures A, B, C1, C2; `512` bounded root-closure topologies; `4,355` quorum parameter tuples ($n \le 10$); `2,401` bounded 4-step traces per architecture variant (`6` variants).
4. **Automated Unit & Tool-Mutation Tests (`experiments/phase17/test_phase17.py`):**
   - Executed with `PHASE17_REQUIRE_TOOLS=1 python3 -O -m unittest discover -s experiments/phase17 -p 'test_*.py' -v`.
   - **Result:** `7` test methods passed (`OK`), including negative mutation tests rejecting injected Lean `sorry`, tampered SMT files, and manifest mismatches.
5. **Isolated Bitcoin Core `v30.2.0` Regtest Consensus Experiments (`experiments/phase17/regtest_experiments.py`):**
   - Executed against temporary local disconnected Regtest node (`-networkactive=0 -listen=0 -dnsseed=0`).
   - **Result:** All `4` block-level consensus experiments (`R1`–`R4`) passed and were archived in [REGTEST_RESULTS.json](REGTEST_RESULTS.json).
6. **Repository Integrity Index Check (`experiments.phase7f_package verify`):**
   - **Result:** `Verified consolidated index 151 evidence entries 11 catalogue entries 294`. Historical Phase 7F–16B artifacts and `v1.6.0` companion files remain unmodified.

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
- **Python-to-Lean Refinement:** Lean proofs formalize mathematical abstractions; formal extraction/refinement from Lean to Python or Bitcoin Core C++ remains unverified.
- **External Peer Review & Physical Custody Audits:** Independent cryptographer review, physical root isolation audits, and Bitcoin consensus activation studies remain open.
