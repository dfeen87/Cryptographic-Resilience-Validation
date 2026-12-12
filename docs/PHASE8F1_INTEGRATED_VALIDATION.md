# Phase 8F.1 — Integrated cross-layer assessment and contract consistency

## Status and scope

Prospective integration-validation increment on published v1.2.0 (commit `bdc45ae745567d0884680a1bf6ae3ca79bbc859a`). PR #22 passed SDK 49005026228, computational 49005026194 and live Regtest 49005026196. The published tag is immutable; this is post-release validation, not evidence that Phase 8F was included in that release. Candidate execution is pending.

No new SDK features, schemas, solver changes, real-wallet operations or network privileges. The example explicitly translates only the registered synthetic common-adverse-outcome fixture; it is not a general architecture-to-migration adapter or proof of a real architecture's coverage.

## Registered checks

1. Eight existing synthetic architectures: compare the evidence-evaluated inventory with standalone structural input digest and migration receipt. Governance cuts vary (including shared roots and a stronger governance case); direct settlement remains one. For complete declarations the synthetic unchanged-route schedule has J1=1, J2=4 hours and J3=400 satoshi-hours (100 sats, four hours, target two, zero prior failures). For incomplete declarations the conditional finite-completion cut remains diagnostic while effective structural and full-horizon migration metrics are unknown.
2. Five evidence controls: stale, incorrect bytes, incidence discrepancy, conflicting claims, and missing content. The first four downgrade projected coverage and must leave migration metrics unknown. Missing content alone does not downgrade declared coverage under the existing contract, but never establishes claim truth, authentication, independence or actual completion-family membership. This distinction is deliberate; it is not a claim of verified architecture.
3. Synthetic wallet observation of two P2PK outputs (123 and 77 sats), declared hypothetical DLP-break profile. Verify observed exposure and empirical measurement identities/digests, preserve the selected 123-sat observed route, account for 77 unselected sats at each stage, and retain unknown migration metrics despite a conditional modeled settlement cut of one. Compare exact empirical eligibility values and reject changed observed paths, added completion incidence on an observed component, mismatched measurement snapshot and duplicate selection. Aggregate report contains no individual outpoints; redacted SDK summaries are checked separately.
4. Six matched strategies across three registered static budgets: compare 18 sensitivity cells with the standalone migration report, base SDK assessment and full strategy family receipts. Compare all 45 unordered pairwise reports with objective-frontier relations; 15 are expected unknown because one strategy is incomplete in each scenario. Verify goal-aware and objective-frontier membership, digest linkage, pending and unresolved accounting, and exclusion of the unresolved strategy from complete robust envelopes.

The numerical expectations are prospective until candidate CI passes. Checks are correspondence across shared solver APIs, not independent proof of all optimal objectives; independent exhaustive reference expansion belongs to Phase 8F.3. No sampling population, statistical significance, operational security or real migration success is inferred. Assumed confirmation remains modeled. The historical archival mainnet census is separate and the authorized mainnet wallet campaign remains unexecuted.

## Reproduce

Install the development checkout and run:

```sh
python -m pip install .
python examples/integrated_validation.py
```

The SDK CI matrix runs the integration tests against each installed wheel and source distribution, emits a deterministic synthetic aggregate, compares its bytes across distributions and uploads only that aggregate. Capture the actual commit, file SHA-256, test counts and archive metadata after execution. Existing formal and live Regtest workflows remain unchanged. Preserve the frozen releases and historical evidence manifests.
