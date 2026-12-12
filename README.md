# Cryptographic Resilience Validation

**Research candidate — v0.1.0-dev | Proposed / Modeled only**

A companion computational research programme for the frozen Version 5 manuscript, *Cryptographic Failure Resilience and Minimum Trust-Domain Cut Analysis for Post-Quantum Hybrid Bitcoin Wallet Governance* (Appendices B–D).

This repository investigates exact dependency-hypergraph cuts, Byzantine checkpoint restoration, adaptive migration, unique-UTXO exposure, containment and the dual-boundary acceptance envelope. It does not modify archived Observed AILEE Trust Layer v10.8.0 artifacts.

Reference software: [AILEE Trust Layer v10.8.0](https://github.com/dfeen87/AILEE-Trust-Layer/releases/tag/v10.8.0), [software DOI](https://doi.org/10.5281/zenodo.25015276). The frozen manuscript is the scientific specification; its version-specific manuscript DOI must be recorded when confirmed. The software DOI is not the manuscript DOI.

## Reproduce

Python 3.9+ standard library for the engine. Node.js 22 for historical-fixture comparison; Z3 CLI for formal checks.

```sh
python3 -m unittest -v test_appendix_bcd_validation
node scripts/check_original_js_fixtures.cjs
z3 --version
python3 -m unittest -v test_formal_verification
python3 appendix_bcd_validation_engine.py --seed 20261211 --summary-only --json-out validation_report.json
```

The formal test fails rather than silently skipping when Z3 is missing. CI generates the report and retains execution logs; no CI result is claimed before execution.

## Provenance

* `archive/gemini/`: supplied exploratory HTML, Python harnesses, partial regression suite, SMT v3, narrative and JSON. Text exports may have a final newline normalized; the original Python engine and SMT v3 blobs match the uploaded file bytes.
* `fixtures/original_js_safety.json`: original JavaScript D0–D6 baseline safety inputs (no injections); independently check every root, dependency and target against the archived JS with the Node script.
* `appendix_bcd_validation_engine.py`: revised research engine. Its reconstructed plane D0–D6 models are distinct from the original JavaScript fixtures. In particular, the original D6 rotation cut of two is caused by shared mathematical roots, not a two-administrator model.
* D7 is a new modeled topology, not a production design. The hypothetical Layer-1 post-quantum path is not a current Bitcoin consensus capability.
* `verification/phase7_appendix_cd_prospective_v4.smt2`: prospective symbolic model, with guard-driven release and explicit negative controls. The supplied v3 stays archived.

## Evidence and interpretation

The exact solver and bounded checks are conditional on explicit finite input models. A satisfied structural threshold does not establish operational independence, live cryptographic verification, real hardware attestation, production deployment resilience, or Bitcoin Layer-1 post-quantum protection. kappa_deploy remains unknown.

The default report does not transfer temporal, recovery or J3 evidence from unrelated standalone scenarios into an architecture-wide acceptance decision. External evidence and missing architecture-specific inputs are not established. A single false conjunct rejects; unknown required evidence prevents acceptance.

See [limitations and research gates](docs/VALIDATION_SCOPE.md). Treat the PR as a research candidate, not a release or a validated implementation.

**Design Top-Down. Verify Bottom-Up. Iterate Across.**
