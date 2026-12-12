# Phase 7D scientific findings

**Proposed / Modeled.** Design Top-Down. Verify Bottom-Up. Iterate Across.

1. **The strengthened state invariant survived all seven declared adversary relations.** Durable checkpoint history, release and revocation checks, lineage conservation and exposure accumulation were established for the abstract transition system. A weaker induction premise admitted an invalid pending watermark, showing which preparation facts are needed for the proof.
2. **Authorization safety remained conditional on both boundaries.** A legacy direct path was exposed while the governance cut stayed positive. The model also admitted direct exposure after successful wallet recovery and admitted unauthorized governance execution when a previously undisclosed dependency combined with an independent authority failure.
3. **Static quorum intersections did not transfer to mobile faults or membership changes.** The registered two-request controls were satisfiable with per-operation rather than union fault bounds, a lost voting lock, and disjoint old/new committees. Joint certification and epoch fencing passed only with their explicit premises. Network protocol liveness remains unmodeled.
4. **State sequencing mattered independently of signatures.** Accepting authorization as proof of durable commitment, omitting checkpoint data binding, losing verifier synchronization or switching spending conditions at submission all produced registered counterexamples. The independent settlement journal exhaustively matched the finite lifecycle projection. That result is not proof of the deployed wallet engine.

H01–H06 each remain **NOT ESTABLISHED** at manuscript scope. No mathematical result here establishes native Bitcoin post-quantum verification, real hardware attestations, physical independence, production assurance or independent scientific replication. The earlier [Phase 7B](PHASE7B_MATHEMATICAL_AUDIT.md) and [Phase 7C](PHASE7C_SCIENTIFIC_FINDINGS.md) limitations still apply. Proofs are either explicit inductive, conditional finite, bounded counterexamples and controls, or scoped exhaustive checks as classified in the reports.

## Reproduction and evidence

```sh
python3 -m unittest -v
node scripts/check_original_js_fixtures.cjs
python3 -m experiments.phase7b_run --verify --output-dir reports/phase7b
python3 -m experiments.phase7c_run --verify --output-dir reports/phase7c
python3 -m experiments.phase7d_verify --verify --output-dir reports/phase7d
python3 -m experiments.phase7d_verify --output-dir /tmp/phase7d-replay \
  --spec-commit 06863dfcd836ac83312ca47b10fda58b0ca857db \
  --implementation-commit 2c4b939115c9d96e65086d6893bc99e959f80f8c
```

The [manifest](../reports/phase7d/manifest.json) identifies project-local computational sources and archived baseline manifests, solver and interpreter binaries, environment and run time. Imported code in the symbolic/reference subsystem uses the Python standard library, recorded by interpreter identity and version. OS libraries, external proof checking and byte identity of the standard-library installation are outside the hash scope. The [validation log](../reports/phase7d/validation.log) and [standalone symbolic models](../reports/phase7d/wallet_induction_v1.smt2) support replay. Exact witness identities and timing can vary by solver build. Use the corrected implementation to verify the primary archive and the recorded original implementation to inspect the first failed attempt.
