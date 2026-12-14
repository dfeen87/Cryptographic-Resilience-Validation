# `btc_pq_containment` — Bitcoin Post-Quantum Companion Verification Suite

Standalone, zero-dependency **CPython 3.12** companion verification package applying **Theorems 1, 2, 4, 8 and Proposition M7** from:

> Don Michael Feeney Jr., *Containment After Classical Signature Failure: Exact Boundaries for Placement, Renewal, Maintenance and Reactive Defense* (Preprint, December 14, 2026)

to late-2026 Bitcoin post-quantum proposals (**BIP-360 P2MR**, **SHRINCS** stateful/stateless draft, and **BIP-361 Phase A/B** legacy sunset).

## Parent Preprint Provenance & Isolation

- **Parent preprint frozen artifact commit:** `3f6caa8919ac279f8e5f0733fb69470b24ea9e86` (*Refresh Phase 16B workflow checksum for release CI*, December 13, 2026; PR #32 / `refs/pull/32/head` in [`dfeen87/Cryptographic-Resilience-Validation`](https://github.com/dfeen87/Cryptographic-Resilience-Validation)).
- **Strict isolation:** All files in this companion package live solely under `companions/btc_pq_containment/` (plus `.github/workflows/btc-pq-companion.yml`). No parent verification suite files, Lean 4 proofs, SMT-LIB2 checks, result ledgers, claim manifests, or root `README.md` are modified.

## Scope & Conditional Witness Boundaries

All outputs (`outputs/results.json`, `outputs/summary_unicode.txt`, and `outputs/figure.html`) are **conditional finite-world witnesses under granted failure $Q$** (a stipulated classical signature break on `secp256k1` ECDSA/Schnorr checks). They establish:
- **Neither** quantum timeline estimates, probabilistic risk scores, nor statistical claims;
- **Neither** post-quantum cryptographic hardness proofs;
- **Nor** deployment assurance for any live Bitcoin wallet, custodian, or consensus upgrade.

## Modules & Verified Highlights

1. `btc_pq_containment/core.py` — Exact Section 3–4 finite-world engine (`Theorem 1` $\rho(S)$, `Theorem 2` $E(b; w)$, minimal Hall-deficiency circuits, minimal hitting sets, and $Y_t + Z_t + e_t = Y_0 + G_t$ conservation checks).
2. `btc_pq_containment/routes.py` — Route containment matrix at $b = 0$: legacy exposed-key (`34%`), hash-hidden (`66%`, at-rest vs. mempool spend window), BIP-360 P2MR alone (at-rest vs. classical leaf on-spend), disjunctive `secp256k1 ∨ SHRINCS`, conjunctive `secp256k1 ∧ SHRINCS`, BIP-361 Phase A vs. Phase B, and the Type 1 off-chain 3-of-5 overlay counterexample (`ρ_Type1 = 3 → ρ_Type1+Type2 = 0`).
3. `btc_pq_containment/rollback.py` — Exact Theorem 4 effective-version reuse and weighted exposure calculator modeling SHRINCS stateful counter rollback (`Reverse`, `548 B` minimum `shrincs-bip` stateful size, `4,384 B` = `8 × 548 B`, `8.5 BTC` unavoidable exposure at $N=8, d=4, r=1$) vs. stateless fallback (`5,777 B/sig`, `46,216 B` = `8 × 5,777 B`, `10.5420×` byte overhead, $h = 0$, no state counter).
4. `btc_pq_containment/sunset.py` — Exact Theorem 8 reactive-vs-static minimax calculator ($\mu \ge k - 1$ silent-threat collapse to $C_{\text{static}} = 33$ at $N=100, k=4, A=6$; $\varphi=0$: `1 → 2 → 3 → 33`; $\varphi=1$: `2 → 2 → 4 → 33`) plus Proposition M7's $4d + 8$ vs. $6d + 8$ custodian transition sizing verified with Proposition M1–M3 finite-state checks.
5. `btc_pq_containment/runner.py` — Deterministic dual-seed runner (`PYTHONHASHSEED=1` and `PYTHONHASHSEED=2`) verifying byte-identical `outputs/results.json`, `outputs/summary_unicode.txt` ($\le 3{,}000$ chars), `outputs/figure.html`, and writing `checksums.sha256`.

## Exact Reproduction Steps (CPython 3.12)

Run all commands from `companions/btc_pq_containment/`:

```bash
cd companions/btc_pq_containment

# 1. Run all 22 zero-dependency unit tests
python3.12 -m unittest discover -s tests -v

# 2. Run dual-seed deterministic replay (PYTHONHASHSEED=1 vs PYTHONHASHSEED=2)
#    Asserts byte-identical results.json, summary_unicode.txt, and figure.html,
#    and regenerates checksums.sha256.
python3.12 -m btc_pq_containment.runner

# 3. Verify explicit seed-to-seed byte identity manually (optional)
tmp1="$(mktemp -d)" && tmp2="$(mktemp -d)"
PYTHONHASHSEED=1 python3.12 -m btc_pq_containment.runner --single-run --out-dir "$tmp1"
PYTHONHASHSEED=2 python3.12 -m btc_pq_containment.runner --single-run --out-dir "$tmp2"
cmp -s "$tmp1/results.json" "$tmp2/results.json"
cmp -s "$tmp1/results.json" outputs/results.json

# 4. Verify SHA-256 checksum manifest (Linux / macOS)
sha256sum -c checksums.sha256   # or: shasum -a 256 -c checksums.sha256
```
