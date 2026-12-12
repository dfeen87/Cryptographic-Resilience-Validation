# Phase 7E provenance and limits

**Proposed / Modeled.** Original generations, proofs and negative controls are pinned in the Phase 7A–7D manifests. Phase 7E treats them as inputs.

| Evidence | Identity and scope |
| --- | --- |
| Baseline | 94c78eab6bd2753024fd88c4d6dd7e0aa123a7ab. GitHub file-blob verification over PR paths and inherited README and MIT license. |
| Protocol | The provenance manifest records the exact commit. The scaling entry point enforces the frozen configuration hash. |
| Execution sources | The inventory hashes project-local code, including Phase 7B functions inherited by Phase 7C, model and fixture inputs, newly introduced references and tests. The historical receipt records Git blobs and publication-time SHA-256 values. |
| Environment | Python, Node and Z3 versions, executable hashes and OS architecture are recorded. Seed streams use Python MT19937. Matplotlib is pinned to 3.11.1 for rendering. |
| Environment limits | OS libraries, solver build provenance and plotting transitive wheels are not fully pinned. Wall times and bounded solver outcomes can change with scheduling. The manual CI workflow was not used for the archive and is dispatchable when GitHub exposes it on the default branch. |

The [manifest](../reports/phase7e/provenance.json) covers the new raw datasets, replay comparisons and execution logs. Source identity and executable hashes make the present run auditable. They do not constitute a fully locked cross-platform runtime. The tests give no universal scaling, physical independence, attack probability, consensus or external proof-checker result.

The Phase 7F gate requires a separate Phase 7E evidence commit, no unexplained material replay mismatch, evidence for independent scope, retention of bounded results and successful archive verification.
