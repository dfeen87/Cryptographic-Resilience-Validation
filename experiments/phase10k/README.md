# Phase 10H–10K · Cryptographic resilience across active chain views

Can every audited pair of views agree while total exposure differs? Yes. The [worked example](example.py) gives 3 tagged unit-hours with one shared reporting domain and 2 with pair-scoped domains. It uses the same conserved cohort and exactly the same observed reports. One explanation must hold throughout the history.

Run this from the repository root using Python 3.12 or later.

```bash
python3 experiments/phase10k/example.py
```

## Research guide

| Question | Argument | Implementation |
|---|---|---|
| When does a root map preserve cut order? | [Original 10H proposition](../phase10h/MATHEMATICS.md) and [audit](MATHEMATICS.md#1-what-survives-the-phase-10h-audit) | [10H certificate](../phase10h/correspondence.py) |
| How do splits, merges, exits, fees and reversals affect the score? | [Tagged balances and cut-ordered transport](MATHEMATICS.md#2-phase-10i--stock-attribution-and-reversal) | [Branch ledger](ledger.py) and [transport](transfer.py) |
| Which exposures can coexist under one persistent-domain budget? | [Forward and inverse recurrences](MATHEMATICS.md#3-phase-10j--one-history-one-explanation) | [Adverse frontiers](dynamics.py) and [joint requirements](obligations.py) |
| Which local tests suffice, and by how much can a model miss exposure? | [Proofs, sharp examples and impossibility result](MATHEMATICS.md#4-phase-10k--from-missing-histories-to-a-sharp-audit) | [Exact certificates](transfer.py) and [selected Lean statements](../../verification/phase10k/Transfer.lean) |

See the [comparison with prior work](RELATED_WORK.md), [verification plan](PROTOCOL.md), [evidence and open obligations](EVIDENCE.md) and [independent small-instance references](reference.py). This is a finite research model. No deployment qualification, SDK change or release is implied.
