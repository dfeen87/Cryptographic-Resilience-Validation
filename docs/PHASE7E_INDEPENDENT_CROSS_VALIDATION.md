# Phase 7E independent computational cross-validation

**Proposed / Modeled.**

| Question | Compared formulations | Independence and scope |
| --- | --- | --- |
| Closure and residual cuts | Forward union closure, remove already compromised components and enumerate initiating-root cardinality layers. Independently build each component's initiator set by reverse reachability, then constrain a Boolean SMT hitting formula and budget. | Agreement checks reductions, cycles, indexed bit masks and alternative target composition in the declared OR-incidence model. Neither method can validate omitted components or authorization paths. |
| Witness families | Re-expand entire candidate root sets in a small-case enumerator. Check certified upper witnesses against the original raw incidences and fixed failures. | Phase 7A checks entire minimum-witness families at small scale. Phase 7E's 16-root cases check full families, production witness membership and independently counted family size when counting finishes. SMT emits an upper-bound witness. |
| Adversarial trajectories | Finite dynamic programming versus direct Cartesian trajectories with separate stage scoring and common transition constraints. | J₁, J₂ and J₃ can have different optima and witnesses. Candidate caps bind the independent enumeration, while the dynamic program supplies admissible witnesses for each objective. |
| Asset accounting and Pareto comparison | Recursive feasible assignments versus Cartesian schedules with direct per-output, per-stage accounting and distinct nondominance computation. | Terminal successor, legacy input, four static one-root possibilities, fee budget and realized delays are controlled. Pending value remains unresolved if confirmation is at or beyond the first unevaluated stage. |
| Symbolic transitions | Replay the original 7D standalone queries and finite settlement projection at the respective implementation identities. | Identical emitters and Z3 are a reproducibility check. The independently written finite journal remains a separate projection check. |

The new regression controls exercise empty and zero target families, unreachable targets, cyclic reductions with a fixed failure, a resource-limited feasible bound, separated temporal objectives and finite Pareto agreement. The [manifest](../reports/phase7e/provenance.json) binds the common source dependencies. Computational agreement does not eliminate shared assumptions about the model.
