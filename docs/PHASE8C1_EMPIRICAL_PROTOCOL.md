# Phase 8C.1 registered empirical protocol

## Populations and evidence

The authorized wallet and archival public profiles serve independent purposes.
The wallet profile measures the bounded observation returned by one operator-
selected, already loaded private-key-disabled descriptor wallet on an opt-in
local Bitcoin Core 30.2.0 mainnet endpoint. Its observations stay local. The
public research profile accepts only the deterministic mainnet archival
frame below, and its results contain aggregates and reproducibility metadata.

**Registered archival frame.** Observe chain state at active Bitcoin mainnet
height 100, pinned to
`000000007bc154e0fa7ea32218a72fe2c1bb9f86cf8c9ebf9a715ed27fdb229a`.
Acquire all blocks at heights 1 through 100 inclusive. Include each uniquely
identified non-OP_RETURN coinbase output in those blocks. Exclude the genesis
coinbase. The registered validator requires precisely one coinbase per block,
no regular transactions, and no duplicate coinbase transaction IDs. As of
height 100 no coinbase created at a height of at least 1 reaches the
100-block consensus maturity condition for inclusion *at or below that tip*.
The profile therefore measures this specific historical output population.
The next-block eligibility scenario is candidate height 101. No retrieval or
inference about the outputs' current state follows from this experiment.

**Selection and denominators.** The height interval and inclusion rules
precede data retrieval. This is a census of a restricted historical cohort.
It uses no RNG, estimated sampling weights or sample-selection seed.
The primary estimands are classified UTXO counts over all observed output
counts, and classified integer-satoshi values over all observed satoshis.
Report script family, public disclosure, exposure, and eligibility marginals
and mutually exclusive joint bins. Output and value frequencies use separate
denominators. Zero-valued outputs count once toward the output denominator.
Zero denominators have no percentage. Transaction, owner and wallet frequencies
lack an applicable frame and are outside the profile. The census uses no
sampling confidence interval. Coverage and classification uncertainties
remain explicit, including evidence about historical disclosure for script
forms that conceal their preimages.

Run both the conventional and hypothetical shared secp256k1 discrete-log
assumption against the same frame. The primary joint table separates immature
coinbase outputs from outputs passing the maturity gate under the candidate
height. Report the count and value change when requiring both established
conditional exposure and a passing observable temporal gate on the **same**
modeled route. These values describe a conditional point-in-time intersection.
They measure neither authorization nor expected economic loss.

## Acquisition and validation

The installed wallet adapter uses the same five allowlisted Core reads as
Phase 8B, with explicit mainnet opt-in, literal loopback, the expected reported
network, an owner-authorization declaration and a dedicated-identity
declaration. It rejects the general cookie identity, validates the version
and watch-only wallet capabilities and checks chain and wallet markers before
and after collection. Caller declarations are not server attestation.
Configure Core's server-side `rpcauth` and method whitelist independently.
Wallet view coverage is partial even when the views agree. There is no wallet
or node discovery. See the [adapter security guide](PHASE8B_BITCOIN_CORE_ADAPTER.md).

The archival profile does not use wallet RPC, `dumptxoutset`, a local datadir,
txindex, or an unrestricted chain scan. The explicit, separate research script
checks height 100 against both Blockstream and mempool.space HTTPS responses.
It retrieves at most 100 requested raw blocks from the pinned block backwards
via Blockstream, then gives the raw blocks in ascending height order to the SDK.
There are at most 102 intended requests, at most three attempts per request,
a 210-second acquisition budget and 4,096 bytes per raw block. The SDK requires
correct linkage to the well-known genesis hash, initial difficulty proof of
work, historical header-time constraints, coinbase encodings and subsidy bounds,
matching transaction Merkle roots, unique coinbase transactions and the
predeclared endpoint hash. The block stream is bounded at 400 KiB and 100
blocks. Analysis has a 15-second processing budget between blocks. No full
independent node or current-chain rescan is asserted. Source receipts and the
pinned anchor establish the scope of the archival evidence. The
length-prefixed block-stream digest identifies dataset bytes.

Replay input is a local newline-delimited file of lowercase full-block hex
records ordered by height. The acquisition date records the reported UTC
acquisition day, separate from chain time. Replaying verifies the identical
dataset digest, historical context, aggregate and sensitivity results.
Its replay provenance differs from that of the HTTPS acquisition.
Malformed, extra, missing, or conflicting rows abort analysis before producing
a report. No partial census or inferred denominator is reported. The only
uploaded result in the controlled workflow is aggregate JSON, with no
outpoints, key material, wallet identifiers or raw blockchain records.

```sh
python -m pip install .
python scripts/empirical/archival_mainnet.py --acquire-registered-prefix --local-blocks /tmp/crv-blocks.hex > crv-aggregate.json
python scripts/empirical/archival_mainnet.py --replay /tmp/crv-blocks.hex --acquired-on YYYY-MM-DD > crv-replay.json
```

Use the UTC date recorded in `crv-aggregate.json` for replay. The checked
sources and archival frame are fixed in the protocol and code.
For published API semantics and anchor corroboration, see
[Esplora](https://github.com/Blockstream/esplora/blob/master/API.md) and
[height 100](https://www.blockchain.com/explorer/blocks/btc/100).

The opt-in local wallet example is
[authorized_mainnet_wallet.py](../examples/authorized_mainnet_wallet.py).
The operator supplies the wallet name and dedicated RPC username, and
enters the password locally. The example emits a count-only redacted summary.
The SDK retains exact wallet balances only in explicit local objects.
