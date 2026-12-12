# Phase 8F.3 — Independent mathematical reference and metamorphic validation

## Registered protocol

Baseline: merged Phase 8F.2 commit `d702cb4f5a6e4e49d6e188804339c59b392a72a7`. PR #24 SDK 49006267770, formal 49006267768 and Regtest 49006267748 passed. SDK logs show 121 tests per installed distribution and matching Phase 8F.2 file SHA-256 `3e9e4bf7779666e4032b0e353091496e7fd93de39a3946985309a9537c907b90` across four Python environments. Phase 8F.1 file SHA-256 `f0ef4ced613521377cff54b605ce49640a4881d634bf8500ef7a678ae1f1cc7a` also matches. These are previous execution records, not results of this candidate.

## Independent bounded oracle

Construct a second implementation directly from raw valid synthetic contracts. No production solver, Graph, lineage, trajectory or frontier helper is imported by the reference functions. Compute mathematical reachability using Warshall closure; enumerate every subset of up to eight roots for residual cut cardinality. For a prior initiating set F, candidate subset X contributes |X\\F|; evaluate the union's component footprint against every declared target. An empty family has infinite cut. Additional residual roots are not restricted to the scenario's allowed initiating-root subset.

Construct live assets via explicit confirmation events, and derive pending/confirmed accounting separately. Enumerate complete Cartesian-product traces and filter by direct static/persistent/mobile/remediated transition predicates, irreversible mathematical roots, acquisition-rate and explicit allowed states. Limit to 100,000 candidate traces per cell. Compute J1 as the minimum residual composite cut over transition stages, J2 as worst below-threshold dwell, J3 as worst exposed satoshi-hours; optimize each objective separately over the full admissible trace family. Unknown coverage or empty state families yield unknown, not a numerical optimum. Independently score the production witnesses, rather than requiring identical tie-breaking.

Reassess all 640 registered Phase 8F.2 cells, without changing seeds or dropping any trial. For one fixed base/early/mobile cell per trial, perform three metamorphisms: multiply all lineage values by two (J3 doubles), multiply all dwell by three (J2 and J3 triple), and bijectively rename/reorder graph identities (objectives invariant). All transformed cells also receive an independent full-trace comparison. This adds 120 checks; all exact numeric equalities must hold.

## Scenario and frontier references

Re-evaluate 32 cells from the existing two sensitivity studies (18 budget and 14 rotation). Reconstruct terminal goal shortfalls from confirmation events and exact set-family equality. Independently compute 20 scenario frontiers and four robust envelope frontiers via coordinatewise dominance; exclude unknown cells and require complete scenario coverage for robust vectors. Separate edge controls replay seven rotation profiles plus empty and infinite cases (nine). The reference includes restricted initiating roots, acquisition rate zero and assumed remediation.

## Counterexample policy

A disagreement in objective, ledger, witness, terminal goal, frontier or metamorphic relation fails CI. The failing synthetic model and trajectory or complete study, context and discrepant values are emitted to stderr and retained in a dedicated JSON counterexample artifact when a detected mismatch occurs. Do not change seeds or weaken criteria to pass. Unexpected exceptions also fail the run and remain in CI logs. Five regression methods include deliberately corrupted objective and witness negative controls.

The oracle is independently implemented, not independent external scientific replication. Exact agreement supports bounded correctness on evaluated inputs, not a universal proof or operational assurance. No real wallet access, migration execution, solver change, schema change, published tag change or new permissions. All counts above are registered expectations until candidate execution passes.

## Reproduce

Install the development checkout and run `python examples/reference_validation.py`. CI evaluates both installed distributions and compares report bytes across wheel/sdist. The synthetic report records exact counts of enumerated admissible traces; these are not independent statistical observations.
