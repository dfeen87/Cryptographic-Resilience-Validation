# CRV Python SDK

CRV measures finite, declared cryptographic authorization and migration models.
The v1.9.0 release candidate SDK is local and wallet-independent. Its calculations concern the
model you supply. Operational security and physical trust-domain independence
require external evidence.

## Install and run

Use Python 3.11–3.14. The runtime uses the Python standard library. Building
from source requires pip or another PEP 517 frontend and setuptools 77 or newer.

```sh
python -m pip install .
python examples/structural_boundaries.py
python examples/value_time.py
python examples/dependency_evidence.py
```

From a built distribution, run `python -m pip install <wheel-or-sdist>`.
Installation from a wheel requires no build backend or network access.
An offline source build needs the build backend available locally. The wheel
includes all twenty-two version 1.0.0 contracts and the unchanged research engine. A full checkout
is needed for historical replay, including its separate Node.js, Z3 and Git
history requirements. The research engine module is importable as a packaging
detail. Its functions are outside the SDK compatibility contract.

```python
from crv import AssessmentResult, ResilienceEngine, schema

engine = ResilienceEngine()
# dependency_inventory is a dict or UTF-8 JSON document.
receipt = engine.assess_structure(dependency_inventory)
payload = receipt.to_json()
assert AssessmentResult.from_json(payload).input_digest == receipt.input_digest
contract = schema("dependency_inventory", version="1.0.0")
```

For the additional Phase 8D API, see the [dependency evidence guide](PHASE8D_DEPENDENCY_EVIDENCE.md), [completion semantics](PHASE8D_MODEL_COMPLETIONS.md), and [verified results](PHASE8D_RESULTS.md). The SDK distribution version is 1.9.0; the independently versioned JSON contracts remain 1.0.0.

For migration reporting and strategy analysis see [Phase 8E reporting](PHASE8E_MIGRATION_REPORTING.md), [strategy comparison](PHASE8E_STRATEGY_COMPARISON.md), [trajectory sensitivity](PHASE8E_TRAJECTORY_SENSITIVITY.md) and [verified results](PHASE8E_RESULTS.md).

