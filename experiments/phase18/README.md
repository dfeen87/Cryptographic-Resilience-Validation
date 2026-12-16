# Phase 18 — Comparative Structural–Temporal Simulation and Adversarial Scientific Qualification

**Release candidate:** v1.8.0. **Classification:** Proposed / Modeled; supplementary computational investigation, not formal implementation correspondence or production assurance.

The frozen Phase 17C baseline is v1.7.1, commit `d339002fced187a5980116421450bad8b8cf4e3b`. The manuscript is *Two-Strand Ledger–Wallet Pairing: Contextual Post-Quantum Authorization, Governed Recovery, and Mechanized SMT Qualification Without Bitcoin Consensus Changes*, author-supplied DOI [10.5281/zenodo.25250528](https://doi.org/10.5281/zenodo.25250528). The manuscript DOI does not identify this software candidate.

## Reproduce

From the repository root with Python 3.11+ and Node.js 22:

```sh
sha256sum -c experiments/phase18/SHA256SUMS.txt
python3 experiments/phase18/replay.py
```

The replay stages copies of the historical harnesses in an isolated temporary directory, rewriting their original /mnt/data/ output paths only in the temporary copies. It checks the archived result fields against fresh JavaScript execution, runs the supplied Python verifiers on fresh evidence, and independently regenerates failure counts, percentile summaries and Wilson intervals for all 15 recovery configurations. The replay also checks analytical probabilities and selected known counterexamples. It does not rely on the bundled verifiers' success flags for a claim of specification completeness. The archived sources, results and evidence remain byte-for-byte unchanged.

## Artifacts and scope

- [v2.0 original workbench](archive/v2/workbench_v2.html), [audit](archive/v2/crv_v2_audit_results.json), [evidence](archive/v2/crv_v2_evidence.json).
- [v3.0 original workbench](archive/v3/workbench_v3.html), [audit](archive/v3/crv_v3_audit_results.json), [evidence](archive/v3/crv_v3_evidence.json).
- [Qualification report](QUALIFICATION.md), [provenance](PROVENANCE.json), [integrity manifest](SHA256SUMS.txt).

The HTML files are preserved research specimens, not a deployed UI. In particular, v3.0 contains an embedded closing script-tag parsing defect and is not certified browser-functional. The original harnesses use absolute output paths; use the replay wrapper rather than running them directly. Recorded defects are expected counterexamples, not passed security obligations. The replay is bounded, does not rederive all historical audit metadata (including all tamper experiments), and does not prove correctness of the underlying implementation. The Phase 17C Lean/SMT, Regtest and evidence files are intentionally unchanged. The current candidate needs hosted CI and author approval before a release tag is published.
