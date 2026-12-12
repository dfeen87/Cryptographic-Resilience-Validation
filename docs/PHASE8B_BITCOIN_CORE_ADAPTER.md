# Read-only Bitcoin Core wallet observations

Phase 8B connects CRV to a dedicated, already-loaded watch-only Bitcoin Core
wallet in isolated Regtest. The adapter collects observations. The projection
associates them with caller-declared compromise targets. The CRV engine
computes cuts from those declarations. The three operations have separate
trust boundaries.

## Install and scope

Install the Python 3.11–3.14 SDK with `python -m pip install .` or from a built
wheel. The adapter uses the Python standard library. It supports the
**Bitcoin Core 30.2.0** RPC version `300200` and JSON-RPC 2.0. The live gate
pins the upstream Linux x86-64 executable. Other node versions and networks
are outside the supported profile. The Core version, reported chain, and wallet
capabilities are checked on each observation attempt.

Configure the existing test node to bind RPC on the same host as the client.
Only literal `127.0.0.1` and `::1` are supported, using direct HTTP with Basic
authentication. Use an isolated test node and a dedicated descriptor wallet
with private keys disabled, with no external signer configured. Wallet loading
and fixture provisioning are administrative operations outside the adapter.
Use a simple wallet name without path separators. Set an unrelated,
non-sensitive alias for the serialized observation. The fixture disables P2P
networking. The observation carries the P2P flag reported by the node.

Configure a dedicated `rpcauth` identity and server-side method allowlist. This
is an example Core configuration fragment with an identity name. Generate and
configure the authentication verifier separately using Core's supported
`rpcauth` tooling.

```ini
rpcwhitelistdefault=1
rpcwhitelist=crv-observer:getblockchaininfo,getnetworkinfo,getwalletinfo,listunspent,gettxout
[regtest]
rpcbind=127.0.0.1
rpcallowip=127.0.0.1
rpcport=18443
```

Review the configuration of any other RPC users before enabling
`rpcwhitelistdefault`. Client allowlisting and server authorization are
independent. Core's method whitelist does not isolate wallets from identities
that may call the same methods. A general cookie can grant much broader access.
Core's loopback HTTP does not encrypt traffic or authenticate the server to the
client. A hostile local process may impersonate a loopback listener, so process
ownership, endpoint integrity and operating-system isolation are separate
requirements. Keep RPC off public interfaces. CRV neither tests nor asserts
server-side restrictions in production observations.

## Use the adapter

```python
from getpass import getpass

from crv.adapters.bitcoin_core import BitcoinCoreAdapter, BitcoinCoreConfig, RpcCredentials

def credentials():
    return RpcCredentials("crv-observer", getpass("Local RPC password: "))

adapter = BitcoinCoreAdapter(
    BitcoinCoreConfig(wallet_name="crv-watchonly", wallet_alias="regtest-study"),
    credential_provider=credentials,
)
observation = adapter.observe_wallet()
summary = observation.redacted_summary()
```

[The executable example](../examples/bitcoin_core_readonly.py) defaults to a
redacted summary. Its `--check-install` option checks the packaged schema without
connecting. The live mode accepts `--wallet`, `--rpc-user` and an optional
`--port`; it prompts separately for the RPC password. Use `--local-details`
only when directing the sensitive output to a controlled destination.

| Interface | Behavior |
| --- | --- |
| `BitcoinCoreConfig` | Selects the endpoint and wallet. Wallet names are restricted to an ASCII token and are used only for explicit local wallet routing. |
| `RpcCredentials`, `CredentialProvider` | Accept local RPC credentials through an explicit callable. Credentials are omitted from their representation and from results and exceptions. |
| `BitcoinCoreAdapter.observe_wallet()` | Returns a `WalletObservation` after repeated consistency checks. It raises when it cannot establish the supported profile or consistent view. |
| `WalletObservation` | Provides `to_dict()`, `to_json()`, `from_json()`, `content_digest` and `redacted_summary()`. |
| `OutputBinding`, `project_dependency_inventory()` | Associates observed outpoints with explicit caller declarations and returns an `AssessmentSource` projection. |
| `schema("bitcoin_core_observation")` | Returns the packaged [observation schema](../src/crv/schemas/bitcoin_core_observation-1.0.0.json). Its contract version is 1.0.0. |

## RPC capability profile

The private transport dispatches only these methods. It selects the node
root or the configured wallet endpoint and uses fixed positional parameters.