For the Phase 8F computational qualification and Phase 9 mathematical foundation, see [verified qualification](PHASE8F_RESULTS.md) and [CSTRAT and the scientific audit](../CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md). Paper III: [10.5281/zenodo.25134613](https://doi.org/10.5281/zenodo.25134613). No new operational assurance is implied.

## Public contract

| Interface | Behavior |
| --- | --- |
| `ResilienceEngine.assess_structure(specification)` | Measures residual initiating-root cuts per route and boundary, plus an optional one-root uncertainty bracket. |
| `ResilienceEngine.assess_migration(specification, trajectory)` | Measures J₁, J₂ and J₃ on a declared fixed schedule. Each objective has its own witness trajectory. |
| `AssessmentResult` | Immutable receipt with `input_digest`, `to_dict()`, `to_json()` and `from_json()`. The deserializer validates wire shape and internal consistency. Verification requires the original inputs and an independent rerun. |
| `schema(name, version="1.0.0")` | Returns a detached JSON Schema for one named contract. |
| `AssessmentSource` | Read-only adapter protocol. Implement `dependency_inventory()` to return a versioned inventory. The caller explicitly chooses whether to assess it. |
| `SDK_VERSION`, `SCHEMA_VERSION` | The distribution version and independent input and result contract version. |

`ValidationError` means a malformed or unsupported model. Its subclass
`UnsupportedSchemaVersion` is raised for unsupported versions.
`ResourceLimitError` means the computation or validation could exceed a
documented bound. `ComputationError` indicates a failed computation or an
unexpected engine identity. All derive from `AssessmentError`. A resource-limit
exception or calculation failure yields no result. The structural search can
instead return an explicitly certified interval when it has proved a lower and
upper bound within its deterministic search budget.

## Input schemas

Every document requires `schema_version: "1.0.0"` and a `contract` discriminator.
The packaged [JSON Schemas](../src/crv/schemas) list required fields, optional
fields and primitive constraints. Runtime validation also enforces referential
and relational invariants.

| Contract | Scope |
| --- | --- |
| [dependency_inventory](../src/crv/schemas/dependency_inventory-1.0.0.json) | Declared roots, strata, component incidence, directed unary mathematical reductions, and compromise targets grouped by authorization path. The governance and direct settlement boundaries each declare coverage. Optional fields declare prior failures, admissible additional roots, the radius of at most one unknown root, and evidence claims. |
| [adversarial_trajectory](../src/crv/schemas/adversarial_trajectory-1.0.0.json) | Static, mobile, persistent, or explicitly remediated trajectories. A per-stage budget applies to active initiating failures. Optional restricted roots apply to trajectory states. An explicit static family can restrict the constant traces. Dynamic modes can limit acquisitions after stage zero. Mathematical irreversibility forbids losing mathematical roots. |
| [asset_migration](../src/crv/schemas/asset_migration-1.0.0.json) | Ordered stages, elapsed whole hours, stage governance targets, unique output identities, integer satoshis, explicit output-specific governance and settlement families, unresolved value and modeled one-to-one lineage. |
| [assessment_result](../src/crv/schemas/assessment_result-1.0.0.json) | Scope and assumption IDs, classified evidence, input digest, SDK and engine identities, computation state, and either structural cuts or migration metrics. |

A target contains one or more components, all of which must be reached for the
target to hold. Targets and routes are alternatives within the declared
protected outcome. A root compromises a component if its mathematical
reduction closure intersects the component's incidence. A reduction edge
requires a declared assumption ID. The caller is responsible for specifying the
parameter regime and justification in external documentation. Root labels
`math`, `prim`, `impl`, `infra`, and `auth` are classifications, not proof
of independence. Prior failures apply before the residual search and are not
charged as additional roots.

Use boundary coverage `incomplete` for missing paths or an unestablished path
inventory. Use `out_of_scope` for a boundary excluded from the assessment.
Both keep the composite unresolved. An explicitly empty target family is a
closed model choice. An empty target is invalid. An empty allowed-root set is
literal and excludes every additional known root. It still permits a
zero-root residual when prior failures already suffice.

For migration, every stage declares governance targets and unresolved satoshis.
Every live output explicitly lists its applicable governance targets, which
must be present in that stage, and its direct settlement targets. An initial
output is live from stage zero. A successor requires a declared predecessor and
an authorization stage. If the successor confirms, it replaces the
predecessor at the beginning of the specified later stage. Without
confirmation the predecessor stays live and its value contributes to
`pending_migration_sats` at the horizon. The initial authorization and
confirmation can be separated by zero elapsed hours if intervening stages
have zero dwell. This is an explicit model of ordering, not validation of a
chain event. One-to-one lineage conserves value. Splits, merges, fees, reorgs,
and balance discovery are outside this profile.

All complete-boundary claims are declarations. Use an incomplete coverage
flag for an unestablished asset, route, or dependency inventory. Unresolved
satoshis denote additional value outside the identified live output set, and
must not duplicate it. Either unresolved value or incomplete coverage
makes the full-horizon metrics unknown. The empty static family `[]` yields
unknown metrics and an `empty_feasible_family` limitation. The family
`[[]]` contains one feasible constant trajectory with no failures.

## Interpret results

| Representation | Interpretation |
| --- | --- |
| `exact` | Matching finite bounds, one minimum-cardinality witness and complete cardinality search. A zero cut has the empty witness. Other inclusion-minimal witnesses are not enumerated. |
| `bounded` | A certified lower bound and a feasible witness at the upper bound after the deterministic search budget is reached. |
| `infinite` | Explicit `{"kind":"infinite"}` bounds. `empty_target_family` and `unreachable_targets` distinguish why no finite modeled witness exists. |
| `unknown` | Required scope or coverage is unresolved. Per-path and declared-only cuts may still be available. No numeric sentinel is used. |

The composite includes both enforcement boundaries. A stronger governance
route cannot remove a weaker applicable direct settlement route. Availability
requires separate outage incidence and is unevaluated. An optional
`unknown_root_scope` gives an upper cut bound from the declared graph and a
lower bound from a fresh initiating root that reaches the full stated radius.
That root is admissible in the augmented query even when known roots are
restricted. The bracket holds only for at most one new root with no reduction
edges and with a blast radius contained in the supplied set. The exclusion
flag tests Paper I Eq. (C.10a), including the effect of prior failures. The
bracket excludes omitted targets, omitted paths, incorrectly described
reductions and multiple additional roots. Incomplete scope makes the
bracket unknown even if the two diagnostic computations are exact.

J₁ minimizes the stage residual cut over admissible traces, excluding stage
zero. J₂ maximizes the hours strictly below the target cut, including stage
zero. Both use the modeled disjunction of stage governance and all live
outputs' applicable routes. J₃ maximizes the sum of unique live satoshis
strictly below the target, multiplied by their stage hours. An infinite
stage cut contributes zero shortfall. Value-time exposure is neither a
probability nor expected financial loss. The protocol measures a supplied
schedule and does not search for an optimal or feasible migration schedule.

Evidence claims cover the eight Paper I envelope dimensions. The receipt
records their caller-supplied three-valued statuses and Strong Kleene
conjunction with absent claims treated as unknown. An explicitly violated
claim makes the supplied conjunction violated. All independently verified
statuses and the independent conjunction remain unknown. Even eight
caller-supplied satisfied statuses do not establish the operational
envelope. This SDK validates shapes, references and arithmetic and returns
modeled measurements. It has no attestation or deployment verification.

## Bounds, privacy and versioning

Structural inventories allow 24 roots, 64 components, eight paths per
boundary and 32 targets per path. Up to eight residual candidates use the
frozen exact enumerator. Larger searches use sorted cardinality layers with
at most 2,048 candidate evaluations per cut and a constructive greedy upper
bound. Migration is limited to eight roots, eight stages, 16 output records
and 64 adversarial states. Each stage accepts up to 8,760 hours. The sum of
live plus unresolved value per stage may not exceed 2.1 quadrillion satoshis.
The horizon's total possible value-time must fit in a JSON safe integer. A
conservative two-million-work-item cap counts admissible states times the
number of root subsets times the total target count across modeled cut queries.
Asset and graph references must be unique and internally consistent.

Inputs are JSON objects, emitted from plain Python JSON types or strict UTF-8.
The parser caps a document at 1 MiB, 40,000 nodes and depth 24. It rejects
duplicate object keys, floats, exponents, negative zero, and integers
outside the IEEE-754 exact-safe interval. Strings are ASCII. Use opaque,
case-sensitive non-sensitive aliases for IDs and assumptions. No notes,
scripts, credentials, raw wallet files, endpoint URLs or free-text metadata
are accepted as fields. The core makes no network calls, logs no assessment
payloads and supplies no signing or broadcasting interface.

The SHA-256 input digest covers the ASCII JSON encoding of the normalized
`{"specification": ..., "trajectory": ...}` envelope. Structural requests
use JSON null for the trajectory. Object keys are sorted in ASCII order,
whitespace is omitted, and integers are serialized in decimal. All input
arrays are sorted by the canonical encoding of their normalized elements
except the migration stage sequence, which is ordered. Unicode escapes
decoding to ASCII are treated as their ASCII characters. Non-ASCII code
points, including surrogate escapes, are rejected. Omission and an explicit
default are distinct encodings. A digest supports comparison of content and
provides no independent authenticity, freshness or proof of independence.

Only schema version 1.0.0 is supported. Unknown keys fail validation. Future
security-critical input changes require a new, explicitly selected contract
version. Public imports and existing 1.0.0 meaning are preserved within
backward-compatible SDK releases. Future adapters should translate read-only
data into the versioned contracts and report gaps before assessment.


### Phase 10 research boundary

The [deployment assurance record](../DEPLOYMENT_ASSURANCE.md) documents a separate experimental qualification harness, not a new SDK execution or custody interface. Run its live experiments only from a repository checkout in the specified disposable Regtest environment. The published v1.4.0 tag is the v1.3.0 snapshot; see the [integration record](../experiments/phase10/INTEGRATION_RECORD.json) for the correction. The v1.4.1 integration record is historical. The v1.6.0 release introduced the separately packaged [Bitcoin post-quantum containment companion](../companions/btc_pq_containment/README.md), whose independent package version remains 0.1.0. The published v1.7.0 adds the Phase 17/17B research investigation ([experiments/phase17](../experiments/phase17/COMPLEMENTARY_AUTHORIZATION_ARCHITECTURE.md)) without altering SDK runtime capabilities, contract schema `1.0.0`, or custody permissions.

The v1.8.0 release adds a separate Phase 18 comparative workbench archive and computational replay without changing SDK contracts or runtime assessment capabilities. The v1.9.0 candidate adds Phase 19 legacy-network continuity qualification (`experiments/phase19`) with zero core runtime dependencies. The v1.7.1 Phase 17C formal baseline and v1.8.0 Phase 18 baseline remain frozen.
