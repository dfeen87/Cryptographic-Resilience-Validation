# Phase 8D.3 — Controlled architecture validation protocol

Baseline: f8a127566f70f2f5dbb4cf7019c27a86438fc2a0 (merged Phase 8D.2). Prior SDK, prospective validation and Regtest workflows succeeded at 045ffa92ca64ec42da66450333870e6acc91d464. New results must be obtained at the candidate commit; passing prior CI is not evidence for this phase.

## Synthetic experiment design

Run `python -m pip install .` and `python examples/dependency_evidence.py`. The script emits computed receipts, complete synthetic architecture declarations, evidence records, fixed outcome assumptions, cut witnesses, intervals and independent reference-check status. The following expected results are specified separately from the computed values and asserted by the script.

| Synthetic architecture | Expected governance interval | Expected settlement | Expected same-outcome composite |
|---|---:|---:|---:|
| Separate declared signing domains | [2,2] | 1 | 1 |
| Shared host | [1,1] | 1 | 1 |
| Shared implementation | [1,1] | 1 | 1 |
| Shared administrator | [1,1] | 1 | 1 |
| Shared recovery authority | [1,1] | 1 | 1 |
| Shared mathematical root | [1,1] | 1 | 1 |
| Incomplete inventory with optional common root | [1,2] | 1 | 1 |
| Stronger governance, unchanged settlement | [3,3] | 1 | 1 |

All use an explicitly modeled monotone unit-cost adversary. The direct settlement target is unchanged. The composite assumes either path reaches the same declared adverse outcome; it is not an operational assertion. The common-root variants add one initiating root incident to both signers, without collapsing non-transitive relationships. Synthetic digest checks verify content agreement only. Each small model is checked against independent enumeration by the SDK. The wheel and sdist output must match byte-for-byte; CI uploads the synthetic result and records its SHA-256. No result is claimed until execution passes.

## Paired live Regtest design

The isolated Bitcoin Core 30.2 fixture creates a watch-only wallet and a synthetic coinbase to a public-key script, then mines 99 additional blocks. It observes once through the existing restricted adapter at height 100. Phase 8C exposure and Phase 8C.1 eligibility are evaluated on the same evidence. The fixture binds the same selected observed output to two explicitly synthetic off-chain architectures; the second adds a common host. Expected governance cuts are 2 and 1; both settlement and explicitly assumed composite cuts remain 1. Observed source data, predicate, satoshi value and temporal eligibility must be unchanged, and the prohibited transaction RPC must be rejected. No real funds, mainnet execution, new RPC permissions or infrastructure discovery. The workflow publishes only aggregate counts, synthetic cut/witness labels and comparison outcomes, not outpoints or receipt digests.

## Reproduction and acceptance

Installed SDK unittest discovery includes replay, malformed inputs, oversized payloads, deadline failure, no implicit evidence reads, redaction, detached receipts and unverified continuity checks. Existing historical integrity checks remain required. Review all CI jobs for the exact PR head, including the pre-existing bounded archival census; that census is not a new Phase 8D experiment. Archive the computed aggregate/controlled result, artifact/run IDs, exact evaluated commit and digest in a follow-up implementation record after successful execution. Do not publish private architecture inventories or actual wallet identifiers. No release or merge is authorized.

## Appendix A candidate scope

Minimum cuts over initiating roots and explicit common-cause relationships are established fault-tree techniques. The potential application-layer extension is the reproducible binding of bounded, versioned evidence evaluation to a declared finite family of residual cryptographic authorization models and independent observed settlement predicates. See NRC, *Fault Tree Handbook*, NUREG-0492 (1981), https://www.nrc.gov/regulations-legislation/nureg-series-publications/publications-prepared-by-nrc-staff/sr0492; and NIST SP 800-160 Vol. 2 Rev. 1, *Developing Cyber-Resilient Systems* (2021), https://csrc.nist.gov/pubs/sp/800/160/v2/r1/final. These are preliminary comparison anchors, not a comprehensive novelty review. No new cut-set theorem or operational assurance is claimed.

Model-family membership remains a conditional assumption; computed extrema do not establish real independence, truth of evidence, availability, spendability, revocation or operational security. The controlled Regtest result cannot generalize to a deployed mainnet population. The published papers and frozen release remain unchanged.

## Executed validation

The candidate protocol above is retained for reproducibility. See [verified Phase 8D results](PHASE8D_RESULTS.md) for the passing PR and main CI identities, confirmed assertions, recovered Regtest aggregate and artifact digest references. This does not enlarge the scientific scope of the protocol.
