# Phase 8C.1 empirical results

## Appendix A record

**Archival public-chain campaign completed for the registered historical
cohort.** Its scope is the set of non-genesis, non-OP_RETURN coinbase
outputs in the verified Bitcoin mainnet prefix at height 100. The
[empirical protocol](PHASE8C1_EMPIRICAL_PROTOCOL.md) defines inclusion,
exclusion, denominators and acquisition before analysis. The candidate
spending block is height 101. This is a historical census of a restricted
population with no current-wallet or current-network estimand.

The authorized wallet interface has no authorized synchronized wallet
dataset available in this work session. Its network, access, provenance
and accounting behavior was verified separately. All transaction
generation in validation used the isolated synthetic Regtest fixture.

## Dataset and reproducibility

| Item | Observed verification |
| --- | --- |
| Dataset | bitcoin-mainnet-prefix-1-100-v1 |
| Acquisition | 2026-12-12 UTC. Blockstream and mempool.space agreed on the registered anchor. Raw blocks were retrieved from Blockstream. |
| Tip | Height 100, `000000007bc154e0fa7ea32218a72fe2c1bb9f86cf8c9ebf9a715ed27fdb229a`. Median time past was 1,231,656,204 Unix seconds. |
| Verification | 100 blocks, 21,514 bytes. Header linkage, prescribed proof of work, coinbase count and encodings, unique transaction IDs, subsidy bounds and Merkle roots checked against the pinned endpoint. |
| Dataset digest | `sha256:f004d97c88e3575937cf56fa2f3187774ddcb49007f017d2caa32f408e224763` |
| Replay | Dataset digest, chain context, aggregate and conventional sensitivity matched. Timed replay including Python startup was 0.139 seconds in this runner. Timing is secondary operational metadata. |
| Evaluated commit | [`87d8154ee962f35e6d5cb881e5dbd16c3ae27a65`](https://github.com/dfeen87/Cryptographic-Resilience-Validation/commit/87d8154ee962f35e6d5cb881e5dbd16c3ae27a65) |
| CI execution | [Workflow run 48997568784](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48997568784) and [archival mainnet job 150706395392](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48997568784/job/150706395392), both completed successfully. |
| CI artifact | [`crv-height-100-aggregate-only`, artifact 16626287594](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48997568784/artifacts/16626287594). Archive SHA-256 `34fde73fefe42c1cd52c0dd3a25757d17874d958794ec8d9511ff916037bf84d`. |
| Durable aggregate | [Version-controlled aggregate JSON](../reports/phase8c1/archival_height_100.json). |

The aggregate JSON preserves the verified results and reproducibility
metadata. Its canonical content digest is
`sha256:f1be716e6a4bdc4d43fcd641ac66a5d148553ba31ae51f99a8669c6f251238f2`.
The workflow retained no individual outpoint inventory in the aggregate
artifact and removed the temporary raw-block capture.

## Measurements

All 100 observed outputs used P2PK and carried directly visible SEC1
public-key material in confirmed chain data. Total observed value was
500,000,000,000 satoshis (5,000 BTC). Each output had a value of
5,000,000,000 satoshis. All 100 met the public-key exposure condition
under the hypothetical shared secp256k1 discrete-log break. The exposure
bound was `[500000000000, 500000000000]` satoshis within the observed
population. Further disclosure history is unmeasured. Its absence adds
no uncertainty to the direct key material observed in these P2PK scripts.

| Hypothetical exposure and candidate-height eligibility | Output count | Satoshis | Share of observed outputs | Share of observed value |
| --- | ---: | ---: | ---: | ---: |
| Established exposure, coinbase maturity pending | 99 | 495,000,000,000 | 99/100 | 495,000,000,000/500,000,000,000 |
| Established exposure, known temporal conditions satisfied | 1 | 5,000,000,000 | 1/100 | 5,000,000,000/500,000,000,000 |
| **Total** | **100** | **500,000,000,000** | **100/100** | **500,000,000,000/500,000,000,000** |

Requiring the same modeled route to pass its observable next-block gate
reduces the hypothetical exposure intersection from 100% to 1% of both
observed counts and observed value. In this cohort the weightings agree
because the observed values are equal. The conventional sensitivity
profile retained the same eligibility counts and classified conditional
exposure as unestablished for all 100 outputs.

This is a fixed-cohort census, so sampling confidence intervals do not
apply. Public-key visibility and the maturity rule establish the stated
cryptographic and temporal conditions. Full transaction validity,
operational access, wallet ownership, current unspent state, achievable
attack capability and financial loss remain outside the evidence. Current
mainnet frequencies and authorized wallet results require separately
defined, verified frames.
