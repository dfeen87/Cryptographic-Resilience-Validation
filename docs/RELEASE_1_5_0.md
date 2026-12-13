# v1.5.0 release integration record

Status: candidate; no merge, tag or release authorized by this record.

- Published v1.4.1: `57cba86b1dd072c5d6d3c71c355c79fdf8ff4e83`.
- PR #30 head: `34e630cfbe0e3303063d14b783879c3f5d777ffc`.
- PR #31 head: `a953491b3b31c53f0120c8fc469bb358d3238e02`.
- PR #32 pre-metadata head: `dddfead8df8530bbd03276ba8f0bdacb49ffcfeb`.
- Qualified Phase 16B implementation: `134bcc006ebc4b8e947fc68ebabd8809cc502a87`; [hosted run 49083564693](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49083564693); [committed report](../experiments/phase16b/FINAL_QUALIFICATION_REPORT.md).
- Paper IV: *Beyond Cryptographic Failure: Mathematical Foundations of Distributed Quantum-Threat Containment*, author-supplied manuscript DOI [10.5281/zenodo.25149424](https://doi.org/10.5281/zenodo.25149424). Public resolution unconfirmed. Not the SDK DOI.
- SDK distribution 1.5.0; all 22 schema contracts 1.0.0. Runtime assessment behavior unchanged; research harness is separate.
- Working Phase 7F index: prior digest `608bed522c3701b98b3d7913fe4668a8ec68002e1c8cd992c2c2e9711586c857`; release-metadata digest `5fc0e53f5201558612bdf20c1c7dcff5d5af98baa2ab65ffbf9340461066c80a`; repository-navigation digest `340a4ee6cdc4bd5c1ae512e63dcd761833c7deaf202824971446f10b46fb4238`. This candidate updates the README.md and CITATION.cff entries from the published index. Prior index and provenance remain at the published v1.4.1 commit. Historical Phase 10 integration record remains immutable.
- Phase 16B verification is enabled for the top development branch and main pushes; fresh candidate and integrated main checks are required. Preserve all historical evidence and do not infer production assurance from formal or finite results.
- Integrate PRs #30, #31 and #32 in that order. After each predecessor merges, confirm that the next PR targets `main` and contains the expected remaining changes. Use merge commits to preserve ancestry. On the integrated `main` revision, verify that it contains all three PR heads, reports `SDK_VERSION` 1.5.0 and passes the applicable CI workflows before applying the `v1.5.0` tag.

