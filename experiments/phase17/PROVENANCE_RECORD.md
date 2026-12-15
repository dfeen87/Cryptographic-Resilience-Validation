# Phase 17 / 17B Research Provenance Record (`v1.7.0` Release Candidate)

**Author:** Don Michael Feeney Jr. · Member of Information Physics Institute  
**Machine-Readable Record:** [PROVENANCE_RECORD.json](PROVENANCE_RECORD.json)  
**Target Release Candidate:** `v1.7.0 — Complementary Authorization Architecture and Quantum Containment Boundaries`  
**Pull Request:** [PR #35](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/35) (`feat/phase17-complementary-authorization` -> `main`; unmerged and untagged pending authorization)

---

## 1. Manuscript & Software Identifiers

- **Forthcoming Research Manuscript DOI (Author-Reserved; Publication Not Confirmed):** [`10.5281/zenodo.25250528`](https://doi.org/10.5281/zenodo.25250528)  
  Identifies the forthcoming manuscript accompanying Phase 17/17B (*Complementary Authorization Architecture for Bitcoin: Mathematical Audit, Formal Verification, and Protocol-Level Investigation*) once published. It does **not** assert confirmed publication and is strictly **distinct from any subsequent `v1.7.0` software archival DOI**.
- **Preserved Prior Manuscript & Software Identifiers (Unchanged):**
  - Paper I Manuscript DOI: [`10.5281/zenodo.25109083`](https://doi.org/10.5281/zenodo.25109083)
  - Paper II Manuscript DOI: [`10.5281/zenodo.25114601`](https://doi.org/10.5281/zenodo.25114601)
  - Paper III Reserved Manuscript DOI: [`10.5281/zenodo.25134613`](https://doi.org/10.5281/zenodo.25134613)
  - Separate AILEE Trust Layer v10.8.0 Software DOI: [`10.5281/zenodo.25015276`](https://doi.org/10.5281/zenodo.25015276)

---

## 2. Preserved Baselines, Release Tags & Package Identities

- **Preserved Release Tags (Unmodified):**
  - `v1.0.0` -> `27be36c85e197b404ad38891461cc07306869d08`
  - `v1.1.0` -> `a4b56c367cd8c070c6363ada3ed12a3ea77c0b71`
  - `v1.2.0` -> `bdc45ae745567d0884680a1bf6ae3ca79bbc859a`
  - `v1.3.0` -> `cd894ccaf683fd2076e9ce7e761add4792f768d0`
  - `v1.4.0` -> `cd894ccaf683fd2076e9ce7e761add4792f768d0`
  - `v1.4.1` -> `57cba86b1dd072c5d6d3c71c355c79fdf8ff4e83`
  - `v1.5.0` -> `cce80b561312a125a9a5801b938712e0ab596f36`
  - `v1.6.0` -> `909dcffaea4825c808e0c4f2bfb61570a504323f`
- **Historical & Audit Baselines:**
  - `origin/main` base (`v1.6.0` + PR #34): `ea65e26a23acc4c9868ed8002a258c87cc9af918`
  - Frozen theoretical suite (Phases 11–16B): `3f6caa8919ac279f8e5f0733fb69470b24ea9e86`
  - Audited Phase 17A baseline: `e95aa694fc92c240a39ab231ccdad1ccceff0859`
  - Phase 17B corrective commit: `9c3ef955d299b0cfb07dc89d4aaa11521523c1fb`
- **Version Identity Separation:** Repository release target / SDK distribution `1.7.0`, JSON contract schema `1.0.0`, companion `btc_pq_containment` package `0.1.0`.

---

## 3. Evaluated Source Revision & Observed Workflow Run IDs

*(Non-self-reference rule: No commit embeds its own commit SHA inside its own tree. The exact evaluated code/formal/ledger revision recorded below precedes any subsequent documentation/DOI/provenance commit, and the final merged `main` release commit hash will be recorded externally after authorized merge.)*

- **Evaluated Core Code & Verification Source Commit:** `12d12a35d8dd536489200e553efcaa43597ef94f`
- **Observed GitHub Actions Runs on `12d12a35d8dd536489200e553efcaa43597ef94f`:**
  - **Phase 17 complementary authorization verification (`pull_request`):** Run [`49614966664`](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49614966664) — `success` (`verify-phase17`, `regtest-phase17`)
  - **Phase 17 complementary authorization verification (`push`):** Run [`49614956335`](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49614956335) — `success` (`verify-phase17`, `regtest-phase17`)
  - **SDK contracts and installation:** Run [`49614966849`](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49614966849) — `success` (Python `3.11`, `3.12`, `3.13`, `3.14`)
  - **Lean 4 mathematical proof verification:** Run [`49614966457`](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49614966457) — `success`
  - **Prospective computational validation:** Run [`49614966388`](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49614966388) — `success` (`validation`, `formal`)
  - **Bitcoin Core 30.2 live Regtest:** Run [`49614966511`](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49614966511) — `success` (`bitcoin-core`, `Registered archival mainnet census`)

---

## 4. Evidence Manifests & Verified Artifact Digests

| Artifact | Verified SHA-256 Digest |
|---|---|
| [RESULTS.json](RESULTS.json) | `d7a078f077580b82f1c2fbd32e885e806fc1595e11d1a033ebff5927684b36b9` |
| [EXHAUSTIVE_ENUMERATION.json](EXHAUSTIVE_ENUMERATION.json) | `6bf6e309fa8f23ba9f2b27268bfe2d1ce083b91673f0f988056cf17d74834311` |
| [COUNTEREXAMPLES.json](COUNTEREXAMPLES.json) | `d9dc49a4a6fd5179c4d3ad76306fe041b77abe7115103ddae80f6c8f5a8697f0` |
| [CLAIM_MANIFEST.json](CLAIM_MANIFEST.json) | `49aa4511c0d226473bfcf32802fc6b67dc58cc0393a7043589b4a5d203e279d5` |
| [REGTEST_RESULTS.json](REGTEST_RESULTS.json) | `aabf71ea4094fda63f71de5895143825100aede14f1b96e15f083fba89226a29` |
| [Phase17Proofs.lean](../../verification/phase17/Phase17Proofs.lean) | `b93666678b053277f2085ff97f34fb4ca9ee34abdf8528712be14b50295a2fe0` |
| [obligations.smt2](../../verification/phase17/obligations.smt2) | `78d3c277ccb35ade53a9e9b1714e3e6c33ecc668385611cb19ab4b86a1178ed1` |

Integrity manifests checked via `shasum -a 256 -c experiments/phase17/SHA256SUMS.txt` and `python3 -m experiments.phase7f_package verify` (preserving all prior frozen artifacts cleanly while updating only `README.md`, `CITATION.cff`, and `index_sha256` in [provenance.json](../../reports/phase7f/provenance.json)).

---

## 5. Scientific Qualification Summary & Post-Merge Verification

- **Scope & Classification:** See [FINAL_SCIENTIFIC_QUALIFICATION.md](FINAL_SCIENTIFIC_QUALIFICATION.md) — `34` Lean 4.19.0 declarations, `30` Z3 4.16.0 `QF_LIA` checks, `20` reference scenarios (`A`, `B`, `C1`, `C2`), `512` root topologies, `4,355` quorum tuples, `2,401` bounded traces/variant, `14` Phase 17 unit tests, `5` live Bitcoin Core `30.2.0` Regtest consensus tests (`R1`–`R5`), and `130` SDK tests (`1.7.0`).
- **Qualified Unresolved Boundaries:** Experimental Type 2 verifiers (`C1`/`C2`) are Python reference models, not deployed Bitcoin consensus rules; unmodified Bitcoin Core lacks `BIP-360` P2MR, `OP_CAT`, `SHRINCS`, and `OP_VAULT`; physical root independence, enclave attestation, and hardware monotonic NV-counter defense against VM/storage snapshot rollback for WOTS OTS signers remain open.
- **Post-Merge `v1.7.0` Tag Obligation:** After authorized merge of PR #35 to `main`, confirm `git rev-parse v1.7.0^{commit}` equals the exact merged `main` release commit (not any pre-merge candidate commit) and record that immutable release commit hash in external release metadata / separate provenance receipt.
