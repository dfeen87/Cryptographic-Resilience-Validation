# v1.5.0 release integration record

Status: candidate; no merge, tag or release authorized by this record.

- Published v1.4.1: `57cba86b1dd072c5d6d3c71c355c79fdf8ff4e83`.
- PR #30 head: `34e630cfbe0e3303063d14b783879c3f5d777ffc`.
- PR #31 head: `a953491b3b31c53f0120c8fc469bb358d3238e02`.
- PR #32 pre-metadata head: `dddfead8df8530bbd03276ba8f0bdacb49ffcfeb`.
- Qualified Phase 16B implementation: `134bcc006ebc4b8e947fc68ebabd8809cc502a87`; [hosted run 49083564693](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49083564693); [committed report](../experiments/phase16b/FINAL_QUALIFICATION_REPORT.md).
- Paper IV: *Beyond Cryptographic Failure: Mathematical Foundations of Distributed Quantum-Threat Containment*, author-supplied manuscript DOI [10.5281/zenodo.25149424](https://doi.org/10.5281/zenodo.25149424). Public resolution unconfirmed. Not the SDK DOI.
- SDK distribution 1.5.0; all 22 schema contracts 1.0.0. Runtime assessment behavior unchanged; research harness is separate.
- Working Phase 7F index: prior digest `608bed522c3701b98b3d7913fe4668a8ec68002e1c8cd992c2c2e9711586c857`; updated digest `5fc0e53f5201558612bdf20c1c7dcff5d5af98baa2ab65ffbf9340461066c80a`. Only README.md and CITATION.cff entries refreshed. Prior index and provenance remain at the published v1.4.1 commit. Historical Phase 10 integration record remains immutable.
- Phase 16B verification is enabled for the top development branch and main pushes; fresh candidate and integrated main checks are required. Preserve all historical evidence and do not infer production assurance from formal or finite results.
- Integration order: merge PR #32 into #31's branch, then PR #31 into #30's branch, then PR #30 into main, retaining ancestry; alternatively use an explicitly reviewed integration strategy preserving the complete stack. Verify main contains all three PR heads and reports SDK_VERSION 1.5.0, then tag the exact qualified main commit only with author approval.

