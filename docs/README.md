# Cryptographic Resilience Validation documentation

[Repository overview](../README.md) · [Release history](../CHANGELOG.md) · [Citation metadata](../CITATION.cff)

## Use the SDK

| Task | Start here |
| --- | --- |
| Install the package and run your first assessment | [SDK guide](PHASE8A_SDK.md) · [Runnable examples](../examples/) |
| Inspect a Bitcoin Core wallet or UTXO exposure | [Read-only adapter](PHASE8B_BITCOIN_CORE_ADAPTER.md) · [UTXO exposure inventory](PHASE8C_UTXO_EXPOSURE_INVENTORY.md) · [Empirical scope and results](PHASE8C1_EMPIRICAL_RESULTS.md) |
| Evaluate architecture and dependency evidence | [Dependency evidence guide](PHASE8D_DEPENDENCY_EVIDENCE.md) · [Evidence semantics](PHASE8D_EVIDENCE_SEMANTICS.md) · [Model completions](PHASE8D_MODEL_COMPLETIONS.md) |
| Compare migration schedules and strategies | [Migration reports](PHASE8E_MIGRATION_REPORTING.md) · [Strategy comparison](PHASE8E_STRATEGY_COMPARISON.md) · [Trajectory sensitivity](PHASE8E_TRAJECTORY_SENSITIVITY.md) |

## Read the research

| Phase | Research and evidence |
| --- | --- |
| 7A–7F | [Scientific consolidation](PHASE7F_SCIENTIFIC_CONSOLIDATION.md) · [Mathematical contributions](PHASE7F_MATHEMATICAL_CONTRIBUTIONS.md) · [Counterexamples](PHASE7F_COUNTEREXAMPLE_CATALOGUE.md) |
| 8F–9 | [Computational results](PHASE8F_RESULTS.md) · [Mathematical foundations](../CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md) · [Proof index](../MATHEMATICAL_PROOFS.md) |
| 10A–10G | [Deployment assurance](../DEPLOYMENT_ASSURANCE.md) · [Phase 10 qualification record](../experiments/phase10/qualification_record.json) |
| 10H–10K | [Joint exposure and chain reversals](../experiments/phase10k/README.md) · [Proofs](../experiments/phase10k/MATHEMATICS.md) |
| 11 | [Distributed quantum-threat containment](../experiments/phase11/README.md) · [Mathematics](../experiments/phase11/MATHEMATICS.md) · [Evidence](../experiments/phase11/EVIDENCE.md) |
| 15A–16B | [Phase 15A audit](../experiments/phase15a/AUDIT_REPORT.md) · [Phase 16A corrective specification](../experiments/phase16a/MATHEMATICAL_AUDIT_AND_CORRECTIVE_SPECIFICATION.md) · [Phase 16B qualification](../experiments/phase16b/FINAL_QUALIFICATION_REPORT.md) · [v1.5.0 integration record](RELEASE_1_5_0.md) |

## Reproduce and audit results

- Start with the [replication guide](PHASE7F_REPLICATION_GUIDE.md) and the [historical environment and provenance record](PHASE7E_PROVENANCE_AND_LIMITATIONS.md).
- Trace published evidence through the [artifact index](../reports/phase7f/artifact_index.json), [evidence registry](../reports/phase7f/evidence_registry.json), and [archived reports](../reports/).
- Inspect [Phase 16B proofs and solver obligations](../verification/phase16b/), the [claim manifest](../experiments/phase16b/CLAIM_MANIFEST.json), and the [reproducibility checks](../.github/workflows/).
- Check the [research limitations](PHASE7F_RESEARCH_LIMITATIONS.md) and [validation scope](VALIDATION_SCOPE.md) before relying on an assessment.
