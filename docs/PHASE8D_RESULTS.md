# Phase 8D — Verified validation results

## Provenance

The evaluated PR #16 head was `bc3e26202a2525276e15b1ce397668ce3f3f6dea` (2026-12-12). It was merged into main at `5d67ea5046f6c3c039dc28eda3cd7d2cbbd501d5`. The correction to the live artifact-index provenance was metadata-only. All three PR workflows succeeded:

| Workflow | Run |
|---|---|
| Installed SDK | [49000844592](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49000844592) |
| Prospective computational validation | [49000844633](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49000844633) |
| Bitcoin Core 30.2 Regtest | [49000844581](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49000844581) |

All three corresponding main-branch push runs also succeeded: SDK [49001191689](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49001191689), prospective [49001191754](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49001191754), and Regtest [49001191757](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49001191757).

## Controlled synthetic results

The installed wheel and sdist each passed 88 SDK tests on Python 3.11, 3.12, 3.13 and 3.14. The experiment runner independently computed all eight cases and asserted their expected intervals, witness checks, and reference comparisons. All four matrix jobs passed byte-for-byte wheel/sdist replay, and each printed the same report file SHA-256:

`c0b1525ab7e8a470906ad4e8466cca3e194e001b8018c5292ae9515931cf0ae2`

| Controlled architecture | Governance interval | Settlement interval | Explicit same-outcome composite |
|---|---:|---:|---:|
| Separate declared domains | [2,2] | [1,1] | [1,1] |
| Shared host | [1,1] | [1,1] | [1,1] |
| Shared implementation | [1,1] | [1,1] | [1,1] |
| Shared administrator | [1,1] | [1,1] | [1,1] |
| Shared recovery authority | [1,1] | [1,1] | [1,1] |
| Shared mathematical dependency | [1,1] | [1,1] | [1,1] |
| Incomplete inventory, optional common root | [1,2] | [1,1] | [1,1] |
| Strengthened governance | [3,3] | [1,1] | [1,1] |

The table records the assertions confirmed by successful execution of the pinned experiment runner, not a separate direct extraction of the binary artifacts. GitHub Actions reported these artifact archive digests, distinct from the report file digest:

| Python | Job | Artifact ID | Archive SHA-256 |
|---|---:|---:|---|
| 3.11 | 150716989914 | 16628211796 | 7309f725aecba11dca80318ce99109081a3f73a724420030bf2c61955547bfbc |
| 3.12 | 150716989984 | 16628131144 | dcc1c18ce904fec3f0c0a7cfb4a027e80b73ba3db0c2a03a4e0a7b812a0b9d76 |
| 3.13 | 150716989642 | 16628401087 | bab6e3d042312226b257a5fac9ac1238248ac6ee5d6b481dfa2dea0d330e93cc |
| 3.14 | 150716989955 | 16628555160 | 098011abd6eda3d48efcff5aceb6fae2f8e3e401d263dd088dce0d13ac6df0fd |

## Paired live Regtest aggregate

The [job log](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49000844581/job/150716988762) reported one observed synthetic output, 5,000,000,000 satoshis, candidate height 101, conditional cryptographic exposure and known temporal conditions satisfied. Separate declared domains produced governance cut 2 (witness domain-a/domain-b); shared declared host produced governance cut 1 (witness common-host). Settlement and explicitly assumed composite cuts were 1 in both assessments. The same observation and settlement comparison and the prohibited RPC denial both passed.

Artifact `crv-phase8d3-regtest-aggregate`, ID 16627298726, archive digest `sha256:4cfd10f7a73c9f9b0450860774fe179646668cfac49423e5370568bb64d5cc72`. GitHub artifact digests and the JSON file digest printed by SDK jobs are recorded from CI metadata/logs; archives were not independently downloaded or rehashed. Regtest results above were directly recovered from the job log. Artifact retention is controlled by GitHub; the aggregate and provenance are retained here independently of artifact expiration.

## Scope and limitations

The results are conditional on explicit models, not proof of physical independence, authenticated architectural truth, spendability or operational security. Digest checking is content agreement only. Completion families are finite and addition-only; actual membership is unestablished. The live fixture uses synthetic funds on isolated Regtest, not real mainnet wallet activity. The archival mainnet census is distinct; the authorized mainnet wallet campaign remains unexecuted. The frozen v1.0.0 scientific release and publication identities are unchanged.
