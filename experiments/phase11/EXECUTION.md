# Phase 11 · Retained verification events

The local environment rejected the loopback bind needed for the disposable Regtest harness before launching a test node. Live observations come from the isolated GitHub jobs. On `642379855a30c3eb20a58edf373c12f19e5dfc77` the [first Regtest job](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49047802004/job/150869337153) passed. The archival network job was skipped.

## First combined verification

At `1b2b0243540e846e9437c72207acff8fa5455e0f`, [Lean job 150872025699](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49048621347/job/150872025699) compiled the ten declarations and printed their axiom dependencies. The subsequent Python source audit correctly stopped the workflow under its literal token rule. The English verb “admit” occurred in a documentation comment on line 58. The rule scans comments as well as executable text. No proof used that tactic. Replaying the printed dependency lines through the same audit reproduced the rejection.

The correction replaces that verb with “serve” in the comment. Keep all declared theorem types, proof terms, audit rules and acceptance criteria unchanged. Reappraisal of the same printed lines passes after this edit. The [first numerical workflow](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49048621296) passed independently. Require a fresh hosted Lean job before reporting formal acceptance.

## Subsequent runs

The [fresh proof job](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49048732553/job/150872366551) at `0db57449a7e2d2dd5cbff430572fd2228c5326b8` accepted the ten unchanged proofs after the comment edit. The later [rank-bound job](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49049464742/job/150874753659) added the eleventh declaration and passed the expanded register.

At `eca684090c9031761399260f3d760253b36fdc67`, [attempt one](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49049464761/job/150874753642) timed out waiting for an RPC response during the existing Phase 8C `generatetoaddress` call for 102 blocks. The Phase 11 probe had not yet run. The cause of the timing variation is unresolved. [Attempt two](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49049464761/job/150875079756) on the same integration commit passed the entire disconnected job and reproduced the original Phase 11 aggregate. No change to the timeout, isolation checks or historical scripts was made. The independent subsequent [live run](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49050013420/job/150876583369) also matched.
