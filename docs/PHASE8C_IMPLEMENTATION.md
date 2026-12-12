# Phase 8C implementation record

**Design Top-Down. Verify Bottom-Up. Iterate Across.**

Phase 8C adds point-in-time exposure measurements over the observed
Regtest UTXO set. It separates raw evidence, verified cryptographic
relationships, conditional classifications and Phase 8A model projections.

## Baseline and scientific traceability

The verified baseline is the Phase 8B merge
`a206782e4920425efaeed5d7c3c6380e4bbdaa5d`, tree
`559e2b3ad450d95b1a2bf29025c79ae63d89d601`. Its
[SDK](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48992332118),
[live Regtest](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48992332151)
and [science](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/48992332124)
checks passed. The verified tree matched PR #11's source tree. No engineering
documentation changes followed that merge on the baseline. PR #10 supplies
the assessment contracts. Frozen v1.0.0 resolves to
`27be36c85e197b404ad38891461cc07306869d08`.

[Paper I](https://doi.org/10.5281/zenodo.25109083) establishes modeled initiating
roots and differentiated enforcement boundaries. [Paper II](https://doi.org/10.5281/zenodo.25114601)
separates structural, temporal and asset-weighted effects. Phase 8C uses
each UTXO once at an observed point in time. It does not change their
scientific definitions or simulate a migration. The Phase 7F current index
reflects only the README and retains the scientific scope. The frozen engine,
datasets, verification and replay artifacts keep their original identities.

## Engineering decisions

- Reuse the Phase 8B five-method Core 30.2 Regtest profile. Opt-in evidence returns cross-checked output scripts separately and adds an observation-wide deadline. Core wallet and funding authority remain outside the installed adapter.
- Verify SHA-256 and HASH160 commitments directly. BIP340/BIP341 curve and control-block checks use public inputs only.
- Anchor selected legacy scriptSig disclosure by base txid to the observed tip's Merkle root. Unanchored and witness-only history cannot qualify as public evidence in this profile.
- Keep all unresolved observed balances in the upper bound of the hypothetical measurement. Count each output once regardless of threshold, key count or alternate routes.
- Limit model projection separately from classification. One common declared DLP root connects qualifying ECDSA and Schnorr routes. Infrastructure, complete authorization and operational assurance stay unknown.

The [Phase 8C guide](PHASE8C_UTXO_EXPOSURE_INVENTORY.md) records the
classification matrix, schema fields, plaintext retention boundary,
assumptions, canonical encoding, and limits.

## Verification

The installed suite includes 38 Phase 8A/8B cases and 14 exposure cases.
Phase 8C tests include both a pinned source BIP341 two-leaf vector and
synthetic controls for mismatched commitments, invalid points, stale or
unanchored transaction evidence, copied outpoints, upper bounds, exact
monetary conservation, shared failure roots, and the overall deadline.

The PR workflow exercises a clean wheel and source install across Python
3.11–3.14. The [isolated fixture](../tests/regtest/bitcoin_exposure_30_2.py)
runs the checksum-pinned real Bitcoin Core 30.2.0 executable. It sets up
independent outpoints, derives a real historical tip proof, and keeps all
privileged RPCs in the fixture. PR workflow evidence records the live outcome
separately from mocked and vector results.

## Phase 8D

Add independently evaluated dependency and governance evidence. Preserve
provenance and distinguish physical isolation from shared mathematics.
If the inventory scope expands, establish stable identity-preserving
collection and historical provenance before widening completeness claims.
General Script interpretation, witness commitments for historical disclosure
and historical block ancestry need reviewed, independently validated profiles.
