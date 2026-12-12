# Phase 8F — Final verified computational record

Phase 8F closed on merged commit `d294012ce12edea48a73002c1ad43a965d4c0af3`, tree `f505f5e8c4251b9299b950cd61f51a9beb886b58`. All three PR #26 and all three corresponding main workflows passed. The published v1.2.0 tag predates this validation campaign; it is not changed.

- [Main SDK workflow](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49007641418)
- [Main prospective computational validation](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49007641476)
- [Main Bitcoin Core 30.2 Regtest](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49007641396)
- [Exact qualification JSON](../reports/phase8f/verified_qualification.json)
- [Execution provenance](../reports/phase8f/qualification_provenance.json)

The four installed Python 3.11–3.14 jobs each passed 130 SDK tests on wheel and on sdist (eight successful suites). The emitted qualification JSON was identical across all four jobs, with logged SHA-256 `5c796fe401cd0981e6104ceabb4730ff09afcafae54cbd7e71985d4acff952a3`. Prior report digests are embedded in the qualification JSON. Archive metadata is recorded without claiming independent download or rehash. Seven 8F.4 archive records were returned; the Python 3.13 timing archive was not listed. No runtime samples have been independently extracted.

| Validation | Observed registered result |
|---|---:|
| Integrated architecture cases | 8 |
| Evidence controls | 5 |
| Rejected invalid observation bindings | 4 |
| Matched sensitivity cells / pairwise comparisons | 18 / 45 |
| Unresolved pairs | 15 |
| Randomized architectures / assessment cells | 40 / 640 |
| Paired vectors / coordinate checks | 1,120 / 3,360 |
| Independently assessed randomized cells | 640 |
| Admissible traces enumerated in randomized reference cells | 221,368 |
| Metamorphic comparisons | 120 |
| Additional sensitivity cells / frontier checks | 32 / 24 |
| Additional edge controls | 9 |
| Detected reference disagreements | 0 |
| Structural / migration scaling cases | 6 / 19 |
| Genuine resource-limit rejections | 4 |

The independently assessed randomized cells reuse the earlier 640 cells; counts are not independent samples. The trace count excludes additional transformed and sensitivity cases.

Strict coordinate changes (J1, J2, J3), not counts of independent experiments:

| Matched intervention | Comparisons | J1 | J2 | J3 |
|---|---:|---:|---:|---:|
| Added governance incidence | 320 | 48 | 20 | 20 |
| Earlier confirmation | 320 | 48 | 10 | 10 |
| Nested adversarial families | 480 | 160 | 57 | 57 |

Governance cut strictly decreased in 27 of 40 base/ablation pairs. All direct settlement cuts remained unchanged in that matched experiment.

Structural scaling retained intervals containing the independently known exact cut: 4:[4,4], 8:[8,8], 12:[6,12], 16:[4,16], 20:[4,20], 24:[3,24]. The last four are bounded SDK results, not exact. All 19 migration scaling fixtures matched their closed-form objectives; four registered resource-limit controls rejected as expected.

These results corroborate the declared mathematical model, not its validity as a representation of a particular deployed architecture. They do not establish a universal implementation theorem, physical independence, actual cryptographic compromise, real migration feasibility, operational recovery, or external scientific replication. No authorized mainnet wallet campaign was performed by Phase 8F.

The subsequent [Phase 9 proof and audit](../CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md) includes a [computational reconciliation](../CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md#97-formal-and-computational-evidence) and a later observation about the Python 3.13 timing archive. The original observations above are preserved.
