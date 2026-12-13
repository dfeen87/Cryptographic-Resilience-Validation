# Mathematical foundations of distributed quantum-threat containment

**Don Michael Feeney Jr. · Member of Information Physics Institute**  
**Phase 11 · [Draft PR 31](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/31) based on [PR 30](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/30) at `34e630cfbe0e3303063d14b783879c3f5d777ffc`**

**Can breaking the classical signatures still leave an adversary unable to authorize an outcome?** Yes, conditionally. Every route to that outcome must still require something the adversary cannot supply within the stated history and resource limits. A single eligible classical-only route at the final verifier defeats that claim, even when all external governance decisions are correct.

The model grants the specified broken signatures from the start. The architecture is public. Captured information persists. Renewal helps only when the accepting authority changes what remains usable. The research gives no mechanism for confusing a quantum computer, no proof that a particular key assumption survives and no assurance about an unexamined deployment.

## Principal results

* [Joint cost and transfer](MATHEMATICS.md). Convert time conflicts among required credentials into persistent-domain obligations. Solve them together with the evidence conflicts. In a nonempty admissible family, every bad singleton must exceed budget for containment. Joint requests are needed to price cumulative exposure.
* [Effective versions and public information](MATHEMATICS.md). Reusing a finite pool of credentials puts a sharp floor on weighted exposure. An exact scheduling example has minimum worst costs 5 with a fixed schedule, 4 with causal public observations and 3 with perfect foresight.
* [Selective renewal](MATHEMATICS.md). With independently replaceable lanes and irreversible retirement, a partition of time gives the exact minimum cost. In one six-decision case the minimum is 16 for selective renewal and 208 for whole-committee renewal, with the same threshold and one spare lane.
* [Correlation audit](INFORMATION.md). In a one-attempt linear information model, one common deletion calculation bounds the error from treating credentials as independent. The request for all remaining tokens attains it. A public parity and one observation can determine two otherwise missing answers.
* [Enforcement boundary](ARCHITECTURE.md). A disconnected Bitcoin Core 30.2 Regtest node included the same ordinarily signed bytes on two alternative branches after a local policy change. The [observations and accounting](EVIDENCE.md) distinguish restored stock, elapsed opportunity and a fee charged once on each active path.

## A matched comparison

One persistent domain, one mobile acquisition per observation, three of four votes and 100 tagged units over seven synthetic hours give these worst cases. The score measures opportunity. It does not measure theft or its probability.

| Effective control at the final boundary | Exposed tagged unit-hours |
|---|---:|
| Static credentials | 600 |
| Changing labels with derivable successors | 600 |
| Independently renewed authority at every decision | 0 |
| One return to an old version | 100 |
| Fresh primary votes with one common recovery administrator | 700 |
| External approval with a direct classical settlement route | 700 |

The final row coexists with zero unauthorized hours at the external gate. The [full table](EVIDENCE.md) includes changes in persistent budget, reversal, common dependencies, losses of additional mathematical assumptions and separate service conditions.

## Review and reproduce

Start with the [prospective plan](PROTOCOL.md), [proofs](MATHEMATICS.md), [prior work and candidate contributions](RELATED_WORK.md) and [remaining assurance obligations](ARCHITECTURE.md). Review the [verification record](EVIDENCE.md), [failed attempts](EXECUTION.md) and [Lean source](../../verification/phase11/Containment.lean). The 11 formal declarations cover selected implications and arithmetic. Independent finite oracles check executable calculations. External replication and priority review remain open.

Run the small tests and the branch reconstruction from the repository root.

```bash
python3 -m unittest discover -s experiments/phase11 -v
python3 experiments/phase11/replay.py
```

The [reproduction guide](EVIDENCE.md) includes the complete campaigns, checksums, live Regtest isolation and proof commands. This branch changes no historical evidence, SDK or released version.

**Design Top-Down. Verify Bottom-Up. Iterate Across.**
