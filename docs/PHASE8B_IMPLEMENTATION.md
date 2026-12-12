# Phase 8B implementation record

**Design Top-Down. Verify Bottom-Up. Iterate Across.**

Phase 8B adds a read-only adapter to the v1.1.0 application layer. A successful
receipt describes a partial observed Core wallet view and its source
limitations. A separate projection accepts explicit caller assumptions and
builds a partial Phase 8A inventory.

## Verified baseline and evidence preservation

PR #10 merged as `aef1b2eca2f8699fa1edfe5bb46382e9384a4d46`. The verified
baseline tree is `82c22152c30748edcbd308f315aace7df0b26023`, with passing
[SDK installation](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48990418159)
and [scientific validation](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48990418375).
The frozen v1.0.0 tag identifies `27be36c85e197b404ad38891461cc07306869d08`.
Phase 8B changes no historical engine source, Phase 7 mathematical definitions,
data, formal obligations, counterexamples, test sources or replay commands.
The current Phase 7F index records the README update and excludes application
artifacts. The v1.0.0 manifests retain their pinned source identity.

## Decisions and traceability

| Layer | Decision |
| --- | --- |
| Transport | Fixed Bitcoin Core 30.2.0 JSON-RPC 2.0 profile, direct loopback HTTP, explicit credential provider, five allowlisted methods and fixed parameter profiles. |
| Observation | Version 1.0.0 wallet-specific contract, separate from the four Phase 8A assessment contracts. Complete agreement across bounded probes still yields partial coverage. |
| Money and output identity | Strict UTF-8 JSON, exact decimal or integer token decoding, integer satoshi amounts, explicit outpoints and independently cross-checked scripts and coinbase status. |
| Projection | No new trust roots or targets are inferred. An observed outpoint may be bound to an explicitly declared settlement route. Unknown dependencies and routes preserve the unknown composite result. |
| Scientific basis | Paper I's Appendix B residual-cut model and Appendix D dual-boundary assumptions, and Paper II §3.1–3.3. Core can observe output state. Applicability of routes and operational evidence still come from separate declarations and verification. |
| Packaging | Adapter subpackages and the observation schema ship in the wheel and sdist. Fixtures remain outside the distribution. The existing SDK API, assessment contracts and runtime dependency footprint are preserved. |

See [Paper I](https://doi.org/10.5281/zenodo.25109083),
[Paper II](https://doi.org/10.5281/zenodo.25114601), the
[adapter guide](PHASE8B_BITCOIN_CORE_ADAPTER.md) and the upstream
[JSON-RPC 2.0 interface](https://github.com/bitcoin/bitcoin/blob/v30.2/doc/JSON-RPC-interface.md).

## Verification

The installed SDK suite combines 22 Phase 8A tests with 16 adapter tests.
The adapter tests cover strict RPC access, malformed responses, credential
handling, wallet scope, network mismatch, monetary precision, script types,
provenance, consistency retry, resource limits, redaction and projection.
The existing scientific and artifact workflows continue on the Phase 8B PR.

The [live Regtest workflow](../.github/workflows/bitcoin-core-regtest.yml)
downloads the official Linux x86-64 Bitcoin Core 30.2 archive and verifies
SHA-256 `6aa7bb4feb699c4c6262dd23e4004191f6df7f373b5d5978b5bcdd4bb72f75d8`
before extraction. That checksum matched the release attestations from
[fanquake](https://github.com/bitcoin-core/guix.sigs/blob/085d52f4e2ca3f1c200b7fe597966beba935734a/30.2/fanquake/all.SHA256SUMS)
and [hebasto](https://github.com/bitcoin-core/guix.sigs/blob/085d52f4e2ca3f1c200b7fe597966beba935734a/30.2/hebasto/all.SHA256SUMS).
The CI pin checks acquisition integrity against those published hashes. It
does not perform a new OpenPGP signature verification.

The live command uses the installed package outside the checkout and runs
`python -I tests/regtest/bitcoin_core_30_2.py /path/to/verified/bitcoind`
with the test script path resolved from the checkout. The fixture creates a
fresh test directory and explicit ephemeral RPC port, uses loopback with P2P
disabled, separates setup and assessment RPC users, and checks the two server
whitelists. The mocked suite and the live workflow are separate evidence.
Look for the live result and executable evidence on the PR's exact-head
Bitcoin Core 30.2 run. The local workspace denied binding a loopback socket,
so it was used for mocked and packaging verification only.

## Remaining scope

Core reports script shape, wallet visibility and current observations. Its
responses cannot establish historical public-key disclosure, complete
spending predicates, atomic mempool state, wallet-wide completeness,
physical isolation, endpoint authenticity or execution authority. The
sampling profile is capped at 64 outputs and applies only to the tested
30.2.0 RPC version. Phase 8C should define explicit disclosure-evidence
classification, nested and Taproot script-route accounting, and conformance
for scalable, identity-preserving inventories.
