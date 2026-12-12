# Phase 8C.1 implementation record

**Design Top-Down. Verify Bottom-Up. Iterate Across.**

## Baseline

The verified baseline is the Phase 8C merge
`48ed0a3a3e9290f6831cf398b0678aa9920b2987`, tree
`7abdc23d30c92762b5625b6f3b5fc76cf9e07d3e`.
The [SDK](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48995193091),
[Regtest](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48995193148)
and [research](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48995193085)
workflows passed. The v1.0.0 frozen reference remains
`27be36c85e197b404ad38891461cc07306869d08`. The frozen engine and
original scientific reports, obligations and negative findings are outside
the patch. The live Phase 7F index accounts for the current README hash.

## Architecture and scientific scope

- The authorized wallet adapter uses an explicit network and copies only the
  same bounded read-only Core profile into the independent observation
  contract. It validates the watch-only wallet and returns local results
  with an explicit sensitive export. The server restriction is an operator
  declaration.
- `crv.empirical` exposes the separate authorized wallet and archival
  profile entry points. Its observation, evidence, eligibility context
  and empirical report schemas use version 1.0.0. The archival report
  contains aggregate-only records and separate dataset metadata.
- The joint matrix and conditional bounds count each outpoint once.
  Conditional exposure does not require maturity or an established
  temporal gate. The same-route intersection evaluates these separately.
  No statistical sample is declared.
- The empirical workflow runs only after the controlled Phase 8A–8C.1
  Regtest suite passes for the same revision. It independently checks
  the modern fixture boundaries and the archival acquisition and replay.
  Local packaging and science verification are independent checks.

See the [registered empirical protocol](PHASE8C1_EMPIRICAL_PROTOCOL.md),
[eligibility specification](PHASE8C1_CONSENSUS_ELIGIBILITY.md) and
[results](PHASE8C1_EMPIRICAL_RESULTS.md). The classifications retain the
shared mathematics of [Paper I](https://doi.org/10.5281/zenodo.25109083)
and the separate result classes from [Paper II](https://doi.org/10.5281/zenodo.25114601).
These are point-in-time balances and permitted temporal-gate observations,
not new migration trajectories.

## Phase 8D scope

Establish independently evaluated architecture and custody evidence,
governance paths, source freshness and explicit coverage. Age and script
conditions alone provide no operational authorization conclusion. A broader
empirical design needs a separately justified and reproducible frame.
Avoid extending historical or operational findings beyond exactly that frame.
