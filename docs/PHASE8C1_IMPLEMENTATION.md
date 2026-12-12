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

## Executed verification and gate status

All 67 SDK tests passed in offline wheel and source installs on Python
3.11–3.14. New controls include exact maturity, height and MTP locktime
boundaries, node-local disclosure, same-route negative controls, damaged
or incomplete empirical input and an independently generated synthetic
report-schema fixture. The 33 scientific regression and 25 formal tests,
7 original JavaScript fixtures, phase archive integrity and the Phase 7F
figure correction passed. The wheel and sdist package the unchanged frozen
research engine.

The [controlled Bitcoin Core 30.2.0 run](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48997568784/job/150706318529)
validated the 99/100-confirmation maturity transition, the strict CLTV
height boundary and four synthetic outputs totaling 20,000,000,000
satoshis. It preserved unresolved key evidence and unsupported predicates,
rejected Regtest in the authorized mainnet profile and confirmed that the
restricted RPC identity could not call a prohibited method.

The archival job verified 100 historical mainnet blocks and counted 100
UTXOs with 500,000,000,000 satoshis. Conditional exposure was 100% by
output count and observed value under the hypothetical secp256k1
discrete-log break. At candidate height 101, 495,000,000,000 satoshis
remained maturity-pending and 5,000,000,000 satoshis passed the maturity
gate. Replay reproduced the dataset digest, context and aggregate.

| Empirical verification receipt | Identity |
| --- | --- |
| Evaluated source | [`87d8154ee962f35e6d5cb881e5dbd16c3ae27a65`](https://github.com/dfeen87/Cryptographic-Resilience-Validation/commit/87d8154ee962f35e6d5cb881e5dbd16c3ae27a65) |
| Completed CI | [Run 48997568784](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48997568784), [archival mainnet job 150706395392](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48997568784/job/150706395392) |
| Dataset SHA-256 | `f004d97c88e3575937cf56fa2f3187774ddcb49007f017d2caa32f408e224763` |
| Aggregate-only artifact | [`crv-height-100-aggregate-only` (16626287594)](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48997568784/artifacts/16626287594) |
| Durable record | [Aggregate JSON](../reports/phase8c1/archival_height_100.json) and [results](PHASE8C1_EMPIRICAL_RESULTS.md) |

The historical result applies only to the registered height-100 cohort.
It leaves present ownership, current exposure, broader population
representativeness and operational spendability unestablished. The
authorized current-wallet campaign remains unexecuted because no approved
synchronized wallet source was available in this session. The Phase 8C.1
records and aggregate sit outside the Phase 7F artifact scope.

## Phase 8D scope

Establish independently evaluated architecture and custody evidence,
governance paths, source freshness and explicit coverage. Age and script
conditions alone provide no operational authorization conclusion. A broader
empirical design needs a separately justified and reproducible frame.
Avoid extending historical or operational findings beyond exactly that frame.
