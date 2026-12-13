# Phase 16B qualification report

**Author** Don Michael Feeney Jr. · Member of Information Physics Institute  
**Research** Beyond Cryptographic Failure: Mathematical Foundations of Distributed Quantum-Threat Containment  
**Baseline** `0098cac640583221e8a9f63c2fc6cdd520464d07` · [PR #32](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/32)

## Findings

The homogeneous clean-start results minimize the committee size over all integer thresholds, for one mobile slot per decision and $a=b=1$. These results use the two explicitly modeled credential semantics.

| Downtime | Regime 3 revocation | Regime 3 overlap | Regime 4 revocation | Regime 4 overlap |
|---|---:|---:|---:|---:|
| 1 | 12 at $q=3$ | 14 at $q=4$ | 30 at $q=18$ | 32 at $q=19$ |
| 2 | 16 at $q=4$ | 20 at $q=6$ | 48 at $q=28$ | 52 at $q=31$ |
| 3 | 20 at $q=5$ | 26 at $q=8$ | 67 at $q=39$ | 72 at $q=43$ |
| General $d\ge1$ | $4d+8$ at $q=d+2$ | $6d+8$ at $q=2d+2$ | Open for $d\ge4$ | Open for $d\ge4$ |

For $(72,43,3)$, the fixed-width witness has prefix [12, 6, 6, 10, 6, 5] and period [9, 5, 4]. The prefix-sum argument proves continued coverage. The labeled reference independently matches the applicable rank constraints, records installations and selected IDs, and closes after 24 decisions with a nonempty period. The remaining $n=66,q=38,d=3$ revocation case reaches an empty layer at depth nine. The parity split and a time-eight contradiction also exclude it deductively. The independent negative checker regenerated 11,916 legal successors. The table records attaining thresholds. [Proofs](MATHEMATICAL_PROOFS.md) · [72-lane witness](WITNESS_72_43.json) · [Negative layers](EMPTY_LAYER_66_38.json)

The corrected Theorem 13g is kernel-checked for every $N\ge1,k\ge2$ in the deterministic binary detector game with global error budgets. Its statement requires every safe policy to have a full-length admissible play with cost at least the claimed value. The proof charges pending resets, pads by admissible idles and treats the low-capture, silent-threat and intermediate branches separately. The upper policy and the independent unpruned belief recursion agree over 858 finite fixtures. The four 100-decision cases give costs $1,2,3,33$. [Exact Lean type and dependencies](CLAIM_MANIFEST.json) · [Chronological traces](RESULTS.json)

The supplied-plan verifier recomputes every queried prefix and checks it against direct matching. Eleven graph tests retain the actual cutoff vectors. Explicit two-step synthesis uses exact integer prices without a finite infeasibility sentinel, and compact inputs retain binary counts. The positive-price synchronization separation is verified with distinct cutoff quantifiers, action-linked SMT and independent paid-event enumeration. The two-domain 56/66 fixture holds at $q=6$, and the $q=4$ control is infeasible. [Proofs](MATHEMATICAL_PROOFS.md) · [Graph cutoff vectors](GRAPH_CUTOFFS.json) · [Results](RESULTS.json)

## Verification scope

| Evidence | Observed result |
|---|---|
| Proof and implementation | 10,987 smaller-pair entries for the verified finite minima, with theorem exclusions distinct from computed empty layers. Regime 3 all-$d$ lower bounds and attainment are deductive. |
| Maintenance independent references | 270 labeled feasible-word comparisons, 90 pruned/unpruned/exact labeled graph comparisons and explicit warm-start and cutoff controls. |
| Lean | Lean 4.19.0, release commit 6caaee842e94. Fresh successful kernel build and transitive audit for 69 named declarations. Every declaration's actual type and axiom list are archived. |
| Z3 | Z3 4.16.0, seven ordered QF_LIA checks including satisfiable negative controls. Exit status and transcript are validated separately. |
| Regression and mutations | Fourteen tests in optimized Python, including actual broken Lean builds, stale manifests, actual malformed SMT followed by a valid check, reversed loop order, unavailable source and an unmapped claim. |
| Deterministic replay | Two fresh reproductions with hash seeds 1 and 2. All six result and certificate ledgers matched byte for byte. |
| Documentary replay | The two Phase 14 document digests and per-campaign records were checked directly against the local historical bytes. This scope is separate from original-source execution. |

The Lean run contains the full stated 13g model theorem, the canonical quorum equivalences, and auxiliary maintenance and renewal declarations. Full Lean mechanization of the labeled matching/placement representation, startup and continuous bounds, general committee minimality, graph reductions, information and entropy results, and model-to-deployment correspondence remains open. The mathematical and executable evidence for each obligation is identified in the status matrix. The current transfer adapters cover root maps, aligned paths, deadline or supplier obligations and branch accounting. Full reusable-version and authority-alternative refinement and several historical transfer fixtures remain open. [Obligations](OBLIGATION_STATUS.json) · [Theorem registry](THEOREM_STATUS.json)

## Historical evidence

The final historical documents report 199,659 comparisons. The author's later seven-campaign figure of 196,709 is arithmetic-consistent after separating Campaign F's 2,950. The source and execution receipts needed for independent authentication remain unavailable. Campaign F original-source replay and the Campaign A difference of 164 counter increments remain open. The interim Campaign E record's 59 apparent discrepancies and the substitute-helper replay are retained separately. The Phase 16B ghost-edge control reproduces the reported class of defect. Original interim traces remain unavailable. [Historical extract](HISTORICAL_EXTRACT.json) · [Historical replay log](logs/historical_replay.log)

## Reproduction

From the repository root, with Lean 4.19.0 and Z3 4.16.0 on PATH.

```bash
python3 verification/phase16b/audit.py --out /tmp/crv-16b-audit
python3 verification/phase16b/smt.py --out /tmp/crv-16b-audit
PHASE16B_REQUIRE_TOOLS=1 python3 -O -m unittest discover -s experiments/phase16b -p 'test_*.py' -v
PYTHONHASHSEED=1 python3 -O experiments/phase16b/run.py --out /tmp/crv-16b-seed1
PYTHONHASHSEED=2 python3 -O experiments/phase16b/run.py --out /tmp/crv-16b-seed2
diff -qr /tmp/crv-16b-seed1 /tmp/crv-16b-seed2
python3 experiments/phase16b/claim_manifest.py --audit /tmp/crv-16b-audit/lean_declarations.json --check experiments/phase16b/CLAIM_MANIFEST.json
shasum -a 256 -c experiments/phase16b/SHA256SUMS.txt
```

The dedicated workflow pins the tool releases, checks out the implementation and its parent for the receipt, runs all verification suites, enforces byte agreement with the versioned ledgers and uploads logs with their digests. The first hosted attempt stopped while collecting the parent in a shallow checkout. The corrected checkout subsequently ran the full then-current suite. The full qualification at implementation commit `134bcc0` passed on the hosted runner. Its archive digest and complete job transcript are recorded alongside the local logs. [Hosted run](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49083564693) · [Hosted receipt](logs/hosted_49083564693.json) [Workflow](../../.github/workflows/phase16b.yml) · [Logs](logs/) · [Artifact digests](SHA256SUMS.txt)

[Proposed manuscript corrections](MANUSCRIPT_CORRECTIONS.md) are keyed to the frozen manuscript sections. The historical artifacts and Phase 16A audit remain separate records. The work qualifies the stated results and preserves unresolved acceptance criteria for subsequent review.