| Method and scope | Accepted parameters | Used fields and purpose |
| --- | --- | --- |
| [getblockchaininfo](https://bitcoincore.org/en/doc/30.0.0/rpc/blockchain/getblockchaininfo/), node | `[]` | Reported chain, validated height, header height, tip hash and initial block download. Checks Regtest before any wallet RPC. |
| [getnetworkinfo](https://bitcoincore.org/en/doc/30.0.0/rpc/network/getnetworkinfo/), node | `[]` | Numeric server version and P2P networking state. Other service and peer data are discarded. |
| [getwalletinfo](https://bitcoincore.org/en/doc/30.0.0/rpc/wallet/getwalletinfo/), selected wallet | `[]` | Wallet identity and private-key, descriptor, external signer, scanning and synchronization markers. No wallet label or balance fields are retained. |
| [listunspent](https://bitcoincore.org/en/doc/30.0.0/rpc/wallet/listunspent/), selected wallet | `[0, 2147483647, [], true, {"maximumCount":65,"include_immature_coinbase":true}]` | Outpoint, confirmations, exact value, script, and wallet safety and solvability indicators. The 65th row means the 64-output profile limit was exceeded. |
| [gettxout](https://bitcoincore.org/en/doc/30.0.0/rpc/blockchain/gettxout/), node | `[observed_txid, observed_vout, true]` | Cross-checks the listed outpoint's presence, amount, raw script, confirmation count, coinbase status and reported tip, with the mempool included. |

The client applies a 1 KiB request cap, a 1 MiB response cap, strict length
framing, unique JSON fields, exact integer request IDs and validated JSON-RPC
2.0 result or error envelopes. It rejects redirects, content encodings and
unexpected endpoints. There are at most two HTTP attempts per allowed
exchange for transport failures or HTTP 503. Connect and socket read timeouts
are configurable and default to three and four seconds. These are socket
timeouts. A complete observation can involve multiple RPC exchanges.

Auth or access failures raise `AuthenticationError`. Unsupported node or wallet
profiles raise `UnsupportedNodeError` or `UnsupportedWalletError`. Transport and
protocol failures raise `RpcTransportError` or `RpcProtocolError`. Core RPC errors
expose only a numeric code. Resource caps raise `ResourceLimitError`.
`SnapshotConsistencyError.reason` identifies unresolved synchronization,
missing or conflicting outputs, or cross-check disagreements. The adapter
does not return a receipt on these failures.

## Observation contract and privacy

An observation contains versioned normalized context, sorted unique
outpoints, and exact integer-satoshi values. JSON monetary tokens are decoded
directly to decimal or integer values. Conversion uses exact rational
arithmetic. Negative or non-finite amounts, fractional satoshis, duplicates,
overflow and monetary-domain violations are rejected. Coinbase maturity
classification follows the 30.2 wallet rule, under which a coinbase at
100 confirmations is still immature in the wallet view. The output state is
separate from wallet-reported `safe` and `solvable`. The deprecated
`spendable` flag is ignored.

The observed script families are P2PK, P2PKH, P2SH, P2WPKH, P2WSH, P2TR and
unknown. Classification matches the outer byte template. Script digests
support consistency comparison without retaining raw scripts in the receipt.
Spending predicates remain unestablished. Script hashes can conceal their
redeem or witness scripts. A Taproot output key does not enumerate key-path
and script-path routes. Script family is not a quantum-resistance or
signer-independence verdict.

The successful view is partial even when two normalized lists agree. Collection
checks the validated chain tip and wallet markers before and after reading a
wallet list and validating every returned outpoint against node state. It reads
the list again and retries the whole observation once on detected disagreement.
A repeated identical tip and wallet view do not establish atomicity or rule
out intervening mempool changes, stale wallet memory, hidden or locked
outputs, or a future reorganization. The adapter does not derive total wallet
balance or absence of UTXOs from this query.

The digest covers the canonical ASCII JSON object without `collected_at`
and `content_digest`. Keys are sorted, insignificant whitespace is removed,
and outpoints are ordered by lowercase transaction ID and numeric output
index. Amounts are integer satoshis. The timestamp is UTC with seconds
precision and records collection completion, separate from the repeatable
content. The digest does not establish authenticity or freshness.

The local observation retains outpoints, script fingerprints, chain tip,
the caller's alias and values. Those fields are sensitive even without keys.
Core responses can contain incidental addresses, descriptors and labels.
They are discarded. The adapter never requests descriptor or key exports.
The redacted summary drops outpoints, script metadata, balances, chain and
wallet identities, timestamps and content fingerprints. It retains counts by
state, which may still disclose information about the observed inventory.
No observation is uploaded automatically.

## Explicit assessment projection

Use an ordinary Phase 8A dependency inventory for caller-declared roots,
components, governance routes and settlement targets. For each declared
settlement path, provide an `OutputBinding(txid, vout, path_id, assumption_id)`.
The bound outpoint must be observed with a recognized outer script family. The
target and assumption are supplied by the caller. The projection preserves the
unmodified observation and bindings and forces dependency coverage to
`incomplete`. In-scope settlement coverage is also incomplete. Caller-supplied
governance coverage is preserved as a declaration. Use incomplete coverage or
explicit scope exclusion when governance routes are unknown. Observed identity,
an alias, or a script family alone never creates a root or a route.

```python
from crv import ResilienceEngine
from crv.adapters.bitcoin_core import OutputBinding, project_dependency_inventory

binding = OutputBinding(txid, vout, "declared-legacy-route", "assume-shared-crypto")
projection = project_dependency_inventory(observation, declared_model, bindings=(binding,))
receipt = ResilienceEngine().assess_structure(projection.dependency_inventory())
```

The projection keeps the composite unknown and can still support diagnostics on
the declared routes. Missing spending predicates are not encoded as infinity.
Existing SDK size limits apply. No established evidence is inferred from
the observation. Evidence of governance or physical independence still needs an
independent source.

## Live gate and Phase 8C

The [live fixture](../tests/regtest/bitcoin_core_30_2.py) runs against the pinned
Core 30.2 executable in a fresh temporary directory with Regtest networking
isolated and separate fixture and assessment identities. See the
[implementation record](PHASE8B_IMPLEMENTATION.md) for acquisition and results.
Run the harness only with a verified 30.2 binary, which the fixture starts and
shuts down itself. It uses synthetic funds and creates its own wallets.

Phase 8C should define a separate outpoint exposure inventory and evidence for
public-key disclosure history, nested scripts, and Taproot routes. It should
also extend resource and pagination semantics before claiming large-inventory
coverage. Deployment and wallet access controls remain external to the CRV solver.
