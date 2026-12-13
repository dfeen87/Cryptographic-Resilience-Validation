# Phase 11 evidence, limits and reproduction

**Don Michael Feeney Jr. · Research candidate**

[Plan](PROTOCOL.md) · [Execution events](EXECUTION.md) · [Proofs](MATHEMATICS.md) · [Information audit](INFORMATION.md) · [Architecture](ARCHITECTURE.md) · [Prior work](RELATED_WORK.md)

The [plan commit](https://github.com/dfeen87/Cryptographic-Resilience-Validation/commit/465e923d49c9ba4efe95553f2a6477758dd8fe5b) precedes the implementation in branch history. The plan and first Regtest probe reached the branch together. This was an internal prospective check. The exact public-information example was found by exploratory search. Finite reuse, placement optimization, the extended policy sweep, conditional rank, the full-request bound, selective renewal and the ledger reconstruction are exploratory. All comparisons use exact integers. Counts are deterministic cases or trajectory occurrences, with no interpretation as independent samples or calibrated risks.

## Matched architectures

[Scenario definitions](scenarios.py) · [Campaign](campaign.py) · [Full results](RESULTS.json)

One persistent set, four mobile opportunities (one per observation), four lanes, three required, one device and one administrator per lane, either sufficient to supply that lane. The primary route includes a granted classical predicate. Every legitimate primary path can be served with all lanes up and three votes remain after a single individual lane outage. This service check does not cover correlated outages of multiple lanes. Synthetic dwell is $(1,2,1,3)$ hours, with 100 tagged units always live. A change in active predicate can model a change in the controlling output. These rows do not assert a trace of actual Bitcoin scripts.

Each cut vector lists the minimum persistent root count at each probe after granting the specified break and allowing the declared mobile actions. “Joint” requires all four simultaneously. Exposure is worst tagged unit-hours at budgets 0, 1 and 2. Budget zero still allows mobile acquisitions. The separate gate row measures **hours** only.

| Model | Cuts | Joint | 0 | 1 | 2 |
|---|---|---:|---:|---:|---:|
| Static | 2,1,0,0 | 2 | 400 | 600 | 700 |
| Two fresh periods | 2,1,2,1 | 2 | 0 | 500 | 700 |
| Fresh every decision | 2,2,2,2 | 2 | 0 | 0 | 700 |
| Return to version zero at decision 2 | 2,2,1,2 | 2 | 0 | 100 | 700 |
| All successors derivable from captured state | 2,1,0,0 | 2 | 400 | 600 | 700 |
| Shared host or shared administrator (two cases) | 1,1,1,1 | 1 | 0 | 700 | 700 |
| Two separate recovery domains | 2,2,2,2 | 2 | 0 | 0 | 700 |
| Common recovery administrator | 1,1,1,1 | 1 | 0 | 700 | 700 |
| Classical recovery appointment | 0,0,0,0 | 0 | 700 | 700 | 700 |
| Two additional mathematical controls | 4,4,4,4 | 4 | 0 | 0 | 0 |
| Shared verifier for those two controls | 3,3,3,3 | 3 | 0 | 0 | 0 |
| Both those controls also lost | 2,2,2,2 | 2 | 0 | 0 | 700 |
| External gate alone (hours) | 2,2,2,2 | 2 | 0 | 0 | 7 |
| Final classical route throughout | 0,0,0,0 | 0 | 700 | 700 | 700 |
| Classical route at 0 only | 0,2,2,2 | 2 | 100 | 100 | 700 |
| Classical route at 0 and again at 2 | 0,2,0,2 | 2 | 200 | 200 | 700 |

In the static case one persistent lane and the first mobile capture give two votes. The second capture reaches quorum. The last three dwells give $100(2+1+3)=600$. When every effective version is fresh the same budget reaches only two votes in each view. One returned version reopens exactly one hour. The recovery variants add a route that installs durable power at decision 0. The shared verifier can supply only the two additional mathematical predicates. A verifier controlling the entire final decision would instead supply an independent bypass route. The tests also set every capacity and the persistent budget to zero to isolate the classical break alone.

## Design choices

With boundary prices $(5,1,2)$, the nondominated triples below minimize price and exposure while maximizing the minimum all-stage persistent cut. All eight schedules were recomputed with the two cost methods, then cross-checked using visits since renewal. No ranking across different units is presumed.

| Renew before decisions | Price | Minimum cut | Exposure at budget 1 | Efficient |
|---|---:|---:|---:|---|
| None | 0 | 0 | 600 | Yes |
| 1 | 5 | 0 | 400 | No |
| 2 | 1 | 1 | 500 | Yes |
| 3 | 2 | 0 | 300 | Yes |
| 1, 2 | 6 | 1 | 300 | No |
| 1, 3 | 7 | 1 | 100 | Yes |
| 2, 3 | 3 | 1 | 200 | Yes |
| 1, 2, 3 | 8 | 2 | 0 | Yes |

A better minimum cut can coexist with more exposure. Compare boundary 2 with boundary 3. Requiring strict containment at budget one selects all three boundaries in this particular instance.

The [placement search](design.py) considers eight possible (site, operator, family) triples, four $(i,i,i)$ and four $(i,i+1,i+2)$ modulo four. Choose four lanes and a threshold from 1 through 4. With one persistent incident, one mobile vote and a separate one-root outage, only the first four or last four lanes with threshold three pass. A common build authority defeats every choice. This is an exhaustive search of this catalog alone.

The separate [selective renewal comparison](selective.py) uses six unit-load decisions, five lanes priced $(1,1,1,1,100)$, threshold four and one persistent lane. Two global changes cost $2(104)=208$. Four renewals of only the four cheap lanes cost $4(4)=16$ with the same safety and one-lane omission margin. This arithmetic example assumes no downtime or shared failures. Unit prices with four lanes instead give 8 for both approaches over the same horizon at threshold four. The savings depend on prices and slack.

## Independent calculations

| Exercise | Reference and result |
|---|---|
| Every 3-token/3-slot access relation | 512 relations, 64,000 forward histories. Costs 0, 1, 2, 3 occur 247, 231, 33, 1 times. |
| Heterogeneous systems | 96 systems over seeds 11, 29, 71, 113. Compared 768 subset costs and 288 specified budgets, 99 of them infeasible. 13,657 admitted histories. |
| Reduction to Phase 10K | 512 combinations of prior, required clause and discrepancy over three roots. Read-only call to `joint_cut` after aligning prior semantics. |
| Matched scenarios | 17 instances, 786,875 forward histories. Reference cap 2 roots except 4 for distinct extra controls and 3 for their shared verifier. Every subset has a witness within its cap, so larger budgets cannot improve its minimum. |
| Global renewal | 372 binary-load profiles with thresholds 1–3. Enumerated 8,184 boundary subsets per pricing, 119 infeasible profiles. Checked unit disjointness certificates and weighted optima. |
| Causal policy | 360 additional information structures versus all decision-prefix policies. Strict example costs 5 without signals, 4 with public loads and 3 with foresight. |
| Reusable versions | 1,512 weighted instances, 246,288 assignments. Separately 128 budget comparisons against 65,536 forward history occurrences. |
| Placement | All 280 placement/threshold pairs versus direct control and omission counts. Two successes, zero after common build failure. |
| Conditional rank | 2,048 independent and 1,024 correlated cases versus adaptive source enumeration. One terminal attempt only. |
| Uniform error | 4,096 graph/matrix pairs, 32,768 subset requests. Maximum errors 0, 1, 2, 3 bits occurred 567, 3,232, 296, 1 times. |
| Selective renewal | All lane subsets at all boundaries in 192 three-lane cases and 54 four-lane cases, 112,128 schedules. Explicit propagation of surviving authority for each persistent subset. Another 399 horizon/threshold/size comparisons with the unit-price formula. |

No discrepancy was detected in these comparisons. The [forward reference](reference.py) enumerates complete acquisition subsets including idles and redundant moves. It reads common input objects and never calls the inverse solver. The [guessing oracle](test_information.py) counts secret vectors and the [selective reference](test_selective.py) explores effective capture sets. These are different algorithmic calculations by the same research effort. They share assumptions and are not external replication.

## Disconnected Bitcoin Core 30.2

[Original aggregate](REGTEST.json) · [First hosted job](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49047802004/job/150869337153) · [Later replication](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49050013420/job/150876583369)

The [probe](regtest_epoch.py) reuses the pinned, disconnected Regtest harness and a new disposable wallet. Startup checks Core 300200, zero peers, inactive networking, Regtest and a fresh chain. A 50 BTC synthetic coinbase output is used at the next eligible block after height 100. The external two-of-three check uses local HMAC acknowledgments bound to a domain, network, action, epoch, height-100 anchor hash and digest of the exact signed payment. All keys are in the test process. This control provides no independent custody evidence.

1. Two current receipts passed. Duplicate voting and changed-payment controls failed. Core rejected the missing witness. The test wallet produced an ordinary valid witness.
2. External epoch expiry changed its decision from accept to reject. Core's `testmempoolaccept` returned allowed on the same signed bytes before and after. These are admission checks, separate from actual block inclusion.
3. The transaction was included at 101. Local invalidation and a different empty suffix to 102 restored the predecessor in the active chain inventory, excluding mempool effects. The external watermark stayed advanced. Intentionally feeding the old policy state back into the receipt check accepted the old receipts.
4. The replacement chain included the identical signed bytes at 103. Both inclusions checked raw bytes retrieved from the corresponding block, disappearance of the input, and successor value. Networking remained inactive.

[The reconstruction](replay.py) uses the original aggregate and Phase 10K's immutable ledger. The two successor rows belong to different branches. The cohort includes the entire original amount.

| Active observation | Live satoshis | Active cumulative fee | Can the recorded bytes consume the original in this view? |
|---|---:|---:|---|
| 100 after expiry | 5,000,000,000 | 0 | Yes, next block |
| 101a | 4,999,990,000 | 10,000 | No |
| 102b | 5,000,000,000 | 0 | Yes, next block |
| 103b | 4,999,990,000 | 10,000 | No |

Unit dwell per sampled view gives 10,000,000,000 satoshi-views of opportunity for **that payment only**. It is neither elapsed time measured by Core nor a loss or doubled balance. Each active path pays at most one fee. This forced local switch supplies no probability of a natural fork, no public-network result, no unauthorized transfer and no cryptanalytic evidence. The already signed payment is sufficient to falsify the claim that changing this overlay revokes those bytes at the final verifier.

## Formal scope

[Lean 4.19.0 source](../../verification/phase11/Containment.lean) · [Audit](../../verification/phase11/audit.py) · [Hosted proof job](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49050013361/job/150876583191)

| Declarations | What the kernel checked |
|---|---|
| `deficitCover`, `universalCut` | Supplier coverage given Hall feasibility, and the universal quantifier under an explicit route/cover equivalence. Nonemptiness is a separate gate. |
| `knownRoute`, `publicUpdate` | Logical sufficiency of a known route and congruence of one public deterministic update. |
| `quorumWindow` | Arithmetic feasibility of a common threshold given control and outage counts. |
| `visitBalance`, `reuseFloor`, `finiteReuse` | Natural-number conservation, list induction and unavoidable positive excess. |
| `suffixBarrier`, `elapsed` | Equivalence for a monotone danger predicate and last reset, plus nondecrease of accumulated natural exposure. |
| `projectionBound` | Conditional increment argument for the upper bound on exponent error, given rank growth and extension inequalities. |

The job checked 11 declarations. Three reported no axioms and the rest used only subsets of `propext`, `Classical.choice` and `Quot.sound`. The audit checks names, prohibited source tokens and printed dependencies. It cannot certify the intended meaning of the propositions. Hall's theorem, matroid semantics, the probability model, weighted optima, selective segmentation, program refinement and deployment correspondence remain outside these formal proofs. See [execution events](EXECUTION.md) for a rejected comment and a separate historical harness timeout.

## Reproduction

The [numerical job](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49050013345/job/150876583348) checked 23 tests and both hash seeds on CPython 3.12 at head `16c80959d2ad434a03ef701135a0b4179b498390`, checked out as integration commit `07c7b04e1c6388daac5413e440221da686074a19` against the pinned base. Local CPython 3.14.6 and 3.13.5 passed the tests and reproduced the reports using seeds 1 and 2 respectively. Run from the repository root with Python 3.12 or later. The finite experiments use the standard library.

```bash
set -euo pipefail
out=$(mktemp -d)
p=experiments/phase11
python3 -m unittest discover -s "$p" -v
python3 "$p/replay.py"
for seed in 1 2; do
  PYTHONHASHSEED=$seed python3 "$p/campaign.py" > "$out/RESULTS.json"
  PYTHONHASHSEED=$seed python3 "$p/extensions.py" > "$out/EXTENSIONS.json"
  PYTHONHASHSEED=$seed python3 "$p/dual.py" > "$out/DUAL.json"
  for name in RESULTS EXTENSIONS DUAL; do
    cmp "$out/$name.json" "$p/$name.json"
  done
done
```

| File | SHA-256 of checked-in bytes |
|---|---|
| [RESULTS.json](RESULTS.json) | `889a628c3ba2fd7a28b3b4adb52009215ddf2a69ddaf176b54dbcbe23fdedffb` |
| [EXTENSIONS.json](EXTENSIONS.json) | `7e7b5bddbf98074e92e97c864b2c631591fe048a70b6e3b9bfe321a9b9940c23` |
| [DUAL.json](DUAL.json) | `633d23d71f14702e68c35a6632f494d18f2d6a970c193a032e5d8b5ce3d12300` |
| [REGTEST.json](REGTEST.json) | `0270eea2da70904422c97e13a17a7a9c02ff9a2b30defdcce4d6dba58642c620` |

For the separate proof run use Lean 4.19.0. From the repository root in Bash run

```bash
set -euo pipefail
out=$(mktemp -d)
cd verification/phase11
lean -o "$out/Containment.olean" Containment.lean 2>&1 | tee "$out/axioms.txt"
python3 audit.py "$out/axioms.txt"
```

For live reproduction follow the isolated `bitcoin-core` job in the [Regtest workflow](../../.github/workflows/bitcoin-core-regtest.yml) with the repository installed and the pinned, checksum-verified Core 30.2 binary. Run `python3 experiments/phase11/regtest_epoch.py "$BITCOIND"` with `BITCOIND` set to the verified executable. The probe launches its own temporary node. Compare the `PHASE11_REGTEST` aggregate to the `aggregate` field, excluding provenance. There is no dependency on a running wallet or external chain data. The archival mainnet job is skipped for this branch.
