# Phase 7C scientific findings and limitations

**Proposed / Modeled.** Design Top-Down. Verify Bottom-Up. Iterate Across.

1. **Shared dependency concentration often reduced resilience.** At full radius, infrastructure additions created 50 new singleton cases among 96 graphs. Incremental weakening is valid for fixed-outcome pure additions. A replacement can also remove an existing failure path. The 25% replacement cell illustrates why the monotonicity argument cannot be transferred to replacement.
2. **Settlement can mask governance hardening.** The composite minimum remained tied in all exposed single-family classical cases. In the two-component classical controls, one-root gains were possible. The five-way interaction depended on modeled settlement and authority composition. These synthetic cases provide no claim about consensus rules or physical independence.
3. **Mobility had a substantial but nonuniversal exposure effect.** Threshold duration tied in 15 schedules and increased in 17. Asset-weighted exposure rose in 30. Optimizers could be disjoint under static or restricted trajectories. They need not disagree under unrestricted mobility. All full-static J₁ comparisons preserved the mathematical identity within nested admissibility. The results leave the existing dwell-time qualification to C.3(iii) intact.
4. **Exposure and confirmed completion can rank plans differently.** A lower J₃ sometimes left more unresolved value. Completion time, the full remaining-value ledger, and Pareto comparisons belong alongside J₃. The offline result bounds an oracle with future delays and fixed settlement rules.

H01–H06 each remain **NOT ESTABLISHED** at manuscript scope. Phase 7C supplies neither the live quorum/attestation/parser evidence nor actual D5/D6 Bitcoin-chain settlement measurements. No new inconsistency in the underlying mathematical identities was established. Historical positive, negative, bounded and unresolved evidence remains in the Phase 7A and Phase 7B records.

## Reproduction

```sh
python3 -m unittest -v
node scripts/check_original_js_fixtures.cjs
python3 -m experiments.phase7b_run --verify --output-dir reports/phase7b
python3 -m experiments.phase7c_run --verify --output-dir reports/phase7c
python3 -m experiments.phase7c_run --output-dir /tmp/phase7c-replay \
  --protocol-commit 61514f1abb79ed35b545b034446ad3a15f728d0f \
  --implementation-commit 97ee80afda65ef6049a2738f8a496579d93bb05c
python3 -m experiments.phase7c_figures /tmp/phase7c-replay
```

The runner records the protocol and source hashes, seed keys, versions, and runtime. Regenerating the model can change recorded wall times and compressed hashes. Verify the immutable published dataset before comparing estimates. Figural rendering uses Matplotlib 3.11.1. The figures use ordinary seed-cluster 95% intervals. Registered contrast decisions use the familywise intervals in the [robustness report](PHASE7C_STATISTICAL_ROBUSTNESS.md).

No archived AILEE Trust Layer v10.8.0 Observed evidence or manuscript content was edited. Full deployment, protocol liveness, transaction-valid reorganization handling, identity binding and independent refinement remain untested.
