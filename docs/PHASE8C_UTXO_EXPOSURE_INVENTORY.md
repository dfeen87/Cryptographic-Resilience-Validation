# UTXO-level cryptographic exposure inventory

CRV characterizes a bounded, partial Bitcoin Core 30.2.0 Regtest observation
under a declared threat model. Observed outputs, evidence interpretation,
declared dependencies and mathematical assessments are separate layers.

## Install and use

Install the Python 3.11–3.14 SDK with `python -m pip install .` or from a
built wheel. Exposure analysis uses the standard library and requires a
Python crypto backend with RIPEMD-160 for HASH160 relationships.

```python
from crv.exposure import ExposureEngine, ThreatModel

observation, evidence = adapter.observe_wallet_with_evidence()
inventory = ExposureEngine().assess_utxos(
    observation,
    evidence=evidence,
    threat_model=ThreatModel("hypothetical_secp256k1_dlp_break"),
)
report = inventory.redacted_summary()
```

`observe_wallet()` remains the minimized Phase 8B call. The opt-in variant
collects the same cross-checked observation and returns the raw output
scripts in a **separate local evidence object**. It uses the same five
allowed RPCs and parameters on the same Regtest profile.

| Public interface | Purpose |
| --- | --- |
| `CryptographicEvidence(json_or_dict)` | Validates an observation-bound evidence bundle. Explicit `to_local_dict()` and `to_local_json()` return its sensitive content. |
| `ThreatModel(profile)` | Selects conventional assumptions or a hypothetical secp256k1 discrete-logarithm break. `from_json()` validates the versioned declaration. |
| `ExposureEngine.assess_utxos()` | Produces a deterministic, validated exposure inventory. Missing evidence stays unresolved. Invalid, conflicting or mismatched supplied evidence fails explicitly. |
| `ExposureInventory` | Provides `to_dict()`, `to_json()`, `from_json()` and a count-only `redacted_summary()`. |
| `project_exposure()` | Builds partial Phase 8A dependency and fixed-schedule asset contracts for a selected subset. |

The [synthetic example](../examples/utxo_exposure.py) demonstrates different
visibility states and exact asset reconciliation, with `--json` for the full
synthetic receipt. The [Regtest example](../examples/bitcoin_exposure_regtest.py)
uses the installed adapter, prompts for the designated RPC password and
displays the redacted report. `--check-install` verifies packaged access
without contacting Bitcoin Core.

## Contracts and evidence

Use `crv.schema(name)` to get the packaged JSON Schemas. Each new contract
has schema version 1.0.0.

| Contract | Content |
| --- | --- |
| [cryptographic_evidence](../src/crv/schemas/cryptographic_evidence-1.0.0.json) | Observation digest and identified outpoint records for output scripts, SEC1 public keys, redeem and witness scripts, Taproot leaves and legacy scriptSig history. |
| [cryptographic_threat_model](../src/crv/schemas/cryptographic_threat_model-1.0.0.json) | Named profiles with fixed assumptions. |
| [utxo_exposure_inventory](../src/crv/schemas/utxo_exposure_inventory-1.0.0.json) | Observation, threat and evidence digests, sorted outpoints, route interpretations, evidence references, uncertainty, mutually exclusive balances and overlapping attributes. |

An output script must match the Phase 8B SHA-256 fingerprint and family.
Use lowercase hex for script, key and transaction evidence. Simple SEC1
keys must be valid uncompressed or compressed secp256k1 points. Witness-v0
template interpretation is deliberately limited to compressed SEC1 keys.
Taproot uses validated BIP340 x-only public keys. A matching local key
establishes a HASH160 preimage relationship and local visibility.
The digest of each evidence envelope uses canonical ASCII JSON with sorted
object keys, sorted evidence IDs and unchanged Merkle-path order. The
result digest excludes only its own digest field. A digest allows comparison
of content and supplies no authentication or freshness.

### Supported script interpretations

| Outer script | Bounded interpretation | Evidence and remaining scope |
| --- | --- | --- |
| P2PK | ECDSA single signature | The valid SEC1 key is directly visible in the matched output script. |
| P2PKH, P2WPKH | ECDSA single signature and HASH160 commitment | A supplied valid key must match the commitment. Local evidence and public disclosure are separate. Unobserved history remains incomplete. |
| P2SH | Check HASH160 of the redeem script | Recognizes supported inner ECDSA templates and nested P2WPKH or P2WSH. The redeem script must be no larger than 520 bytes. |
| P2WSH | Check SHA-256 of the witness script | Recognizes supported ECDSA singles, standard threshold multisig and a canonical absolute locktime prefix on a single-key route. Script availability alone establishes local visibility. |
| Bare multisig | Canonical small-integer threshold, direct SEC1 key pushes, CHECKMULTISIG | At most 16 distinct points. Duplicate points and unsupported encodings remain unresolved. Threshold counts do not measure independent roots. |
| P2TR | BIP340 Schnorr output key and key-path dependency | A valid x-only output key is visible, regardless of internal-key custody. A supplied BIP341 control block verifies one leaf commitment and parity. Only BIP342 version 0xc0 single-key CHECKSIG and its supported absolute locktime variant are interpreted. Other leaves and undisclosed routes remain unresolved. |
| Unknown | Recognize the bounded absolute-locktime single-key template where applicable. | All other predicates remain unsupported. |

The absolute locktime template uses a minimal positive ScriptNum,
CHECKLOCKTIMEVERIFY, and DROP, followed by a supported single-key check.
The receipt records the integer locktime. The analyst must establish
whether the condition is satisfied. A timelocked route does not enter
the lower bound. This is a template recognizer. General Bitcoin Script
execution, Miniscript policy analysis, arbitrary nested conditions and
threshold Tapscript are outside the implemented profile.

### Historical disclosure

Historical evidence supplies a bounded raw transaction and one input
index. The supported extraction is a legacy two-push scriptSig with a
valid SEC1 key. Local parsing checks this key against the currently
observed output's key hash. It does not validate the historic input's
signature. Historical transaction content alone does not establish
publication.

An optional `tip_proof` supplies an 80-byte block header, transaction
count and index, and ordered Merkle siblings as displayed transaction
hashes. The header digest must match the observation's best block hash.
The SDK recomputes the **base-serialization txid** and verifies its path to
the header's Merkle root. This qualifies the supported scriptSig as
published relative to the node's reported tip. The BIP141 witness is
excluded from that txid, so witness-only disclosure is outside this proof
profile. Non-tip blocks, proof-of-work validation, chain authentication and
exhaustive disclosure searches are outside the profile. A valid claim can
become stale after a reorganization. The SDK never retrieves raw historical
transactions through RPC. A descriptor or unanchored transaction does
not independently establish publication.

Standards and implementation references include [BIP16](https://bips.dev/16/),
[BIP65](https://bips.dev/65/), [BIP141](https://bips.dev/141/),
[BIP340](https://bips.dev/340/), [BIP341](https://bips.dev/341/), [BIP342](https://bips.dev/342/)
and [Bitcoin Core 30.2 script solver](https://github.com/bitcoin/bitcoin/blob/v30.2/src/script/solver.cpp).

## Threat model and asset accounting

The conventional profile records observable signature and hash dependencies.
It establishes no conditional break. The hypothetical profile assumes an
adversary capable of breaking secp256k1 discrete logarithms for the public
keys established within the evidence. ECDSA and Schnorr use one shared
mathematical assumption. HASH160, SHA-256 and Taproot's tagged commitments
are distinct and are held intact for the measurement. Native post-quantum
settlement and hypothetical successor predicates have no automatic mapping.
Key-hash commitments can have undisclosed preimages; the profile does not
establish quantum safety or operational attack capability.

An output enters `conditional_exposed` when a supported, non-timelocked
route has its public-key signature threshold met under the hypothetical
assumption. Other outputs enter exactly one of `unresolved_exposure`,
`unsupported_predicate` or `exposure_not_established`. The final category
covers recognized routes with only local or unqualified historical key
evidence, and recognized routes under the conventional profile. It provides
no favorable security verdict.

Each observed satoshi enters one bucket. The denominator for any share is
the total unique observed satoshis. `conditional_share` reports the exact
lower and upper numerators over that denominator when it is positive. The
zero-value case omits the share. ECDSA, Schnorr and public-material attributes are overlapping
measures, each computed once per output. The lower bound is established
conditional exposure. The upper bound adds every remaining observed satoshi
because incomplete data cannot rule out exposure. Both describe this observed
set and condition. They are point-in-time amounts in satoshis and measure no
value-time, probability, expected loss or J₃. Coinbase maturity and
confirmations are separate settlement state. An immature output can count
toward the cryptographic bound if its key route meets the hypothetical
condition. That classification makes no claim it can be spent now.

## Privacy, limits and projection

Outputs and their original evidence remain in separate explicit local
objects. The inventory retains identifiers and satoshis, but omits raw
scripts, keys, addresses, descriptors and transactions. It uses opaque caller
evidence aliases and digests for correlation. These identifiers are still
sensitive. The redacted view exposes counts by classification without asset
values, outpoints, script data, observation or wallet identity, evidence
details or digests. Counts can themselves be sensitive. No automatic upload
or history fetch occurs.

The observation retains the 64-output profile. Core's `listunspent` does
not provide a stable wallet cursor, so 65 returned rows cause explicit
failure. One observation can issue at most 284 HTTP exchanges including
snapshot and transport retries. The overall default deadline is 30 seconds
and can be configured between 0.05 and 120 seconds. An active socket is
interrupted on expiry. Python cannot interrupt a caller-supplied credential
callback or impose a hard real-time bound on local scheduling. Evidence is
limited to 256 records, 256 KiB decoded content, 32 historical records,
16 KiB per transaction, 128 inputs and outputs per transaction, and 16
Taproot leaves per outpoint with a control depth of at most 16. Script
limits follow the supported commitment and are capped at 10,000 bytes.
The JSON envelope has the SDK's byte, depth and node bounds.

`project_exposure(inventory, outpoints=(...))` accepts up to eight explicit
outpoints under the hypothetical profile. It preserves the true outpoints
in local bindings and uses model aliases for selected assets. Established
routes share one `secp256k1-dlp` root. Other routes and governance are
unresolved or out of scope. `dependency_inventory()` and
`migration_inventory(dwell_hours=(...), target_cut=...)` preserve incomplete
coverage. The latter describes an explicitly supplied schedule of the same
observed predicates and measures no actual migration. Unselected observed
satoshis are recorded as unresolved in that projected schedule. Re-run the
original evidence before relying on diagnostics from an imported receipt.

See the [implementation record](PHASE8C_IMPLEMENTATION.md) for the tested
Regtest profile and follow-on scope.
