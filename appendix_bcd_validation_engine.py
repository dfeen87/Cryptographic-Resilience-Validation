#!/usr/bin/env python3
"""
Manuscript-Driven Computational Validation Engine for Appendices B, C, and D
of "Cryptographic Failure Resilience and Minimum Trust-Domain Cut Analysis for
Post-Quantum Hybrid Bitcoin Wallet Governance" (Version 5).

Authoritative Specification: Version 5 Manuscript (Appendices B, C, and D).
Dependencies: Python 3.9+ standard library only (zero external dependencies).
Classification: Modeled / Prospective Computational Validation.
  - Does NOT modify or replace v10.8.0 Observed repository artifacts.
  - Does NOT establish physical independence, real HSM attestation, production
    deployment resilience (kappa_deploy remains unknown), or Bitcoin Layer-1
    post-quantum consensus security.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
import pathlib
import platform
import random
import sys
from dataclasses import dataclass, field, replace
from enum import Enum
from typing import Any, Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple

# =============================================================================
# Constants & Canonical Enumerations
# =============================================================================

STRATA: Tuple[str, ...] = ("math", "prim", "impl", "infra", "auth")
AUTH_PATHS: Tuple[str, ...] = (
    "spend",
    "rotate",
    "recover",
    "migrate",
    "emergency",
    "L1",
)
BTC_MAX_SUPPLY_SATS: int = 2_100_000_000_000_000  # 21M * 1e8 < 2^53 - 1
IEEE754_MAX_SAFE_INT: int = (1 << 53) - 1
DEFAULT_RANDOM_SEED: int = 20261211


class Verdict(str, Enum):
    SATISFIED = "SATISFIED"
    VIOLATED = "VIOLATED"
    UNKNOWN_OR_NOT_ESTABLISHED = "UNKNOWN_OR_NOT_ESTABLISHED"


class EnvelopeVerdict(str, Enum):
    ACCEPTED_MODELED_ONLY = "ACCEPTED_MODELED_ONLY"
    REJECTED = "REJECTED"
    NOT_ESTABLISHED = "NOT_ESTABLISHED"


def kleene_and(verdicts: Iterable[Verdict]) -> Verdict:
    """Strong Kleene three-valued conjunction: any VIOLATED -> VIOLATED."""
    vals = list(verdicts)
    if any(v == Verdict.VIOLATED for v in vals):
        return Verdict.VIOLATED
    if any(v == Verdict.UNKNOWN_OR_NOT_ESTABLISHED for v in vals):
        return Verdict.UNKNOWN_OR_NOT_ESTABLISHED
    return Verdict.SATISFIED


# =============================================================================
# Manuscript-to-Code Traceability Matrix (Version 5)
# =============================================================================

TRACEABILITY_MATRIX: List[Dict[str, Any]] = [
    {
        "code_symbol": "HypergraphSpec.{closure,blast_radius,is_compromised}",
        "manuscript_ref": "Def. 1, Eqs. (2)-(3); Sec. B.1, Eqs. (B.1)-(B.3)",
        "pages_v5": "4, 37",
        "assumptions": "Static monotone OR-of-roots propagation; unary reduction edges on R_math; unit-cost initiating roots.",
        "implementation_delta": "Unary reflexive-transitive closure supports cycles per Sec. B.1; hyper-edge reductions {a,b}->c are not modeled.",
    },
    {
        "code_symbol": "solve_min_cut_id_mhs & solve_min_cut_bnb_dual",
        "manuscript_ref": "Def. 1, Eq. (3); Def. B.1, Eqs. (B.4)-(B.5); Props. B.1-B.2",
        "pages_v5": "4, 38",
        "assumptions": "Finite root inventory R; monotone structure function psi_S; exact enumeration of all minimum-cardinality witnesses.",
        "implementation_delta": "Two independently formulated exact solvers (forward iterative-deepening vs. dual hitting-set branch-and-bound with subsumption, unit propagation, and disjoint-packing lower bounds) cross-checked on every query.",
    },
    {
        "code_symbol": "evaluate_architecture_cuts (stratum vectors)",
        "manuscript_ref": "Sec. C.3.1, Eqs. (C.8)-(C.9)",
        "pages_v5": "49",
        "assumptions": "Typed stratum partition Eq. (B.1); unweighted per-stratum initiating root counts.",
        "implementation_delta": "Exact per-stratum cuts; no uncalibrated cross-stratum cost weights.",
    },
    {
        "code_symbol": "evaluate_open_world_uncertainty",
        "manuscript_ref": "Sec. C.3.2, Eqs. (C.10)-(C.10a)",
        "pages_v5": "49-50",
        "assumptions": "Permissible completion family A(C_unk) adding at most one root d_unk with trivial closure and Phi(d_unk) <= C_unk.",
        "implementation_delta": "Computes complete augmented minimum cut kappa_under(F; C_unk) over R^+ = R U {d_unk}, preserving counterexamples where Eq. (C.10a) holds yet kappa_under = 2 < 3.",
    },
    {
        "code_symbol": "ArchitectureTopology.availability_hypergraph",
        "manuscript_ref": "Sec. B.3, Eq. (B.6), Prop. B.3; Sec. C.1 (P_rem, d_Wb); Sec. C.3.4 (d_canon)",
        "pages_v5": "39, 44, 51",
        "assumptions": "Explicit unavailability targets M_unavail; separate outage, Byzantine-payload, and canonicalization roots.",
        "implementation_delta": "Exact dual-solver availability cuts; distinguishes watermark estimator correctness from end-to-end protocol liveness (p. 46-47).",
    },
    {
        "code_symbol": "run_exhaustive_byzantine_checkpoint_audit",
        "manuscript_ref": "Sec. C.1, Props. C.1-C.2, Def. C.1, Eqs. (C.1)-(C.3), Tables C1a-C1b, A1-A8",
        "pages_v5": "45-47",
        "assumptions": "A1-A8; idealized cryptographic commit-certificate verification (IDEALIZED_CRYPTO_ABSTRACTION).",
        "implementation_delta": "Exhaustive bounded enumeration of (N,f,q_W,q_R), fault placements and write/read quorums, representative Table C1b controls, and explicit assumption-violation negative controls (A1, A2, A6, A7). Cryptographic signatures are abstracted.",
    },
    {
        "code_symbol": "ContainmentStateMachine",
        "manuscript_ref": "Eq. (1); Eqs. (B.7)-(B.8); Sec. C.3.3, Eqs. (C.11)-(C.11c); Plane 2, Eqs. (D.5)-(D.6)",
        "pages_v5": "2, 40, 50-51, 59",
        "assumptions": "Discrete transition steps; explicit epoch, revocation, continuity, and live hypergraph kappa_S^gov(F_act) >= k_min evaluation.",
        "implementation_delta": "Executable transition system verified on nominal, interrupted, restart, rollback (t < t_CP rejected), downgrade, and Layer-1 bypass traces. Not a mechanized SMT/program refinement proof.",
    },
    {
        "code_symbol": "StageUTXO & solve_exact_adaptive_migration",
        "manuscript_ref": "Prop. B.4-B.5, Eqs. (B.9)-(B.10), Table B1; Def. C.2, Eqs. (C.4)-(C.7b), Prop. C.3, Cor. C.3a, Ex. C.1; Sec. D.5, Eqs. (D.13)-(D.14)",
        "pages_v5": "40-42, 48-49, 62",
        "assumptions": "Stage-specific state-augmented hypergraphs sigma_hat_t; integer satoshis; mathematical irreversibility Eq. (C.4); remediable operational strata.",
        "implementation_delta": "Exact DP over admissible adaptive failure trajectories exporting optimal witness trajectories F*, cross-checked against brute-force enumeration on bounded instances. Distinguishes authorized vs. confirmed UTXO migration.",
    },
    {
        "code_symbol": "build_historical_d0_d6_and_d7, evaluate_architecture_cuts",
        "manuscript_ref": "Sec. D.1, Def. D.1, Thm. D.1, Eqs. (D.1)-(D.3), Table D1; Sec. D.2-D.3, Eqs. (D.4)-(D.11), Table D2; Sec. D.6, Table D4",
        "pages_v5": "57-63",
        "assumptions": "Exhaustive modeled path set P; explicit plane independence hypotheses D-H1..D-H5.",
        "implementation_delta": "Separates reconstructed D0-D6 plane models from original JS fixtures, exported separately. D7 is a revised modeled topology.",
    },
    {
        "code_symbol": "evaluate_eq_D12_envelope",
        "manuscript_ref": "Sec. D.4, Eq. (D.12); Sec. D.7",
        "pages_v5": "62-63",
        "assumptions": "All 8 predicates evaluated from computed mathematical/evidentiary inputs under strong Kleene conjunction.",
        "implementation_delta": "Returns NOT_ESTABLISHED whenever external operational evidence (RATS attestation, inventory audit, external review) is absent; never outputs unconditional operational acceptance.",
    },
    {
        "code_symbol": "evaluate_null_hypotheses",
        "manuscript_ref": "Sec. D.6 (H01-H06)",
        "pages_v5": "63",
        "assumptions": "Deterministic criteria for exact cuts (H01, H03, H05); stochastic/multi-runtime requirements flagged explicitly.",
        "implementation_delta": "Preserves negative results (H01 not falsified on kappa_total for D0->D1 alone); H04 marked NOT_ESTABLISHED (requires live Python/Rust/Node.js parsers).",
    },
]


# =============================================================================
# 1. Hypergraph Core & Two Independently Formulated Exact Cut Solvers
# =============================================================================

@dataclass(frozen=True)
class HypergraphSpec:
    """Explicit dependency hypergraph H = (C, E) with typed strata and reductions."""

    name: str
    root_strata: Dict[str, str]
    component_deps: Dict[str, FrozenSet[str]]
    targets: Tuple[FrozenSet[str], ...]
    reductions: Dict[str, FrozenSet[str]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.root_strata:
            raise ValueError(f"Hypergraph '{self.name}': root_strata must be non-empty.")
        for r, s in self.root_strata.items():
            if s not in STRATA:
                raise ValueError(f"Hypergraph '{self.name}': invalid stratum '{s}' for root '{r}'.")
        for c, deps in self.component_deps.items():
            if not deps:
                raise ValueError(f"Hypergraph '{self.name}': component '{c}' has empty dependency set S(c).")
            unknown = set(deps) - set(self.root_strata.keys())
            if unknown:
                raise ValueError(f"Hypergraph '{self.name}': component '{c}' references unknown roots {sorted(unknown)}.")
        for idx, m in enumerate(self.targets):
            if not m:
                raise ValueError(f"Hypergraph '{self.name}': target #{idx} is empty.")
            unknown_c = set(m) - set(self.component_deps.keys())
            if unknown_c:
                raise ValueError(f"Hypergraph '{self.name}': target #{idx} references unknown components {sorted(unknown_c)}.")
        for src, dsts in self.reductions.items():
            if src not in self.root_strata:
                raise ValueError(f"Hypergraph '{self.name}': reduction source '{src}' not in root_strata.")
            if self.root_strata[src] != "math":
                raise ValueError(f"Hypergraph '{self.name}': reduction source '{src}' must lie in R_math (Sec. B.1).")
            for dst in dsts:
                if dst not in self.root_strata or self.root_strata[dst] != "math":
                    raise ValueError(f"Hypergraph '{self.name}': reduction target '{dst}' must lie in R_math (Sec. B.1).")

    def closure(self, roots: Iterable[str]) -> FrozenSet[str]:
        """Reflexive-transitive closure cl(D) under reduction relation -> on R_math (Sec. B.1)."""
        closed: Set[str] = set()
        stack: List[str] = []
        for r in roots:
            if r not in self.root_strata:
                raise ValueError(f"Unknown root '{r}' in closure query for '{self.name}'.")
            if r not in closed:
                closed.add(r)
                stack.append(r)
        while stack:
            cur = stack.pop()
            for nxt in self.reductions.get(cur, ()):
                if nxt not in closed:
                    closed.add(nxt)
                    stack.append(nxt)
        return frozenset(closed)

    def blast_radius(self, roots: Iterable[str]) -> FrozenSet[str]:
        """Union_{d in cl(D)} Phi(d) (Eqs. (2), (B.2))."""
        cl = self.closure(roots)
        return frozenset(c for c, deps in self.component_deps.items() if deps & cl)

    def is_compromised(self, roots: Iterable[str]) -> bool:
        """psi_S(D) = 1 iff exists M in M_bad with M <= blast_radius(D) (Eq. (B.2))."""
        hit = self.blast_radius(roots)
        return any(m <= hit for m in self.targets)

    def to_raw_dict(self) -> Dict[str, Any]:
        """Export complete mathematical inputs for independent external reconstruction."""
        return {
            "name": self.name,
            "root_strata": dict(sorted(self.root_strata.items())),
            "component_deps": {c: sorted(d) for c, d in sorted(self.component_deps.items())},
            "targets": [sorted(m) for m in self.targets],
            "reductions": {k: sorted(v) for k, v in sorted(self.reductions.items())},
        }


@dataclass(frozen=True)
class ExactCutResult:
    kappa: Optional[int]  # None represents +infinity (empty/unhittable clutter)
    witnesses: Tuple[Tuple[str, ...], ...]
    solver_name: str
    cross_validated: bool = False


def _cut_universe(
    spec: HypergraphSpec, assumed_failed: FrozenSet[str], allowed_roots: Optional[FrozenSet[str]]
) -> Set[str]:
    roots = set(spec.root_strata)
    unknown = (assumed_failed | (allowed_roots or frozenset())) - roots
    if unknown:
        raise ValueError(f"Unknown cut-query roots for '{spec.name}': {sorted(unknown)}")
    return (roots if allowed_roots is None else set(allowed_roots)) - assumed_failed


def solve_min_cut_id_mhs(
    spec: HypergraphSpec,
    assumed_failed: FrozenSet[str] = frozenset(),
    allowed_roots: Optional[FrozenSet[str]] = None,
) -> ExactCutResult:
    r"""
    Solver A: Forward iterative-deepening combination enumeration over initiating roots.
    Directly evaluates Eq. (B.4): min { |D'| : D' <= (allowed \ F), psi_S(F U D') = 1 }.
    """
    avail = sorted(_cut_universe(spec, assumed_failed, allowed_roots))
    if not spec.targets:
        return ExactCutResult(None, tuple(), "SolverA_ID_Combination")

    b_f = spec.blast_radius(assumed_failed)
    if any(m <= b_f for m in spec.targets):
        return ExactCutResult(0, (tuple(),), "SolverA_ID_Combination")

    # Precompute single-root blast radii (valid because binary transitive closure distributes over union)
    single_hits: Dict[str, FrozenSet[str]] = {r: spec.blast_radius((r,)) for r in avail}
    remaining_targets: Tuple[FrozenSet[str], ...] = tuple(m - b_f for m in spec.targets)
    relevant_comps: Set[str] = set().union(*remaining_targets)
    candidates = [r for r in avail if single_hits[r] & relevant_comps]

    for k in range(1, len(candidates) + 1):
        found: List[Tuple[str, ...]] = []
        for comb in itertools.combinations(candidates, k):
            covered: Set[str] = set()
            for r in comb:
                covered.update(single_hits[r])
            if any(rem <= covered for rem in remaining_targets):
                found.append(comb)
        if found:
            return ExactCutResult(k, tuple(sorted(found)), "SolverA_ID_Combination")

    return ExactCutResult(None, tuple(), "SolverA_ID_Combination")


def _bnb_hitting_set_single_target(
    comp_hit_sets: List[FrozenSet[str]],
    global_best_k: int,
) -> Tuple[Optional[int], Set[Tuple[str, ...]]]:
    r"""
    Exact recursive Branch-and-Bound Minimum Hitting Set for one target family {H(c) : c in M\B(F)}.
    Uses subsumption reduction, unit propagation, disjoint-set packing lower bound, and
    disjoint include/exclude branching to enumerate ALL minimum-cardinality hitting sets.
    """
    best_k = global_best_k
    best_solutions: Set[Tuple[str, ...]] = set()

    def simplify(sets_in: List[FrozenSet[str]]) -> Optional[List[FrozenSet[str]]]:
        uniq = list(set(sets_in))
        if any(len(s) == 0 for s in uniq):
            return None
        uniq.sort(key=len)
        minimal: List[FrozenSet[str]] = []
        for s in uniq:
            if not any(m <= s for m in minimal):
                minimal.append(s)
        return minimal

    def packing_lower_bound(sets_in: List[FrozenSet[str]]) -> int:
        used: Set[str] = set()
        count = 0
        for s in sets_in:  # already sorted by increasing cardinality
            if not (s & used):
                used.update(s)
                count += 1
        return count

    def recurse(remaining: List[FrozenSet[str]], chosen: FrozenSet[str]) -> None:
        nonlocal best_k, best_solutions

        # Unit propagation (deterministic, preserves all minimal hitting sets)
        cur_rem = remaining
        cur_chosen = set(chosen)
        while True:
            sim = simplify(cur_rem)
            if sim is None:
                return
            cur_rem = sim
            if not cur_rem:
                k_now = len(cur_chosen)
                sol = tuple(sorted(cur_chosen))
                if k_now < best_k:
                    best_k = k_now
                    best_solutions = {sol}
                elif k_now == best_k:
                    best_solutions.add(sol)
                return
            if len(cur_chosen) > best_k:
                return
            units = [next(iter(s)) for s in cur_rem if len(s) == 1]
            if not units:
                break
            forced = set(units)
            cur_chosen.update(forced)
            if len(cur_chosen) > best_k:
                return
            cur_rem = [s for s in cur_rem if not (s & forced)]

        # Disjoint packing lower bound
        lb = packing_lower_bound(cur_rem)
        if len(cur_chosen) + lb > best_k:
            return

        # Choose branching root from smallest set with highest frequency across remaining sets
        smallest = cur_rem[0]
        freq: Dict[str, int] = {r: sum(1 for s in cur_rem if r in s) for r in smallest}
        pivot = sorted(smallest, key=lambda r: (-freq[r], r))[0]

        # Branch 1: Include pivot
        if len(cur_chosen) + 1 <= best_k:
            next_rem_inc = [s for s in cur_rem if pivot not in s]
            recurse(next_rem_inc, frozenset(cur_chosen | {pivot}))

        # Branch 2: Exclude pivot
        next_rem_exc = [s - {pivot} for s in cur_rem]
        if all(len(s) > 0 for s in next_rem_exc):
            recurse(next_rem_exc, frozenset(cur_chosen))

    recurse(comp_hit_sets, frozenset())
    if not best_solutions:
        return None, set()
    return best_k, best_solutions


def solve_min_cut_bnb_dual(
    spec: HypergraphSpec,
    assumed_failed: FrozenSet[str] = frozenset(),
    allowed_roots: Optional[FrozenSet[str]] = None,
) -> ExactCutResult:
    r"""
    Solver B: Dual Minimum Hitting Set Branch-and-Bound solver (Sec. 2 dual form).
    Computes H(c) = {r in (allowed \ F) : cl({r}) n S(c) != empty} for each c in M \ B(F),
    solves exact MHS per target M, and takes the minimum across M in M_bad.
    """
    avail = sorted(_cut_universe(spec, assumed_failed, allowed_roots))
    if not spec.targets:
        return ExactCutResult(None, tuple(), "SolverB_Dual_BnB_MHS")

    b_f = spec.blast_radius(assumed_failed)
    if any(m <= b_f for m in spec.targets):
        return ExactCutResult(0, (tuple(),), "SolverB_Dual_BnB_MHS")

    # Build dual incidence: for each component c, roots in avail whose closure hits S(c)
    root_closures: Dict[str, FrozenSet[str]] = {r: spec.closure((r,)) for r in avail}
    comp_hitters: Dict[str, FrozenSet[str]] = {}
    for c, deps in spec.component_deps.items():
        comp_hitters[c] = frozenset(r for r in avail if root_closures[r] & deps)

    global_best_k = len(avail) + 1
    global_witnesses: Set[Tuple[str, ...]] = set()
    found_any = False

    # Process smaller remaining targets first to tighten upper bound quickly
    ordered_targets = sorted((m - b_f for m in spec.targets), key=len)
    for rem in ordered_targets:
        hit_family = [comp_hitters[c] for c in rem]
        if any(len(h) == 0 for h in hit_family):
            continue
        k_t, sols_t = _bnb_hitting_set_single_target(hit_family, global_best_k)
        if k_t is None:
            continue
        found_any = True
        if k_t < global_best_k:
            global_best_k = k_t
            global_witnesses = set(sols_t)
        elif k_t == global_best_k:
            global_witnesses.update(sols_t)

    if not found_any:
        return ExactCutResult(None, tuple(), "SolverB_Dual_BnB_MHS")
    return ExactCutResult(global_best_k, tuple(sorted(global_witnesses)), "SolverB_Dual_BnB_MHS")


def solve_min_cut_verified(
    spec: HypergraphSpec,
    assumed_failed: FrozenSet[str] = frozenset(),
    allowed_roots: Optional[FrozenSet[str]] = None,
) -> ExactCutResult:
    """Run BOTH independent solvers and assert exact agreement on kappa and all witnesses."""
    res_a = solve_min_cut_id_mhs(spec, assumed_failed, allowed_roots)
    res_b = solve_min_cut_bnb_dual(spec, assumed_failed, allowed_roots)
    if res_a.kappa != res_b.kappa or res_a.witnesses != res_b.witnesses:
        raise RuntimeError(
            f"SOLVER DISCREPANCY on '{spec.name}' (F={sorted(assumed_failed)}): "
            f"SolverA=({res_a.kappa}, {res_a.witnesses}) vs SolverB=({res_b.kappa}, {res_b.witnesses})"
        )
    return ExactCutResult(
        kappa=res_a.kappa,
        witnesses=res_a.witnesses,
        solver_name="CrossValidated(SolverA_ID_Combination == SolverB_Dual_BnB_MHS)",
        cross_validated=True,
    )


def run_randomized_solver_cross_validation(
    num_trials: int = 50,
    seed: int = DEFAULT_RANDOM_SEED,
) -> Dict[str, Any]:
    """Cross-validate Solver A vs Solver B on deterministic seeded randomized hypergraphs."""
    rng = random.Random(seed)
    agreements = 0
    raw_queries = []
    discrepancies: List[Dict[str, Any]] = []
    tested_cases = 0

    for trial in range(num_trials):
        n_roots = rng.randint(6, 11)
        n_comps = rng.randint(4, 8)
        n_targets = rng.randint(2, 5)

        root_strata = {f"r{i}": STRATA[i % len(STRATA)] for i in range(n_roots)}
        math_roots = [r for r, s in root_strata.items() if s == "math"]

        # Random (possibly cyclic) reductions on R_math
        reductions: Dict[str, FrozenSet[str]] = {}
        for mr in math_roots:
            others = [x for x in math_roots if x != mr]
            if others and rng.random() < 0.45:
                k_edges = rng.randint(1, min(2, len(others)))
                reductions[mr] = frozenset(rng.sample(others, k_edges))

        root_list = list(root_strata.keys())
        comp_deps: Dict[str, FrozenSet[str]] = {}
        for j in range(n_comps):
            deg = rng.randint(1, min(4, n_roots))
            comp_deps[f"c{j}"] = frozenset(rng.sample(root_list, deg))

        comp_list = list(comp_deps.keys())
        targets_set: Set[FrozenSet[str]] = set()
        for _ in range(n_targets):
            tsize = rng.randint(1, min(4, n_comps))
            targets_set.add(frozenset(rng.sample(comp_list, tsize)))
        targets = tuple(sorted(targets_set, key=lambda s: (len(s), sorted(s))))

        spec = HypergraphSpec(
            name=f"rand_hg_{trial:02d}",
            root_strata=root_strata,
            component_deps=comp_deps,
            targets=targets,
            reductions=reductions,
        )

        # Query 1: baseline F = empty; Query 2: random |F| = 1; Query 3: random stratum restriction
        f1 = frozenset({rng.choice(root_list)})
        stratum_choice = rng.choice(STRATA)
        s_roots = frozenset(r for r, st in root_strata.items() if st == stratum_choice)

        for label, f_set, a_roots in (
            ("baseline", frozenset(), None),
            ("cond_F1", f1, None),
            (f"stratum_{stratum_choice}", frozenset(), s_roots),
        ):
            tested_cases += 1
            raw_queries.append({"trial": trial, "query": label, "spec": spec.to_raw_dict(), "F": sorted(f_set), "allowed_roots": None if a_roots is None else sorted(a_roots)})
            ra = solve_min_cut_id_mhs(spec, f_set, a_roots)
            rb = solve_min_cut_bnb_dual(spec, f_set, a_roots)
            if ra.kappa == rb.kappa and ra.witnesses == rb.witnesses:
                agreements += 1
            else:
                discrepancies.append(
                    {
                        "trial": trial,
                        "query": label,
                        "spec": spec.to_raw_dict(),
                        "F": sorted(f_set),
                        "solver_a": {"kappa": ra.kappa, "witnesses": [list(w) for w in ra.witnesses]},
                        "solver_b": {"kappa": rb.kappa, "witnesses": [list(w) for w in rb.witnesses]},
                    }
                )

    return {
        "seed": seed,
        "num_hypergraphs": num_trials,
        "total_queries_cross_checked": tested_cases,
        "exact_agreements": agreements,
        "raw_queries": raw_queries,
        "discrepancies": discrepancies,
    }


# =============================================================================
# 2. Multi-Path Architecture Model, Historical D0-D6, Revised D7 & Ablations
# =============================================================================

@dataclass(frozen=True)
class ArchitectureTopology:
    """Multi-path safety + explicit availability model for a candidate architecture."""

    config_id: str
    provenance: str
    description: str
    root_strata: Dict[str, str]
    component_deps: Dict[str, FrozenSet[str]]
    path_targets: Dict[str, Tuple[FrozenSet[str], ...]]
    availability_targets: Dict[str, Tuple[FrozenSet[str], ...]]  # path -> unavailability targets M_unavail
    quorum_params: Dict[str, int]  # N, f, q_W, q_R
    hsm_specs: Tuple[Dict[str, Any], ...]
    reductions: Dict[str, FrozenSet[str]] = field(default_factory=dict)
    outage_component_deps: Optional[Dict[str, FrozenSet[str]]] = None

    def path_hypergraph(self, path: str) -> HypergraphSpec:
        return HypergraphSpec(
            name=f"{self.config_id}::path_{path}",
            root_strata=self.root_strata,
            component_deps=self.component_deps,
            targets=self.path_targets[path],
            reductions=self.reductions,
        )

    def unified_hypergraph(self, paths: Sequence[str] = AUTH_PATHS) -> HypergraphSpec:
        all_targets: List[FrozenSet[str]] = []
        seen: Set[FrozenSet[str]] = set()
        for p in paths:
            for t in self.path_targets[p]:
                if t not in seen:
                    seen.add(t)
                    all_targets.append(t)
        return HypergraphSpec(
            name=f"{self.config_id}::unified",
            root_strata=self.root_strata,
            component_deps=self.component_deps,
            targets=tuple(all_targets),
            reductions=self.reductions,
        )

    def availability_hypergraph(self, path_key: str) -> HypergraphSpec:
        return HypergraphSpec(
            name=f"{self.config_id}::avail_{path_key}",
            root_strata=self.root_strata,
            component_deps=self.component_deps if self.outage_component_deps is None else self.outage_component_deps,
            targets=self.availability_targets[path_key],
            reductions={},  # outage propagation does not use cryptanalytic reductions
        )

    def to_raw_dict(self) -> Dict[str, Any]:
        return {
            "config_id": self.config_id,
            "provenance": self.provenance,
            "description": self.description,
            "root_strata": dict(sorted(self.root_strata.items())),
            "component_deps": {c: sorted(d) for c, d in sorted(self.component_deps.items())},
            "path_targets": {p: [sorted(t) for t in ts] for p, ts in sorted(self.path_targets.items())},
            "availability_targets": {p: [sorted(t) for t in ts] for p, ts in sorted(self.availability_targets.items())},
            "outage_component_deps": None if self.outage_component_deps is None else {
                c: sorted(roots) for c, roots in sorted(self.outage_component_deps.items())
            },
            "quorum_params": dict(self.quorum_params),
            "hsm_specs": list(self.hsm_specs),
            "reductions": {k: sorted(v) for k, v in sorted(self.reductions.items())},
        }


def evaluate_architecture_cuts(
    arch: ArchitectureTopology,
    assumed_failed: FrozenSet[str] = frozenset(),
) -> Dict[str, Any]:
    """Compute exact per-path cuts, Theorem D.1 total cut, stratum vector, and availability cuts."""
    per_path: Dict[str, Dict[str, Any]] = {}
    for p in AUTH_PATHS:
        res = solve_min_cut_verified(arch.path_hypergraph(p), assumed_failed)
        per_path[p] = {
            "kappa": res.kappa,
            "witnesses": [list(w) for w in res.witnesses],
        }

    # Verify Theorem D.1(i): unified disjunction equals min over paths
    uni_res = solve_min_cut_verified(arch.unified_hypergraph(AUTH_PATHS), assumed_failed)
    finite_paths = [per_path[p]["kappa"] for p in AUTH_PATHS if per_path[p]["kappa"] is not None]
    min_path_k = min(finite_paths) if finite_paths else None
    if uni_res.kappa != min_path_k:
        raise RuntimeError(f"Theorem D.1(i) violation on {arch.config_id}: unified={uni_res.kappa} vs min_path={min_path_k}")

    gov_paths = ("spend", "rotate", "recover", "migrate", "emergency")
    gov_uni = arch.unified_hypergraph(gov_paths)
    gov_res = solve_min_cut_verified(gov_uni, assumed_failed)

    # Stratum vector (Eqs. (C.8)-(C.9)) on governance and total
    stratum_vec_gov: Dict[str, Optional[int]] = {}
    stratum_vec_total: Dict[str, Optional[int]] = {}
    total_uni = arch.unified_hypergraph(AUTH_PATHS)
    for s in STRATA:
        s_roots = frozenset(r for r, st in arch.root_strata.items() if st == s)
        stratum_vec_gov[s] = solve_min_cut_verified(gov_uni, assumed_failed, s_roots).kappa
        stratum_vec_total[s] = solve_min_cut_verified(total_uni, assumed_failed, s_roots).kappa

    # Independent availability cuts (Eq. (B.6))
    avail_cuts: Dict[str, Dict[str, Any]] = {}
    for ak in sorted(arch.availability_targets.keys()):
        ares = solve_min_cut_verified(arch.availability_hypergraph(ak), frozenset())
        avail_cuts[ak] = {
            "kappa_L": ares.kappa,
            "witnesses": [list(w) for w in ares.witnesses],
        }

    return {
        "config_id": arch.config_id,
        "provenance": arch.provenance,
        "assumed_failed": sorted(assumed_failed),
        "kappa_total": uni_res.kappa,
        "total_witnesses": [list(w) for w in uni_res.witnesses],
        "kappa_gov": gov_res.kappa,
        "kappa_L1": per_path["L1"]["kappa"],
        "per_path": per_path,
        "stratum_vector_gov": stratum_vec_gov,
        "stratum_vector_total": stratum_vec_total,
        "availability_cuts": avail_cuts,
        "availability_dependency_provenance": (
            "legacy_safety_dependency_proxy" if arch.outage_component_deps is None
            else "separately_declared_modeled_outages_and_payload_outcomes"
        ),
    }


def _build_plane_architecture(
    config_id: str,
    provenance: str,
    description: str,
    *,
    plane1_bft_quorum: bool,
    plane2_certified_checkpoints: bool,
    plane3_heterogeneous_hsm: bool,
    plane4_independent_parsers_tls: bool,
    plane5_three_family_pq: bool,
    stage3_l1_pq: bool,
    legacy_2domain_rotation_bottleneck: bool,
) -> ArchitectureTopology:
    """
    Construct explicit safety and availability hypergraphs from enabled planes.
    Preserves historical D0-D6 fixtures (including D6 policy-rotation bottleneck kappa=2)
    and supports D7 (kappa=3) plus leave-one-plane-out ablations.
    """
    root_strata: Dict[str, str] = {}
    deps: Dict[str, Set[str]] = {}
    gov_paths = ("spend", "rotate", "recover", "migrate", "emergency")

    if not plane1_bft_quorum:
        # Shared-host / non-replicated single-domain baseline (D0 or D7_minus_P1)
        replicas = ["rep1"]
        root_strata.update({
            "d_ws": "infra",
            "d_admin_shared": "auth",
        })
        deps["rep1"] = {"d_ws", "d_admin_shared"}
        quorum_targets: Tuple[FrozenSet[str], ...] = (frozenset({"rep1"}),)
        avail_quorum_targets: Tuple[FrozenSet[str], ...] = (frozenset({"rep1"}),)
        q_params = {"N": 3, "f": 1, "q_W": 2, "q_R": 2, "gov_N": 1, "gov_q": 1}
    else:
        # 3-of-4 BFT governance quorum (Eq. (D.4)): safety needs 3 replicas, outage needs 2 replicas
        replicas = ["rep1", "rep2", "rep3", "rep4"]
        for i, r in enumerate(replicas, start=1):
            root_strata[f"d_host_{i}"] = "infra"
            root_strata[f"d_admin_{i}"] = "auth"
            deps[r] = {f"d_host_{i}", f"d_admin_{i}"}
        quorum_targets = tuple(frozenset(c) for c in itertools.combinations(replicas, 3))
        # Outage of any 2 of 4 replicas leaves only 2 < q=3, halting authorized progress (kappa_L = 2)
        avail_quorum_targets = tuple(frozenset(c) for c in itertools.combinations(replicas, 2))
        q_params = {"N": 4 if plane2_certified_checkpoints else 3, "f": 1,
                    "q_W": 3 if plane2_certified_checkpoints else 2,
                    "q_R": 3 if plane2_certified_checkpoints else 2,
                    "gov_N": 4, "gov_q": 3}

    # Plane 3: HSM / Attestation dependencies (Eq. (D.7))
    hsm_specs: List[Dict[str, Any]] = []
    if not plane3_heterogeneous_hsm:
        root_strata["d_hsm_shared"] = "prim"
        root_strata["d_attest_shared"] = "infra"
        for r in replicas:
            deps[r].update({"d_hsm_shared", "d_attest_shared"})
        hsm_specs.append({
            "hsm_id": "hsm_shared",
            "vendor": "shared_vendor",
            "attestation_valid": False,
            "fresh": False,
            "firmware_approved": False,
            "key_bound": True,
            "epoch_valid": True,
            "not_revoked": True,
            "key_lifecycle_ok": False,
            "age_sec": 9999,
            "max_age_sec": 300,
            "supports_secp256k1_and_pq": False,
        })
    else:
        for i, r in enumerate(replicas, start=1):
            root_strata[f"d_hsm_{i}"] = "prim"
            root_strata[f"d_attest_{i}"] = "infra"
            deps[r].update({f"d_hsm_{i}", f"d_attest_{i}"})
            hsm_specs.append({
                "hsm_id": f"hsm_{i}",
                "vendor": f"vendor_{i}",
                "attestation_valid": True,
                "fresh": True,
                "firmware_approved": True,
                "key_bound": True,
                "epoch_valid": True,
                "not_revoked": True,
                "key_lifecycle_ok": True,
                "age_sec": 60,
                "max_age_sec": 300,
                "supports_secp256k1_and_pq": True,
            })

    # Plane 4: Independent parsers, canonicalization (d_canon), & hybrid PQ transport
    if not plane4_independent_parsers_tls:
        root_strata["d_parser_shared"] = "impl"
        root_strata["d_canon_drift"] = "impl"
        for r in replicas:
            deps[r].add("d_parser_shared")
        deps["comp_canon_gate"] = {"d_canon_drift"}
    else:
        for i, r in enumerate(replicas, start=1):
            root_strata[f"d_impl_{i}"] = "impl"
            root_strata[f"d_tls_{i}"] = "prim"
            deps[r].update({f"d_impl_{i}", f"d_tls_{i}"})

    # Plane 2: Witness / Checkpoint availability components (Sec. C.1, Prop. C.1-C.2)
    if not plane2_certified_checkpoints:
        # Unfiltered max on 2-of-3 witnesses: single Byzantine payload root d_Wb stalls P_rem (Prop. C.1)
        root_strata["d_Wb_payload"] = "impl"
        for k in (1, 2, 3):
            root_strata[f"d_wit_{k}"] = "infra"
            deps[f"wit_{k}"] = {f"d_wit_{k}"}
        deps["rem_unfiltered_max"] = {"d_Wb_payload"}
        avail_rem_targets: Tuple[FrozenSet[str], ...] = (
            frozenset({"rem_unfiltered_max"}),
            *tuple(frozenset(c) for c in itertools.combinations(["wit_1", "wit_2", "wit_3"], 2)),
        )
    else:
        # Authenticated dissemination quorum N=4, q=3: requires 2 witness outages to halt remediation
        for k in (1, 2, 3, 4):
            root_strata[f"d_wit_{k}"] = "infra"
            deps[f"wit_{k}"] = {f"d_wit_{k}"}
        avail_rem_targets = tuple(
            frozenset(c) for c in itertools.combinations(["wit_1", "wit_2", "wit_3", "wit_4"], 2)
        )

    # Plane 5: Mathematical families (ECC, ML-DSA, SLH-DSA)
    if not plane5_three_family_pq:
        root_strata["a_ECC"] = "math"
        root_strata["d_prim_ecc"] = "prim"
        deps["fam_ECC"] = {"a_ECC", "d_prim_ecc"}
        # Single-family classical break suffices to forge cryptographic signature layer
        for r in replicas:
            deps[r].update({"a_ECC", "d_prim_ecc"})
        base_gov_targets: Tuple[FrozenSet[str], ...] = quorum_targets
    else:
        for fam in ("ECC", "MLDSA", "SLHDSA"):
            root_strata[f"a_{fam}"] = "math"
            root_strata[f"d_prim_{fam}"] = "prim"
            deps[f"fam_{fam}"] = {f"a_{fam}", f"d_prim_{fam}"}
        fam_all = frozenset({"fam_ECC", "fam_MLDSA", "fam_SLHDSA"})
        # Compromising governance requires either all 3 crypto families OR compromising a 3-of-4 replica quorum
        base_gov_targets = (fam_all,) + quorum_targets

    path_targets: Dict[str, Tuple[FrozenSet[str], ...]] = {p: base_gov_targets for p in gov_paths}

    # Reconstructed D6 rotation bottleneck (two administrative roots, not the original shared SLH-DSA mechanism)
    if legacy_2domain_rotation_bottleneck:
        root_strata["d_rot_R"] = "auth"
        root_strata["d_rot_B"] = "auth"
        deps["rot_domain_R"] = {"d_rot_R"}
        deps["rot_domain_B"] = {"d_rot_B"}
        path_targets["rotate"] = (frozenset({"rot_domain_R", "rot_domain_B"}),)

    # Layer-1 path p_L1 (Prop. B.6 / Sec. D.3)
    if not stage3_l1_pq:
        root_strata.setdefault("a_ECC", "math")
        deps["l1_classic_script"] = {"a_ECC"}
        path_targets["L1"] = (frozenset({"l1_classic_script"}),)
    else:
        # Stage III consensus-verified ECC ^ ML-DSA ^ SLH-DSA across threshold signers
        for fam in ("ECC", "MLDSA", "SLHDSA"):
            root_strata.setdefault(f"a_{fam}", "math")
            root_strata.setdefault(f"d_prim_{fam}", "prim")
            deps.setdefault(f"fam_{fam}", {f"a_{fam}", f"d_prim_{fam}"})
        fam_all = frozenset({"fam_ECC", "fam_MLDSA", "fam_SLHDSA"})
        path_targets["L1"] = (fam_all,) + quorum_targets

    # Availability targets for nominal spend and policy transition
    avail_spend_targets = avail_quorum_targets
    if not plane4_independent_parsers_tls:
        avail_policy_targets: Tuple[FrozenSet[str], ...] = (frozenset({"comp_canon_gate"}),) + avail_quorum_targets
    else:
        avail_policy_targets = avail_quorum_targets

    availability_targets: Dict[str, Tuple[FrozenSet[str], ...]] = {
        "spend_live": avail_spend_targets,
        "policy_transition": avail_policy_targets,
        "remediation_P_rem": avail_rem_targets,
    }

    # These are fixture-specific outage causes: modeled non-mathematical
    # disruptions at replicas and witnesses, plus explicit payload/parser outcomes.
    outage_components = set().union(*(m for targets in availability_targets.values() for m in targets))
    outage_deps = {
        c: frozenset(r for r in deps[c] if root_strata[r] != "math")
        for c in sorted(outage_components)
    }

    return ArchitectureTopology(
        config_id=config_id,
        provenance=provenance,
        description=description,
        root_strata=root_strata,
        component_deps={c: frozenset(d) for c, d in deps.items()},
        path_targets=path_targets,
        availability_targets=availability_targets,
        quorum_params=q_params,
        hsm_specs=tuple(hsm_specs),
        outage_component_deps=outage_deps,
    )


def build_historical_d0_d6_and_d7() -> Dict[str, ArchitectureTopology]:
    """
    Construct reconstructed plane fixtures D0-D6 (not original JS dependency graphs)
    and classify the revised kappa=3 topology as D7 (Correction 1).
    """
    return {
        "D0": _build_plane_architecture(
            "D0", "reconstructed_plane_fixture",
            "Shared-host baseline governance (v10.5.0 / localhost v10.8.0).",
            plane1_bft_quorum=False, plane2_certified_checkpoints=False,
            plane3_heterogeneous_hsm=False, plane4_independent_parsers_tls=False,
            plane5_three_family_pq=False, stage3_l1_pq=False,
            legacy_2domain_rotation_bottleneck=False,
        ),
        "D1": _build_plane_architecture(
            "D1", "reconstructed_plane_fixture",
            "D0 + Plane 1 (3-of-4 BFT governance quorum on isolated hosts/admins).",
            plane1_bft_quorum=True, plane2_certified_checkpoints=False,
            plane3_heterogeneous_hsm=False, plane4_independent_parsers_tls=False,
            plane5_three_family_pq=False, stage3_l1_pq=False,
            legacy_2domain_rotation_bottleneck=True,
        ),
        "D2": _build_plane_architecture(
            "D2", "reconstructed_plane_fixture",
            "D1 + Plane 2 (replicated state machine + 3-stage certified checkpoints, N=4, q=3).",
            plane1_bft_quorum=True, plane2_certified_checkpoints=True,
            plane3_heterogeneous_hsm=False, plane4_independent_parsers_tls=False,
            plane5_three_family_pq=False, stage3_l1_pq=False,
            legacy_2domain_rotation_bottleneck=True,
        ),
        "D3": _build_plane_architecture(
            "D3", "reconstructed_plane_fixture",
            "D2 + Plane 3 (heterogeneous RATS-attested HSMs per replica).",
            plane1_bft_quorum=True, plane2_certified_checkpoints=True,
            plane3_heterogeneous_hsm=True, plane4_independent_parsers_tls=False,
            plane5_three_family_pq=False, stage3_l1_pq=False,
            legacy_2domain_rotation_bottleneck=True,
        ),
        "D4": _build_plane_architecture(
            "D4", "reconstructed_plane_fixture",
            "D3 + Plane 4 (independent Rust/Node/Python parsers, RFC 8785 safe-int, RFC 10024 TLS).",
            plane1_bft_quorum=True, plane2_certified_checkpoints=True,
            plane3_heterogeneous_hsm=True, plane4_independent_parsers_tls=True,
            plane5_three_family_pq=False, stage3_l1_pq=False,
            legacy_2domain_rotation_bottleneck=True,
        ),
        "D5": _build_plane_architecture(
            "D5", "reconstructed_plane_fixture",
            "D4 + Plane 5 (three-family ECC/ML-DSA/SLH-DSA diversity; classical L1).",
            plane1_bft_quorum=True, plane2_certified_checkpoints=True,
            plane3_heterogeneous_hsm=True, plane4_independent_parsers_tls=True,
            plane5_three_family_pq=True, stage3_l1_pq=False,
            legacy_2domain_rotation_bottleneck=True,
        ),
        "D6": _build_plane_architecture(
            "D6", "reconstructed_plane_fixture_rotation_bottleneck",
            "Reconstructed D6: D5 + Stage III L1 PQ scripts, retaining 2-domain (R+B) rotation bottleneck (kappa_rotate = 2).",
            plane1_bft_quorum=True, plane2_certified_checkpoints=True,
            plane3_heterogeneous_hsm=True, plane4_independent_parsers_tls=True,
            plane5_three_family_pq=True, stage3_l1_pq=True,
            legacy_2domain_rotation_bottleneck=True,
        ),
        "D7": _build_plane_architecture(
            "D7", "revised_python_topology_kappa3",
            "Revised D7: upgrades p_rotate to symmetric 3-of-4 BFT + 3-family PQ co-authorization, achieving kappa_total = 3.",
            plane1_bft_quorum=True, plane2_certified_checkpoints=True,
            plane3_heterogeneous_hsm=True, plane4_independent_parsers_tls=True,
            plane5_three_family_pq=True, stage3_l1_pq=True,
            legacy_2domain_rotation_bottleneck=False,
        ),
    }


def evaluate_original_js_fixtures() -> Dict[str, Any]:
    """Exact historical safety inputs; no inferred availability or operational evidence."""
    path = pathlib.Path(__file__).resolve().parent / "fixtures" / "original_js_safety.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    result = {}
    for cid, fixture in raw["fixtures"].items():
        strata = fixture["root_strata"]
        deps = {c: frozenset(d) for c, d in fixture["component_deps"].items()}
        targets = {p: tuple(frozenset(m) for m in ts) for p, ts in fixture["path_targets"].items()}
        per_path = {}
        for p in AUTH_PATHS:
            sp = HypergraphSpec(f"original_js_{cid}_{p}", strata, deps, targets[p])
            cut = solve_min_cut_verified(sp)
            per_path[p] = {"kappa": cut.kappa, "witnesses": [list(w) for w in cut.witnesses]}
        total = solve_min_cut_verified(HypergraphSpec(cid, strata, deps, tuple(m for p in AUTH_PATHS for m in targets[p])))
        result[cid] = {
            "raw_fixture": fixture, "per_path": per_path, "kappa_total": total.kappa,
            "total_witnesses": [list(w) for w in total.witnesses],
            "availability_status": "NOT_ESTABLISHED",
            "acceptance_status": "NOT_ESTABLISHED",
        }
    return result


def build_leave_one_plane_out_and_alternatives() -> Dict[str, ArchitectureTopology]:
    """Leave-one-plane-out ablations on D7 plus Table D1 weak-recovery alternative."""
    configs: Dict[str, ArchitectureTopology] = {
        "D7_minus_P1": _build_plane_architecture(
            "D7_minus_P1", "leave_one_plane_out", "D7 without Plane 1 (single-host non-replicated).",
            plane1_bft_quorum=False, plane2_certified_checkpoints=True,
            plane3_heterogeneous_hsm=True, plane4_independent_parsers_tls=True,
            plane5_three_family_pq=True, stage3_l1_pq=True, legacy_2domain_rotation_bottleneck=False,
        ),
        "D7_minus_P2": _build_plane_architecture(
            "D7_minus_P2", "leave_one_plane_out", "D7 without Plane 2 (unfiltered max on 2-of-3 witnesses).",
            plane1_bft_quorum=True, plane2_certified_checkpoints=False,
            plane3_heterogeneous_hsm=True, plane4_independent_parsers_tls=True,
            plane5_three_family_pq=True, stage3_l1_pq=True, legacy_2domain_rotation_bottleneck=False,
        ),
        "D7_minus_P3": _build_plane_architecture(
            "D7_minus_P3", "leave_one_plane_out", "D7 without Plane 3 (shared HSM vendor & attestation root).",
            plane1_bft_quorum=True, plane2_certified_checkpoints=True,
            plane3_heterogeneous_hsm=False, plane4_independent_parsers_tls=True,
            plane5_three_family_pq=True, stage3_l1_pq=True, legacy_2domain_rotation_bottleneck=False,
        ),
        "D7_minus_P4": _build_plane_architecture(
            "D7_minus_P4", "leave_one_plane_out", "D7 without Plane 4 (shared parser & canonicalization drift).",
            plane1_bft_quorum=True, plane2_certified_checkpoints=True,
            plane3_heterogeneous_hsm=True, plane4_independent_parsers_tls=False,
            plane5_three_family_pq=True, stage3_l1_pq=True, legacy_2domain_rotation_bottleneck=False,
        ),
        "D7_minus_P5": _build_plane_architecture(
            "D7_minus_P5", "leave_one_plane_out", "D7 without Plane 5 (single classical family on governance).",
            plane1_bft_quorum=True, plane2_certified_checkpoints=True,
            plane3_heterogeneous_hsm=True, plane4_independent_parsers_tls=True,
            plane5_three_family_pq=False, stage3_l1_pq=True, legacy_2domain_rotation_bottleneck=False,
        ),
        "D7_minus_L1_StageIII": _build_plane_architecture(
            "D7_minus_L1_StageIII", "leave_one_plane_out", "D7 without Stage III L1 PQ (classical L1 dominance).",
            plane1_bft_quorum=True, plane2_certified_checkpoints=True,
            plane3_heterogeneous_hsm=True, plane4_independent_parsers_tls=True,
            plane5_three_family_pq=True, stage3_l1_pq=False, legacy_2domain_rotation_bottleneck=False,
        ),
    }

    # Alternative Architecture: Table D1 weak-recovery design (spend=4, rotate=3, recover=1, migrate=3, emergency=2, L1=3)
    rs: Dict[str, str] = {}
    cd: Dict[str, FrozenSet[str]] = {}
    pt: Dict[str, Tuple[FrozenSet[str], ...]] = {}
    for p, cnt in (("spend", 4), ("rotate", 3), ("recover", 1), ("migrate", 3), ("emergency", 2), ("L1", 3)):
        comps_p = []
        for i in range(1, cnt + 1):
            rname = f"d_{p}_{i}"
            cname = f"c_{p}_{i}"
            rs[rname] = "auth" if p != "L1" else "math"
            cd[cname] = frozenset({rname})
            comps_p.append(cname)
        pt[p] = (frozenset(comps_p),)

    configs["ALT_TableD1_WeakRecovery"] = ArchitectureTopology(
        config_id="ALT_TableD1_WeakRecovery",
        provenance="manuscript_table_D1_illustration",
        description="Table D1 weak-recovery architecture: spend=4, rotate=3, recover=1, migrate=3, emergency=2, L1=3 -> total=1.",
        root_strata=rs,
        component_deps=cd,
        path_targets=pt,
        availability_targets={"spend_live": (frozenset({"c_spend_1"}),)},
        quorum_params={"N": 4, "f": 1, "q_W": 3, "q_R": 3, "gov_N": 4, "gov_q": 4},
        hsm_specs=tuple(),
    )
    return configs


def inject_common_mode_roots(
    arch: ArchitectureTopology,
    injections: Sequence[Tuple[str, str, Sequence[str]]],
    label: str,
) -> ArchitectureTopology:
    """Inject modeled safety compromise; explicit outage dependencies stay separate."""
    new_strata = dict(arch.root_strata)
    new_deps = {c: set(d) for c, d in arch.component_deps.items()}
    for root_name, stratum, target_comps in injections:
        new_strata[root_name] = stratum
        for c in target_comps:
            if c not in new_deps:
                raise ValueError(f"Injection target component '{c}' not found in '{arch.config_id}'.")
            new_deps[c].add(root_name)
    return ArchitectureTopology(
        config_id=f"{arch.config_id}__{label}",
        provenance="common_mode_injection",
        description=f"{arch.config_id} with injected roots: {[x[0] for x in injections]}",
        root_strata=new_strata,
        component_deps={c: frozenset(d) for c, d in new_deps.items()},
        path_targets=arch.path_targets,
        availability_targets=arch.availability_targets,
        quorum_params=arch.quorum_params,
        hsm_specs=arch.hsm_specs,
        reductions=arch.reductions,
        outage_component_deps=arch.outage_component_deps,
    )


# =============================================================================
# 3. Open-World Structural Uncertainty (Eqs. (C.10)-(C.10a), Correction 6)
# =============================================================================

def evaluate_open_world_uncertainty(
    spec: HypergraphSpec,
    c_unk: FrozenSet[str],
    assumed_failed: FrozenSet[str] = frozenset(),
) -> Dict[str, Any]:
    """
    Compute exact augmented minimum cut kappa_under(F; C_unk) over R^+ = R U {d_unk}
    with Phi(d_unk) = C_unk (trivial closure) and evaluate audit condition Eq. (C.10a).
    Crucially, Eq. (C.10a) does NOT generally restore kappa = 3; it only excludes
    d_unk from completing a target alone (guaranteeing kappa_under >= 2 when kappa >= 2).
    """
    unknown_c = set(c_unk) - set(spec.component_deps.keys())
    if unknown_c:
        raise ValueError(f"C_unk references unknown components: {sorted(unknown_c)}")

    known_res = solve_min_cut_verified(spec, assumed_failed)
    b_f = spec.blast_radius(assumed_failed)
    eq_c10a_holds = all(not (m <= (b_f | c_unk)) for m in spec.targets)

    if not c_unk:
        aug_res = known_res
    else:
        aug_strata = dict(spec.root_strata)
        added_root = "d_unk"
        while added_root in aug_strata:
            added_root += "_"
        aug_strata[added_root] = "infra"
        aug_deps = {
            c: (d | {added_root} if c in c_unk else d)
            for c, d in spec.component_deps.items()
        }
        aug_spec = HypergraphSpec(
            name=f"{spec.name}::augmented_C_unk",
            root_strata=aug_strata,
            component_deps=aug_deps,
            targets=spec.targets,
            reductions=spec.reductions,
        )
        aug_res = solve_min_cut_verified(aug_spec, assumed_failed)

    return {
        "spec_name": spec.name,
        "assumed_failed": sorted(assumed_failed),
        "C_unk": sorted(c_unk),
        "added_root": added_root if c_unk else None,
        "eq_C10a_holds": eq_c10a_holds,
        "kappa_known_upper": known_res.kappa,
        "kappa_under_lower": aug_res.kappa,
        "augmented_witnesses": [list(w) for w in aug_res.witnesses],
        "counterexample_C10a_holds_but_kappa_lt_known": bool(
            eq_c10a_holds
            and known_res.kappa is not None
            and aug_res.kappa is not None
            and aug_res.kappa < known_res.kappa
        ),
    }


# =============================================================================
# 4. Exhaustive Byzantine Checkpoint Restoration Audit (Props. C.1-C.2, A1-A8)
# =============================================================================

@dataclass(frozen=True)
class WitnessCheckpoint:
    witness_id: str
    wallet_id: str
    epoch: int
    seq_id: int
    nonce: int
    spent_sats: int
    prev_digest: str
    policy_digest: str
    # IDEALIZED_CRYPTO_ABSTRACTION: symbolic boolean representing VerifyCommit(CP) (Eq. (C.2a))
    commit_cert_valid: bool
    actually_committed: bool


def ord_k(values: Sequence[int], k: int) -> int:
    if k < 1 or k > len(values):
        raise ValueError(f"ord_k requires 1 <= k <= {len(values)}, got k={k}")
    return sorted(values, reverse=True)[k - 1]


def verify_checkpoint_context(
    cp: WitnessCheckpoint,
    expected_wallet_id: str,
    expected_epoch: int,
    expected_policy_digest: str,
    enforce_commit_soundness: bool = True,
) -> bool:
    """Enforce A6 (context binding) and A7 (commit soundness, IDEALIZED_CRYPTO_ABSTRACTION)."""
    if cp.wallet_id != expected_wallet_id:
        return False
    if cp.epoch != expected_epoch:
        return False
    if cp.policy_digest != expected_policy_digest:
        return False
    if not cp.commit_cert_valid:
        return False
    if enforce_commit_soundness and not cp.actually_committed:
        # In honest A7, commit_cert_valid => actually_committed; violation tested explicitly below
        return False
    return True


def select_certified_checkpoint(
    responses: Sequence[WitnessCheckpoint],
    read_quorum: int,
    expected_wallet_id: str,
    expected_epoch: int,
    expected_policy_digest: str,
) -> Optional[WitnessCheckpoint]:
    """Select one atomic tuple under the stated commit-soundness and membership assumptions."""
    if type(read_quorum) is not int or read_quorum < 1:
        raise ValueError("Read quorum must be a positive integer")
    identities = {cp.witness_id for cp in responses}
    if len(identities) < read_quorum or len(identities) != len(responses) or "" in identities:
        return None
    committed = {}
    for cp in responses:
        if not verify_checkpoint_context(
            cp, expected_wallet_id, expected_epoch, expected_policy_digest, enforce_commit_soundness=False,
        ):
            continue
        # Compare the complete committed payload within the already verified context.
        previous = committed.setdefault(cp.seq_id, cp)
        if (previous.nonce, previous.spent_sats, previous.prev_digest) != (cp.nonce, cp.spent_sats, cp.prev_digest):
            return None
    return committed[max(committed)] if committed else None


def _make_cp(
    wid: str,
    seq_id: int,
    nonce: int,
    spent: int,
    *,
    wallet_id: str = "wallet_alpha",
    epoch: int = 5,
    policy_digest: str = "pol_hash_v5",
    commit_cert_valid: bool = True,
    actually_committed: bool = True,
) -> WitnessCheckpoint:
    return WitnessCheckpoint(
        witness_id=wid,
        wallet_id=wallet_id,
        epoch=epoch,
        seq_id=seq_id,
        nonce=nonce,
        spent_sats=spent,
        prev_digest=f"h_{seq_id - 1}",
        policy_digest=policy_digest,
        commit_cert_valid=commit_cert_valid,
        actually_committed=actually_committed,
    )


def run_exhaustive_byzantine_checkpoint_audit() -> Dict[str, Any]:
    """
    Exhaustively enumerate bounded (N, f, q_W, q_R), fault placements |B| <= f,
    write quorums Q_W, read quorums Q_R, and adversarial strategies under A1-A8,
    plus one pair of controls per hybrid row in Table C1b and A1/A2/A6/A7 negative controls.
    """
    w_old_seq, w_old_nonce, w_old_spent = 10, 41, 140_000
    w_star_seq, w_star_nonce, w_star_spent = 11, 42, 150_000
    w_infl_seq, w_infl_nonce, w_infl_spent = 999, 999_999, 99_999_999

    grid_results: List[Dict[str, Any]] = []
    for n in (3, 4, 5):
        for f in (0, 1):
            all_ids = [f"W{i}" for i in range(1, n + 1)]
            for q_w in range(1, n - f + 1):
                for q_r in range(1, n - f + 1):
                    # Exhaustively test all fault subsets B (|B| <= f), Q_W (|Q_W|=q_w), Q_R (|Q_R|=q_r)
                    # and worst-case Byzantine payloads (rollback=0 vs inflation=999_999)
                    mask_ok = True
                    mask_cex: Optional[Dict[str, Any]] = None
                    dissem_ok = True
                    dissem_cex: Optional[Dict[str, Any]] = None
                    unfilt_ok = True
                    unfilt_cex: Optional[Dict[str, Any]] = None

                    fault_subsets = [
                        frozenset(b)
                        for bsize in range(0, f + 1)
                        for b in itertools.combinations(all_ids, bsize)
                    ]
                    qw_list = [frozenset(q) for q in itertools.combinations(all_ids, q_w)]
                    qr_list = [frozenset(q) for q in itertools.combinations(all_ids, q_r)]

                    for b_set in fault_subsets:
                        for qw_set in qw_list:
                            # A3/A5: Honest witnesses in Q_W persist CP*; honest witnesses outside Q_W hold stale CP_old
                            for qr_set in qr_list:
                                for attack_mode in ("rollback_zero", "inflate_high"):
                                    # Build read responses (A1: distinct witness IDs enforced)
                                    raw_nonces: List[int] = []
                                    cps: List[WitnessCheckpoint] = []
                                    for wid in sorted(qr_set):
                                        if wid in b_set:
                                            if attack_mode == "rollback_zero":
                                                raw_nonces.append(0)
                                                cps.append(_make_cp(wid, 0, 0, 0, commit_cert_valid=False, actually_committed=False))
                                            else:
                                                raw_nonces.append(w_infl_nonce)
                                                # Under A7 + unforgeability, Byzantine witness cannot forge commit cert for uncommitted state
                                                cps.append(_make_cp(wid, w_infl_seq, w_infl_nonce, w_infl_spent, commit_cert_valid=False, actually_committed=False))
                                        elif wid in qw_set:
                                            raw_nonces.append(w_star_nonce)
                                            cps.append(_make_cp(wid, w_star_seq, w_star_nonce, w_star_spent, commit_cert_valid=True, actually_committed=True))
                                        else:
                                            raw_nonces.append(w_old_nonce)
                                            cps.append(_make_cp(wid, w_old_seq, w_old_nonce, w_old_spent, commit_cert_valid=True, actually_committed=True))

                                    # 1. Unfiltered max (without Domain B floor)
                                    u_val = max(raw_nonces)
                                    if u_val != w_star_nonce and unfilt_ok:
                                        unfilt_ok = False
                                        unfilt_cex = {"B": sorted(b_set), "Q_W": sorted(qw_set), "Q_R": sorted(qr_set), "attack": attack_mode, "restored": u_val}

                                    # 2. Unauthenticated Masking Eq. (C.1): ord_{f+1}(S)
                                    if len(raw_nonces) < f + 1:
                                        if mask_ok:
                                            mask_ok = False
                                            mask_cex = {"reason": "q_R < f+1", "q_R": q_r, "f": f}
                                    else:
                                        m_val = ord_k(raw_nonces, f + 1)
                                        if m_val != w_star_nonce and mask_ok:
                                            mask_ok = False
                                            mask_cex = {"B": sorted(b_set), "Q_W": sorted(qw_set), "Q_R": sorted(qr_set), "attack": attack_mode, "restored": m_val}

                                    # 3. Authenticated Dissemination Eq. (C.2): argmax_{CP in S_ver} seq(CP)
                                    cp_rest = select_certified_checkpoint(cps, q_r, "wallet_alpha", 5, "pol_hash_v5")
                                    restored = None if cp_rest is None else (cp_rest.seq_id, cp_rest.nonce, cp_rest.spent_sats)
                                    if restored != (w_star_seq, w_star_nonce, w_star_spent) and dissem_ok:
                                        dissem_ok = False
                                        dissem_cex = {"B": sorted(b_set), "Q_W": sorted(qw_set), "Q_R": sorted(qr_set),
                                                      "attack": attack_mode, "restored": restored}

                    grid_results.append({
                        "N": n, "f": f, "q_W": q_w, "q_R": q_r,
                        "prop_C2i_masking_ineq": (q_w + q_r >= n + 2 * f + 1),
                        "prop_C2ii_dissem_ineq": (q_w + q_r >= n + f + 1),
                        "unfiltered_max_exact_all": unfilt_ok,
                        "unfiltered_max_cex": unfilt_cex,
                        "masking_eq_C1_exact_all": mask_ok,
                        "masking_cex": mask_cex,
                        "dissemination_eq_C2_exact_all": dissem_ok,
                        "dissemination_cex": dissem_cex,
                    })

    # Representative controls for the 5 fault configurations in Table C1b (Hybrid Eq. (C.3): N=3, q_W=2, f=1)
    table_c1b_rows = [
        {
            "row": 1,
            "config": "Honest Domain B & memory; <=1 Byzantine witness; exact Domain B floor",
            "w_mem": w_star_nonce, "b_floor": w_star_nonce,
            "s_rollback": [0, w_star_nonce, w_star_nonce],
            "s_inflate": [w_infl_nonce, w_star_nonce, w_star_nonce],
        },
        {
            "row": 2,
            "config": "Compromised Domain B; honest memory; 3 honest responding witnesses",
            "w_mem": 0, "b_floor": 0,  # rollback test uses floor=0; inflation test uses floor=w_infl
            "b_floor_inflate": w_infl_nonce,
            "s_rollback": [w_old_nonce, w_star_nonce, w_star_nonce],
            "s_inflate": [w_old_nonce, w_star_nonce, w_star_nonce],
        },
        {
            "row": 3,
            "config": "Compromised Domain B; 1 honest witness unavailable (|S|=2)",
            "w_mem": 0, "b_floor": 0,
            "b_floor_inflate": w_infl_nonce,
            "s_rollback": [w_old_nonce, w_star_nonce],
            "s_inflate": [w_old_nonce, w_star_nonce],
        },
        {
            "row": 4,
            "config": "Compromised Domain B; 1 Byzantine witness (1 logical fault in Eq. 10)",
            "w_mem": 0, "b_floor": 0,
            "b_floor_inflate": w_infl_nonce,
            "s_rollback": [0, w_old_nonce, w_star_nonce],
            "s_inflate": [w_infl_nonce, w_old_nonce, w_star_nonce],
        },
        {
            "row": 5,
            "config": "Untrusted primary memory",
            "w_mem": w_infl_nonce, "b_floor": w_star_nonce,
            "s_rollback": [w_old_nonce, w_star_nonce, w_star_nonce],
            "s_inflate": [w_old_nonce, w_star_nonce, w_star_nonce],
        },
    ]
    table_c1b_eval: List[Dict[str, Any]] = []
    for r in table_c1b_rows:
        rb_est = max(r["w_mem"], r["b_floor"], ord_k(r["s_rollback"], 2))
        inf_floor = r.get("b_floor_inflate", r["b_floor"])
        inf_est = max(r["w_mem"], inf_floor, ord_k(r["s_inflate"], 2))
        table_c1b_eval.append({
            "row": r["row"],
            "config": r["config"],
            "rollback_restored": rb_est,
            "rollback_protected": (rb_est >= w_star_nonce),
            "inflate_restored": inf_est,
            "inflation_protected": (inf_est <= w_star_nonce),
        })

    # Assumption-violation negative controls (A1, A2, A6, A7)
    # Violating A1 (duplicate witness identity): 1 Byzantine witness submits 2 duplicates into N=5 masking
    a1_dup_responses = [w_infl_nonce, w_infl_nonce, w_star_nonce, w_star_nonce]
    a1_violation_val = ord_k(a1_dup_responses, 2)  # yields w_infl_nonce!

    # Violating A2 (f=2 faults in N=4, q=3): two Byzantine witnesses exclude honest w_star
    a2_cps = [
        _make_cp("W1", w_old_seq, w_old_nonce, w_old_spent, commit_cert_valid=True, actually_committed=True),
        _make_cp("W2", 0, 0, 0, commit_cert_valid=False, actually_committed=False),
        _make_cp("W3", 0, 0, 0, commit_cert_valid=False, actually_committed=False),
    ]
    a2_sver = [c for c in a2_cps if verify_checkpoint_context(c, "wallet_alpha", 5, "pol_hash_v5")]
    a2_violation_val = max(a2_sver, key=lambda c: c.seq_id).nonce  # rollback to 41!

    # Violating A6 (stale epoch replay accepted if context check skipped)
    a6_stale_epoch_cp = _make_cp("W1", 99, 9999, 9999, epoch=4, commit_cert_valid=True, actually_committed=True)
    a6_rejected_when_enforced = not verify_checkpoint_context(a6_stale_epoch_cp, "wallet_alpha", 5, "pol_hash_v5")

    # Violating A7 (commit soundness broken: valid signature on uncommitted proposal seq=12)
    a7_uncommitted = _make_cp("W1", 12, 43, 200_000, commit_cert_valid=True, actually_committed=False)
    a7_accepted_without_soundness = verify_checkpoint_context(
        a7_uncommitted, "wallet_alpha", 5, "pol_hash_v5", enforce_commit_soundness=False
    )
    a7_rejected_with_soundness = not verify_checkpoint_context(
        a7_uncommitted, "wallet_alpha", 5, "pol_hash_v5", enforce_commit_soundness=True
    )

    return {
        "abstraction_notice": "IDEALIZED_CRYPTO_ABSTRACTION: commit_cert_valid models cryptographic verification symbolically; real ML-DSA/ECDSA verification is outside this standalone script.",
        "exhaustive_quorum_grid": grid_results,
        "table_C1b_hybrid_audit": table_c1b_eval,
        "assumption_violation_controls": {
            "A1_duplicate_id_breaks_masking": (a1_violation_val == w_infl_nonce),
            "A2_exceeded_fault_budget_causes_rollback": (a2_violation_val == w_old_nonce),
            "A6_wrong_epoch_rejected_when_enforced": a6_rejected_when_enforced,
            "A7_uncommitted_signed_proposal_breaks_without_soundness": a7_accepted_without_soundness,
            "A7_uncommitted_signed_proposal_blocked_with_soundness": a7_rejected_with_soundness,
        },
    }


# =============================================================================
# 5. Persistent Containment State Machine (Eqs. (C.11)-(C.11c), Eq. (D.6))
# =============================================================================

@dataclass
class ContainmentState:
    t: int
    K: int  # containment latch (0=live, 1=contained)
    T_int: int  # integrity fault latch
    epoch: int
    e_lock: Optional[int]
    active_creds: Set[str]
    retired_creds: Set[str]  # Ret_t (Eq. (B.8))
    compromised_creds: Set[str]  # H_a(t) = 1
    exposure_ticks: Dict[str, int]  # discrete integral X_a (Eq. (C.11c))
    latest_committed_cp: Tuple[int, str]  # (t_CP, H(s_CP)) for Eq. (D.6)
    state_digest: str
    trusted_recovery_ack: bool = False
    revocation_complete_verifiers: bool = False
    replacement_bound_valid: bool = False
    continuity_valid: bool = False
    exposed_l1_credentials: Set[str] = field(default_factory=set)


class ContainmentStateMachine:
    """
    Explicit transition system enforcing Eqs. (B.7)-(B.8), (C.11)-(C.11c), and (D.6).
    Evaluates kappa_S^gov(F_act) >= k_min directly via the exact hypergraph solver.
    """

    def __init__(self, gov_spec: HypergraphSpec, k_min: int = 2) -> None:
        self.gov_spec = gov_spec
        self.k_min = k_min
        self.state = ContainmentState(
            t=0,
            K=0,
            T_int=0,
            epoch=1,
            e_lock=None,
            active_creds={"cred_v1"},
            retired_creds=set(),
            compromised_creds=set(),
            exposure_ticks={"cred_v1": 0},
            latest_committed_cp=(0, "digest_t0"),
            state_digest="digest_t0",
        )
        self.log: List[Dict[str, Any]] = []

    def tick_exposure(self, dt: int = 1) -> None:
        if type(dt) is not int or dt < 0:
            raise ValueError("Exposure duration must be a nonnegative integer")
        self.state.t += dt
        for c in self.state.compromised_creds | self.state.exposed_l1_credentials:
            self.state.exposure_ticks[c] = self.state.exposure_ticks.get(c, 0) + dt

    def inject_compromise(self, cred: str, is_l1_key: bool = False) -> None:
        self.state.compromised_creds.add(cred)
        self.state.exposure_ticks.setdefault(cred, 0)
        if is_l1_key:
            self.state.exposed_l1_credentials.add(cred)
        self.log.append({"event": "compromise", "t": self.state.t, "cred": cred, "is_l1_key": is_l1_key})

    def evaluate_A_f(self, cred: str, legit_intent: bool) -> bool:
        """Eq. (C.11b): A_f(x,t) := C(x,t) ^ ~I_legit(x,t)."""
        c_valid = cred in self.state.active_creds
        return c_valid and (not legit_intent)

    def cont_valid(self, *, trusted_non_bypassable: Optional[bool] = None) -> Optional[bool]:
        """A direct Layer-1 path refutes total containment; wallet trust is an explicit input."""
        if self.state.exposed_l1_credentials:
            return False
        return trusted_non_bypassable

    def latch_containment(self) -> None:
        self.state.K = 1
        if self.state.e_lock is None:
            self.state.e_lock = self.state.epoch
        self.log.append({"event": "latch_K1", "t": self.state.t, "e_lock": self.state.e_lock, "ContValid": self.cont_valid()})

    def simulate_restart(self) -> None:
        """Verify K=1 and e_lock persist across crash/restart; unpersisted transient flags reset."""
        self.state.trusted_recovery_ack = False
        self.state.revocation_complete_verifiers = False
        self.state.replacement_bound_valid = False
        self.state.continuity_valid = False
        self.log.append({"event": "restart", "t": self.state.t, "K": self.state.K, "e_lock": self.state.e_lock})

    def restore_valid(
        self,
        candidate_t: int,
        candidate_digest: str,
        cert_valid: bool,
        history_valid: bool,
    ) -> bool:
        """
        Eq. (D.6): RestoreValid(s) == VerifyCommit(CP*) ^
          [(t == t_CP ^ H(s) == H(s_CP)) v (t > t_CP ^ HistoryValid(s, CP*))].
        Explicitly rejects candidate_t < t_CP (p. 59).
        """
        t_cp, h_cp = self.state.latest_committed_cp
        if not cert_valid:
            return False
        if candidate_t < t_cp:
            return False
        if candidate_t == t_cp:
            return candidate_digest == h_cp
        return history_valid

    def attempt_policy_update(self, new_epoch: int, enable_cred: str) -> Tuple[bool, str]:
        """Enforce Eq. (B.8): e_{t+1} >= e_t, Ret_t <= Ret_{t+1}, Acc_t n Ret_t = empty."""
        if type(new_epoch) is not int or new_epoch < 0 or not enable_cred:
            return False, "INVALID_POLICY_UPDATE"
        if enable_cred in self.state.compromised_creds | self.state.exposed_l1_credentials:
            return False, "REJECTED_COMPROMISED_CREDENTIAL"
        if new_epoch < self.state.epoch:
            return False, "REJECTED_EPOCH_REGRESSION_EQ_B8"
        if enable_cred in self.state.retired_creds:
            return False, "REJECTED_RETIRED_PRIMITIVE_DOWNGRADE_EQ_B8"
        self.state.epoch = new_epoch
        self.state.active_creds.add(enable_cred)
        self.state.exposure_ticks.setdefault(enable_cred, 0)
        return True, "OK"

    def attempt_release(
        self,
        *,
        new_epoch: int,
        new_cred: str,
        trusted_recovery: bool,
        revocation_complete: bool,
        replacement_valid: bool,
        continuity_valid: bool,
        active_failed_roots: FrozenSet[str] = frozenset(),
        restored_gov_spec: Optional[HypergraphSpec] = None,
    ) -> Tuple[bool, Dict[str, Any]]:
        """Enforce Eq. (C.11) and Eq. (C.11a) before allowing K=1 -> K=0 release."""
        if self.state.K != 1:
            return False, {"reason": "NOT_IN_CONTAINMENT"}

        restored_spec = self.gov_spec if restored_gov_spec is None else restored_gov_spec
        gov_res = solve_min_cut_verified(restored_spec, active_failed_roots)
        resilience_ok = gov_res.kappa is None or gov_res.kappa >= self.k_min
        epoch_advanced = (
            type(new_epoch) is int and self.state.e_lock is not None
            and new_epoch > self.state.e_lock and new_epoch >= self.state.epoch
        )
        unavailable_creds = (self.state.retired_creds | self.state.compromised_creds
                             | self.state.active_creds | self.state.exposed_l1_credentials)
        no_retired_reenable = bool(new_cred) and new_cred not in unavailable_creds

        checks = {
            "TrustedRecovery": trusted_recovery is True,
            "epoch_gt_elock": epoch_advanced,
            "RevocationComplete": revocation_complete is True,
            "ReplacementValid": replacement_valid is True and no_retired_reenable,
            "ContinuityValid": continuity_valid is True,
            "kappa_gov_ge_kmin": resilience_ok,
            "kappa_gov_actual": gov_res.kappa,
        }
        all_ok = all(
            checks[k]
            for k in (
                "TrustedRecovery",
                "epoch_gt_elock",
                "RevocationComplete",
                "ReplacementValid",
                "ContinuityValid",
                "kappa_gov_ge_kmin",
            )
        )
        if not all_ok:
            self.log.append({"event": "release_denied", "t": self.state.t, "checks": checks})
            return False, checks

        # Commit recovery atomically
        for c in list(self.state.compromised_creds):
            self.state.active_creds.discard(c)
            self.state.retired_creds.add(c)
        self.state.compromised_creds.clear()
        self.gov_spec = restored_spec
        self.state.epoch = new_epoch
        self.state.active_creds.add(new_cred)
        self.state.exposure_ticks.setdefault(new_cred, 0)
        self.state.K = 0
        self.state.e_lock = None
        new_digest = f"digest_t{self.state.t}_e{new_epoch}"
        self.state.state_digest = new_digest
        self.state.latest_committed_cp = (self.state.t, new_digest)
        self.log.append({"event": "release_granted", "t": self.state.t, "checks": checks})
        return True, checks


def run_containment_verification_suite(d7_gov_spec: HypergraphSpec) -> Dict[str, Any]:
    """Verify Eq. (C.11a), Eq. (D.6), and Eq. (B.8) across nominal, interrupted, restart, rollback, and L1-bypass scenarios."""
    results: Dict[str, Any] = {}

    # Scenario 1: Compromised cred -> exposure accumulates -> latch K=1 -> interrupted releases rejected -> restart -> valid release
    sm = ContainmentStateMachine(d7_gov_spec, k_min=2)
    sm.inject_compromise("cred_v1", is_l1_key=False)
    af_detected = sm.evaluate_A_f("cred_v1", legit_intent=False)
    sm.tick_exposure(3)
    sm.latch_containment()
    sm.tick_exposure(2)

    # Interrupted recovery attempts (each missing one Eq. (C.11a) conjunct)
    ok_no_epoch, _ = sm.attempt_release(
        new_epoch=1, new_cred="cred_v2", trusted_recovery=True,
        revocation_complete=True, replacement_valid=True, continuity_valid=True,
    )
    ok_no_rev, _ = sm.attempt_release(
        new_epoch=2, new_cred="cred_v2", trusted_recovery=True,
        revocation_complete=False, replacement_valid=True, continuity_valid=True,
    )
    ok_low_cut, _ = sm.attempt_release(
        new_epoch=2, new_cred="cred_v2", trusted_recovery=True,
        revocation_complete=True, replacement_valid=True, continuity_valid=True,
        active_failed_roots=frozenset({"d_host_1", "d_host_2"}),  # drops D7 gov cut from 3 to 1 < k_min=2
    )

    # Crash/restart mid-recovery
    sm.simulate_restart()
    persisted_after_restart = (sm.state.K == 1 and sm.state.e_lock == 1)

    # Valid release
    ok_valid, valid_checks = sm.attempt_release(
        new_epoch=2, new_cred="cred_v2", trusted_recovery=True,
        revocation_complete=True, replacement_valid=True, continuity_valid=True,
        active_failed_roots=frozenset({"d_host_1"}),  # D7 residual cut = 2 >= k_min=2
    )

    # Eq. (B.8) downgrade & epoch regression rejections after release
    ok_ep_reg, msg_ep_reg = sm.attempt_policy_update(new_epoch=1, enable_cred="cred_v3")
    ok_ret_reenable, msg_ret_reenable = sm.attempt_policy_update(new_epoch=3, enable_cred="cred_v1")

    # Eq. (D.6) RestoreValid rollback rejection (t < t_CP), exact match, and valid forward history
    t_cp, h_cp = sm.state.latest_committed_cp
    rv_rollback = sm.restore_valid(candidate_t=t_cp - 1, candidate_digest="old", cert_valid=True, history_valid=True)
    rv_exact = sm.restore_valid(candidate_t=t_cp, candidate_digest=h_cp, cert_valid=True, history_valid=False)
    rv_bad_digest = sm.restore_valid(candidate_t=t_cp, candidate_digest="wrong", cert_valid=True, history_valid=True)
    rv_forward = sm.restore_valid(candidate_t=t_cp + 1, candidate_digest="next", cert_valid=True, history_valid=True)
    rv_bad_cert = sm.restore_valid(candidate_t=t_cp, candidate_digest=h_cp, cert_valid=False, history_valid=True)

    # Scenario 2: Layer-1 key compromise -> ContValid == False (Prop. B.6)
    sm_l1 = ContainmentStateMachine(d7_gov_spec, k_min=2)
    sm_l1.inject_compromise("l1_key_a", is_l1_key=True)
    sm_l1.latch_containment()
    l1_cont_valid = sm_l1.cont_valid()

    results = {
        "A_f_detected_under_unintended_credential": af_detected,
        "exposure_X_a_cred_v1_ticks": sm.state.exposure_ticks["cred_v1"],
        "interrupted_no_epoch_rejected": (not ok_no_epoch),
        "interrupted_no_revocation_rejected": (not ok_no_rev),
        "interrupted_insufficient_residual_cut_rejected": (not ok_low_cut),
        "containment_persisted_across_restart": persisted_after_restart,
        "valid_release_granted": ok_valid,
        "valid_release_checks": valid_checks,
        "eq_B8_epoch_regression_rejected": (not ok_ep_reg and msg_ep_reg == "REJECTED_EPOCH_REGRESSION_EQ_B8"),
        "eq_B8_retired_primitive_reenable_rejected": (not ok_ret_reenable and msg_ret_reenable == "REJECTED_RETIRED_PRIMITIVE_DOWNGRADE_EQ_B8"),
        "eq_D6_rollback_t_lt_tCP_rejected": (not rv_rollback),
        "eq_D6_exact_t_eq_tCP_accepted": rv_exact,
        "eq_D6_wrong_digest_rejected": (not rv_bad_digest),
        "eq_D6_forward_valid_history_accepted": rv_forward,
        "eq_D6_invalid_cert_rejected": (not rv_bad_cert),
        "prop_B6_L1_bypass_invalidates_ContValid": (not l1_cont_valid),
        "trace_log": sm.log,
    }
    return results


# =============================================================================
# 6. Genuine UTXO-Level Exposure & Exact Adaptive Migration DP (J1, J2, J3)
# =============================================================================

@dataclass(frozen=True)
class StageUTXO:
    """Unique UTXO with exact integer satoshis, script dependencies, and confirmation stage."""

    utxo_id: str
    value_sats: int
    migration_weight: int  # block/fee-budget capacity units required to sweep
    controlling_credentials: Tuple[str, ...]
    pre_script_type: str
    post_script_type: str
    pre_l1_roots: FrozenSet[str]  # roots whose simultaneous break/cover enables direct L1 spend before confirmation
    post_l1_targets: Tuple[FrozenSet[str], ...]  # L1 targets after confirmed migration
    authorized_stage: Optional[int]
    confirmed_stage: Optional[int]  # RecoveryAuthorized != RecoveryConfirmed
    # None retains the legacy fixture assumption that every governance target can spend this output.
    spend_governance_targets: Optional[Tuple[FrozenSet[str], ...]] = None

    def __post_init__(self) -> None:
        if type(self.value_sats) is not int or not self.utxo_id:
            raise ValueError("UTXO identity and integer satoshis required")
        if type(self.migration_weight) is not int or self.migration_weight <= 0:
            raise ValueError("Migration weight must be positive integer")
        if len(set(self.controlling_credentials)) != len(self.controlling_credentials):
            raise ValueError("Duplicate controlling credential")
        for stage in (self.authorized_stage, self.confirmed_stage):
            if stage is not None and (type(stage) is not int or stage < 0):
                raise ValueError("Invalid migration stage")
        if self.confirmed_stage is not None and (self.authorized_stage is None or self.confirmed_stage < self.authorized_stage):
            raise ValueError("Confirmation precedes authorization")
        if not self.pre_l1_roots:
            raise ValueError("Missing pre-migration script roots")
        if self.value_sats < 0 or self.value_sats > BTC_MAX_SUPPLY_SATS:
            raise ValueError(f"UTXO {self.utxo_id}: invalid satoshi amount {self.value_sats}")
        if self.value_sats > IEEE754_MAX_SAFE_INT:
            raise ValueError(f"UTXO {self.utxo_id}: exceeds IEEE 754 safe integer bound")


@dataclass(frozen=True)
class MigrationStageSpec:
    stage_t: int
    dwell_hours: int
    gov_hypergraph: HypergraphSpec
    utxos: Tuple[StageUTXO, ...]


def build_state_augmented_stage_hypergraph(stage: MigrationStageSpec) -> Tuple[HypergraphSpec, Dict[str, HypergraphSpec]]:
    """
    Construct sigma_hat_t (Prop. B.4) by augmenting sigma_t with each UTXO's active L1
    script artifact component(s) based on confirmed_stage (NOT merely authorized_stage).
    Also returns per-UTXO total (gov v L1) hypergraphs for exact Eq. (D.13) evaluation.
    """
    aug_strata = dict(stage.gov_hypergraph.root_strata)
    aug_deps = dict(stage.gov_hypergraph.component_deps)
    aug_targets = list(stage.gov_hypergraph.targets)
    per_utxo_specs: Dict[str, HypergraphSpec] = {}

    for u in stage.utxos:
        if u.utxo_id in per_utxo_specs:
            raise ValueError(f"Duplicate UTXO ID '{u.utxo_id}' in stage {stage.stage_t}")
        is_confirmed = (u.confirmed_stage is not None and stage.stage_t >= u.confirmed_stage)
        u_strata = dict(stage.gov_hypergraph.root_strata)
        u_deps = dict(stage.gov_hypergraph.component_deps)
        gov_targets = stage.gov_hypergraph.targets if u.spend_governance_targets is None else u.spend_governance_targets
        if any(target not in stage.gov_hypergraph.targets for target in gov_targets):
            raise ValueError("Per-output spend targets must be declared in the stage governance graph")
        u_targets = list(gov_targets)

        if not is_confirmed:
            # Unconfirmed UTXO remains encumbered under pre-migration script roots
            pre_components = set()
            for index, r in enumerate(sorted(u.pre_l1_roots)):
                cname = f"utxo_pre_{u.utxo_id}_{index}"
                if cname in aug_deps:
                    raise ValueError("UTXO component identifier collision")
                pre_components.add(cname)
                if r not in aug_strata:
                    aug_strata[r] = "math"
                if r not in u_strata:
                    u_strata[r] = "math"
                aug_deps[cname] = frozenset({r})
                u_deps[cname] = frozenset({r})
            t_set = frozenset(pre_components)
            aug_targets.append(t_set)
            u_targets.append(t_set)
        else:
            # Confirmed UTXO encumbered under post-migration L1 targets (e.g., 3-family PQ)
            if not u.post_l1_targets:
                raise ValueError("Confirmed output requires declared post-migration spending targets")
            for t_post in u.post_l1_targets:
                for comp in t_post:
                    if comp not in stage.gov_hypergraph.component_deps:
                        raise ValueError(f"Post-migration L1 target component '{comp}' missing from stage {stage.stage_t}")
                aug_targets.append(t_post)
                u_targets.append(t_post)

        per_utxo_specs[u.utxo_id] = HypergraphSpec(
            name=f"{stage.gov_hypergraph.name}::utxo_{u.utxo_id}",
            root_strata=u_strata,
            component_deps=u_deps,
            targets=tuple(dict.fromkeys(u_targets)),
            reductions=stage.gov_hypergraph.reductions,
        )

    sigma_hat = HypergraphSpec(
        name=f"{stage.gov_hypergraph.name}::state_augmented",
        root_strata=aug_strata,
        component_deps=aug_deps,
        targets=tuple(dict.fromkeys(aug_targets)),
        reductions=stage.gov_hypergraph.reductions,
    )
    return sigma_hat, per_utxo_specs


def solve_exact_adaptive_migration(
    name: str,
    stages: Sequence[MigrationStageSpec],
    *,
    budget_b: int,
    k_target: int,
    remediable_strata: FrozenSet[str] = frozenset({"infra", "auth"}),
    verified_remediations: Optional[Dict[int, FrozenSet[str]]] = None,
    acquisition_rate_beta: Optional[int] = None,
    restricted_static_family: Optional[Sequence[FrozenSet[str]]] = None,
    verify_bruteforce_if_small: bool = True,
) -> Dict[str, Any]:
    """
    Exact DP over all admissible adaptive failure trajectories F = (F(0),...,F(T))
    satisfying |F(t)| <= b, Eq. (C.4) mathematical irreversibility, and optional
    acquisition rate beta. Exports exact optimizing adversarial witness trajectories
    for J1, J2, and J3 (in exact integer satoshi-hours) and compares unique UTXO
    exposure vs. credential-weighted exposure index (p. 62).
    """
    if len(stages) < 2 or type(budget_b) is not int or budget_b < 0 or type(k_target) is not int or k_target < 1:
        raise ValueError("Invalid migration horizon, budget or resilience target")
    if acquisition_rate_beta is not None and (type(acquisition_rate_beta) is not int or acquisition_rate_beta < 0):
        raise ValueError("Invalid acquisition rate")
    for i, st in enumerate(stages):
        if type(st.stage_t) is not int or st.stage_t != i or type(st.dwell_hours) is not int or st.dwell_hours < 0:
            raise ValueError("Stages must be consecutive with nonnegative integer dwell")
    if not any(st.dwell_hours for st in stages):
        raise ValueError("Migration requires positive elapsed duration")
    if not remediable_strata <= {"infra", "auth"}:
        raise ValueError("Only infrastructure and authority roots permit modeled remediation")

    # Build unified root universe and stage-augmented hypergraphs
    all_root_strata: Dict[str, str] = {}
    sigma_hats: List[HypergraphSpec] = []
    per_stage_utxo_specs: List[Dict[str, HypergraphSpec]] = []

    for st in stages:
        s_hat, u_specs = build_state_augmented_stage_hypergraph(st)
        sigma_hats.append(s_hat)
        per_stage_utxo_specs.append(u_specs)
        if any(r in all_root_strata and all_root_strata[r] != st for r, st in s_hat.root_strata.items()):
            raise ValueError("Root stratum changed across stages")
        all_root_strata.update(s_hat.root_strata)

    all_roots = sorted(all_root_strata.keys())
    remediable_roots = frozenset(r for r, s in all_root_strata.items() if s in remediable_strata)
    remediations = {} if verified_remediations is None else verified_remediations
    for stage_t, roots in remediations.items():
        if type(stage_t) is not int or not 1 <= stage_t < len(stages) or not roots <= remediable_roots:
            raise ValueError("Remediation requires eligible roots and a valid incoming stage")

    # Bound this exact implementation before constructing the quadratic transition space.
    state_count = sum(math.comb(len(all_roots), sz) for sz in range(min(budget_b, len(all_roots)) + 1))
    if state_count > 2_000:
        raise ValueError(f"Exact migration search exceeds the 2000-state limit ({state_count}); search not run")
    # Full budget family U_b = {F <= R : |F| <= b}
    u_b: List[FrozenSet[str]] = [
        frozenset(comb)
        for sz in range(0, min(budget_b, len(all_roots)) + 1)
        for comb in itertools.combinations(all_roots, sz)
    ]
    static_family: List[FrozenSet[str]] = (
        list(restricted_static_family) if restricted_static_family is not None else u_b
    )

    if not static_family or any(f not in u_b for f in static_family):
        raise ValueError("Static family must be nonempty and within the compromise budget")
    # Precompute stagewise snapshot cuts, augmented cuts, and unique/credential-weighted UTXO exposure
    t_len = len(stages)
    snap_cuts: List[Dict[FrozenSet[str], int]] = [{} for _ in range(t_len)]
    aug_cuts: List[Dict[FrozenSet[str], int]] = [{} for _ in range(t_len)]
    v_exp_sats: List[Dict[FrozenSet[str], int]] = [{} for _ in range(t_len)]
    cred_idx_sats: List[Dict[FrozenSet[str], int]] = [{} for _ in range(t_len)]
    exposed_ids: List[Dict[FrozenSet[str], List[str]]] = [{} for _ in range(t_len)]

    for t, st in enumerate(stages):
        # Validate total UTXO inventory uniqueness & BTC max supply bound
        total_sats = sum(u.value_sats for u in st.utxos)
        if total_sats > BTC_MAX_SUPPLY_SATS:
            raise ValueError(f"Stage {t} total supply {total_sats} exceeds 21M BTC")

        s_hat = sigma_hats[t]
        u_specs = per_stage_utxo_specs[t]
        for f_set in u_b:
            f_snap = f_set & frozenset(st.gov_hypergraph.root_strata.keys())
            f_aug = f_set & frozenset(s_hat.root_strata.keys())
            k_snap = solve_min_cut_verified(st.gov_hypergraph, f_snap).kappa
            k_aug = solve_min_cut_verified(s_hat, f_aug).kappa
            snap_cuts[t][f_set] = math.inf if k_snap is None else k_snap
            aug_cuts[t][f_set] = math.inf if k_aug is None else k_aug

            unique_sum = 0
            cred_sum = 0
            exposed_ids[t][f_set] = []
            for u in st.utxos:
                u_sp = u_specs[u.utxo_id]
                f_u = f_set & frozenset(u_sp.root_strata.keys())
                k_u = solve_min_cut_verified(u_sp, f_u).kappa
                k_u_val = math.inf if k_u is None else k_u
                if k_u_val < k_target:
                    exposed_ids[t][f_set].append(u.utxo_id)
                    unique_sum += u.value_sats
                    cred_sum += u.value_sats * len(u.controlling_credentials)
            v_exp_sats[t][f_set] = unique_sum
            cred_idx_sats[t][f_set] = cred_sum

    # Admissible transitions F_prev -> F_curr (Eq. (C.4) + remediation + acquisition rate)
    adj_prev: Dict[FrozenSet[str], List[FrozenSet[str]]] = {f: [] for f in u_b}
    for f_curr in u_b:
        for f_prev in u_b:
            if acquisition_rate_beta is None or len(f_curr - f_prev) <= acquisition_rate_beta:
                adj_prev[f_curr].append(f_prev)

    # Static objectives over static_family
    best_j1_stat_val: Optional[int] = None
    best_j1_stat_f: FrozenSet[str] = frozenset()
    best_j1_snap_val: Optional[int] = None
    best_j2_stat_val = -1
    best_j2_stat_f: FrozenSet[str] = frozenset()
    best_j3_stat_val = -1
    best_j3_stat_f: FrozenSet[str] = frozenset()
    best_cred_stat_val = -1

    for f_set in static_family:
        j1_s = min(aug_cuts[t][f_set] for t in range(1, t_len))
        j1_sn = min(snap_cuts[t][f_set] for t in range(1, t_len))
        if best_j1_stat_val is None or j1_s < best_j1_stat_val:
            best_j1_stat_val = j1_s
            best_j1_stat_f = f_set
        if best_j1_snap_val is None or j1_sn < best_j1_snap_val:
            best_j1_snap_val = j1_sn

        j2_s = sum(stages[t].dwell_hours for t in range(t_len) if aug_cuts[t][f_set] < k_target)
        if j2_s > best_j2_stat_val:
            best_j2_stat_val = j2_s
            best_j2_stat_f = f_set

        j3_s = sum(stages[t].dwell_hours * v_exp_sats[t][f_set] for t in range(t_len))
        if j3_s > best_j3_stat_val:
            best_j3_stat_val = j3_s
            best_j3_stat_f = f_set

        c_s = sum(stages[t].dwell_hours * cred_idx_sats[t][f_set] for t in range(t_len))
        if c_s > best_cred_stat_val:
            best_cred_stat_val = c_s

    # Exact Adaptive DP for J1_adapt (Eq. (C.5): min_{1 <= t <= T})
    INF = math.inf
    dp1: List[Dict[FrozenSet[str], int]] = [{} for _ in range(t_len)]
    bp1: List[Dict[FrozenSet[str], Optional[FrozenSet[str]]]] = [{} for _ in range(t_len)]
    for f0 in u_b:
        dp1[0][f0] = INF
        bp1[0][f0] = None
    for t in range(1, t_len):
        for f_curr in u_b:
            best_p = min(
                (f_prev for f_prev in adj_prev[f_curr] if f_prev - f_curr <= remediations.get(t, frozenset())),
                key=dp1[t - 1].__getitem__,
            )
            dp1[t][f_curr] = min(dp1[t - 1][best_p], aug_cuts[t][f_curr])
            bp1[t][f_curr] = best_p

    end_f1 = min(u_b, key=lambda f: dp1[t_len - 1][f])
    j1_adapt_val = dp1[t_len - 1][end_f1]
    traj_j1: List[List[str]] = []
    cur: Optional[FrozenSet[str]] = end_f1
    for t in range(t_len - 1, -1, -1):
        assert cur is not None
        traj_j1.append(sorted(cur))
        cur = bp1[t][cur]
    traj_j1.reverse()

    # Exact Adaptive DP for J2_adapt (Eq. (C.6): sum_{t=0..T})
    dp2: List[Dict[FrozenSet[str], int]] = [{} for _ in range(t_len)]
    bp2: List[Dict[FrozenSet[str], Optional[FrozenSet[str]]]] = [{} for _ in range(t_len)]
    for f0 in u_b:
        dp2[0][f0] = stages[0].dwell_hours if aug_cuts[0][f0] < k_target else 0
        bp2[0][f0] = None
    for t in range(1, t_len):
        for f_curr in u_b:
            inc = stages[t].dwell_hours if aug_cuts[t][f_curr] < k_target else 0
            best_v = -1
            best_p = None
            for f_prev in adj_prev[f_curr]:
                if not f_prev - f_curr <= remediations.get(t, frozenset()):
                    continue
                cand = dp2[t - 1][f_prev] + inc
                if cand > best_v:
                    best_v = cand
                    best_p = f_prev
            dp2[t][f_curr] = best_v
            bp2[t][f_curr] = best_p

    end_f2 = max(u_b, key=lambda f: dp2[t_len - 1][f])
    j2_adapt_val = dp2[t_len - 1][end_f2]
    traj_j2: List[List[str]] = []
    cur = end_f2
    for t in range(t_len - 1, -1, -1):
        assert cur is not None
        traj_j2.append(sorted(cur))
        cur = bp2[t][cur]
    traj_j2.reverse()

    # Exact Adaptive DP for J3 (Eq. (D.14): exact integer satoshi-hours)
    dp3: List[Dict[FrozenSet[str], int]] = [{} for _ in range(t_len)]
    bp3: List[Dict[FrozenSet[str], Optional[FrozenSet[str]]]] = [{} for _ in range(t_len)]
    for f0 in u_b:
        dp3[0][f0] = stages[0].dwell_hours * v_exp_sats[0][f0]
        bp3[0][f0] = None
    for t in range(1, t_len):
        for f_curr in u_b:
            inc = stages[t].dwell_hours * v_exp_sats[t][f_curr]
            best_v = -1
            best_p = None
            for f_prev in adj_prev[f_curr]:
                if not f_prev - f_curr <= remediations.get(t, frozenset()):
                    continue
                cand = dp3[t - 1][f_prev] + inc
                if cand > best_v:
                    best_v = cand
                    best_p = f_prev
            dp3[t][f_curr] = best_v
            bp3[t][f_curr] = best_p

    end_f3 = max(u_b, key=lambda f: dp3[t_len - 1][f])
    j3_adapt_sats_h = dp3[t_len - 1][end_f3]
    traj_j3: List[List[str]] = []
    cur = end_f3
    for t in range(t_len - 1, -1, -1):
        assert cur is not None
        traj_j3.append(sorted(cur))
        cur = bp3[t][cur]
    traj_j3.reverse()

    # Optional brute-force trajectory cross-check on small state spaces
    bruteforce_checked = False
    if verify_bruteforce_if_small and (len(u_b) ** t_len) <= 15_000:
        bf_j1 = INF
        bf_j2 = -1
        bf_j3 = -1

        def dfs(t_idx: int, f_cur: FrozenSet[str], cur_j1: int, cur_j2: int, cur_j3: int) -> None:
            nonlocal bf_j1, bf_j2, bf_j3
            if t_idx == t_len - 1:
                bf_j1 = min(bf_j1, cur_j1)
                bf_j2 = max(bf_j2, cur_j2)
                bf_j3 = max(bf_j3, cur_j3)
                return
            nxt_t = t_idx + 1
            for f_nxt in u_b:
                if not f_cur - f_nxt <= remediations.get(nxt_t, frozenset()):
                    continue
                if acquisition_rate_beta is not None and len(f_nxt - f_cur) > acquisition_rate_beta:
                    continue
                dfs(
                    nxt_t,
                    f_nxt,
                    min(cur_j1, aug_cuts[nxt_t][f_nxt]),
                    cur_j2 + (stages[nxt_t].dwell_hours if aug_cuts[nxt_t][f_nxt] < k_target else 0),
                    cur_j3 + stages[nxt_t].dwell_hours * v_exp_sats[nxt_t][f_nxt],
                )

        for f0 in u_b:
            dfs(
                0,
                f0,
                INF,
                stages[0].dwell_hours if aug_cuts[0][f0] < k_target else 0,
                stages[0].dwell_hours * v_exp_sats[0][f0],
            )
        if (bf_j1, bf_j2, bf_j3) != (j1_adapt_val, j2_adapt_val, j3_adapt_sats_h):
            raise RuntimeError(
                f"DP vs BruteForce mismatch on '{name}': DP={(j1_adapt_val, j2_adapt_val, j3_adapt_sats_h)} "
                f"vs BF={(bf_j1, bf_j2, bf_j3)}"
            )
        bruteforce_checked = True

    # Proposition C.3 theoretical upper bound check (Eq. (C.7a)-(C.7b))
    baseline_k_t = [aug_cuts[t][frozenset()] for t in range(t_len)]
    prop_c3_floor = min(max(0, k - budget_b) for k in baseline_k_t[1:])
    prop_c3_j2_upper = sum(stages[t].dwell_hours for t in range(t_len) if max(0, baseline_k_t[t] - budget_b) < k_target)

    def exported_cut(value: Any) -> Optional[int]:
        return None if value == math.inf else value

    return {
        "scenario": name,
        "cut_encoding": "null represents infinity",
        "scope": "Fixed modeled schedule and declared failure trajectories; migration feasibility is unevaluated.",
        "budget_b": budget_b,
        "k_target": k_target,
        "num_stages": t_len,
        "stage_baseline_augmented_cuts_k_t": [exported_cut(k) for k in baseline_k_t],
        "J1_snapshot_static": exported_cut(best_j1_snap_val),
        "J1_static_augmented": exported_cut(best_j1_stat_val),
        "J1_static_witness_F": sorted(best_j1_stat_f),
        "J1_adapt_augmented": exported_cut(j1_adapt_val),
        "J1_adapt_witness_trajectory": traj_j1,
        "prop_C3_exact_floor_formula": exported_cut(prop_c3_floor),
        "J2_static_hours": best_j2_stat_val,
        "J2_static_witness_F": sorted(best_j2_stat_f),
        "J2_adapt_hours": j2_adapt_val,
        "J2_adapt_witness_trajectory": traj_j2,
        "prop_C3_J2_upper_bound_hours": prop_c3_j2_upper,
        "J3_static_sats_hours": best_j3_stat_val,
        "J3_static_BTC_hours": best_j3_stat_val / 1e8,
        "J3_static_witness_F": sorted(best_j3_stat_f),
        "J3_adapt_sats_hours": j3_adapt_sats_h,
        "J3_adapt_BTC_hours": j3_adapt_sats_h / 1e8,
        "J3_adapt_witness_trajectory": traj_j3,
        "credential_weighted_index_static_BTC_hours": best_cred_stat_val / 1e8,
        "dp_verified_against_bruteforce": bruteforce_checked,
        "adversary_inputs": {"remediable_strata": sorted(remediable_strata), "verified_remediations": {t: sorted(r) for t, r in sorted(remediations.items())}, "acquisition_rate_beta": acquisition_rate_beta, "static_failure_family": [sorted(f) for f in static_family], "stage_failure_family": [sorted(f) for f in u_b]},
        "J3_adapt_exposure_trace": [{"stage_t": t, "F": fs, "exposed_utxo_ids": sorted(exposed_ids[t][frozenset(fs)]), "value_sats": v_exp_sats[t][frozenset(fs)]} for t, fs in enumerate(traj_j3)],
        "stage_utxo_inventories": [
            {
                "stage_t": st.stage_t,
                "dwell_hours": st.dwell_hours,
                "governance_hypergraph": st.gov_hypergraph.to_raw_dict(),
                "state_augmented_hypergraph": sigma_hats[st.stage_t].to_raw_dict(),
                "utxos": [
                    {
                        "utxo_id": u.utxo_id,
                        "value_sats": u.value_sats,
                        "migration_weight": u.migration_weight,
                        "controlling_credentials": list(u.controlling_credentials),
                        "pre_script_type": u.pre_script_type,
                        "post_script_type": u.post_script_type,
                        "pre_l1_roots": sorted(u.pre_l1_roots),
                        "post_l1_targets": [sorted(x) for x in u.post_l1_targets],
                        "spend_governance_targets": None if u.spend_governance_targets is None else [sorted(x) for x in u.spend_governance_targets],
                        "authorized_stage": u.authorized_stage,
                        "confirmed_stage": u.confirmed_stage,
                    }
                    for u in st.utxos
                ],
            }
            for st in stages
        ],
    }


def _make_authorizer_stage_hg(
    stage_name: str,
    active_authorizers: Sequence[Tuple[str, str, str]],  # (comp_id, root_id, stratum)
) -> HypergraphSpec:
    """
    Build stage governance hypergraph where forging spend requires defeating EVERY
    active conjunctive authorizer (matching Table B1, p. 41).
    """
    # Include the full universe of authorizer roots so F trajectories remain well-defined
    root_strata: Dict[str, str] = {
        "a_ECC": "math",
        "a_MLDSA": "math",
        "a_SLHDSA": "math",
        "a_PQ3": "math",
    }
    comp_deps: Dict[str, FrozenSet[str]] = {}
    target_comps: List[str] = []
    for cid, rid, st in active_authorizers:
        root_strata[rid] = st
        comp_deps[cid] = frozenset({rid})
        target_comps.append(cid)
    return HypergraphSpec(
        name=stage_name,
        root_strata=root_strata,
        component_deps=comp_deps,
        targets=(frozenset(target_comps),),
    )


def run_migration_and_utxo_experiments() -> Dict[str, Any]:
    """
    Execute exact adaptive migration & UTXO-level exposure benchmarks:
      1. Example C.1 (p. 49): J1_static=J1_adapt=1, J2_static=1 vs J2_adapt=3.
      2. Table B1 Drop-before-add vs Make-before-break (F={a_ECC}) from stage hypergraphs.
      3. Prop. B.4 Snapshot insufficiency (unswept legacy ECC UTXO).
      4. Unique UTXO vs Credential-weighted double-counting (50 BTC * 24h = 1,200 vs 2,400 BTC-h).
      5. Three UTXO sweep scenarios:
         (a) Largest-first succeeds (uniform weight, heterogeneous value);
         (b) Largest-first provides no improvement (equal value);
         (c) Largest-first performs WORSE than density-optimal (weight-capacity knapsack).
      6. Authorized vs Confirmed migration delay (censorship/congestion gap).
    """
    # 1. Example C.1 (p. 49): K1={{a,b}}, K2={{c,d}}, K3={{e,f}}, a,c,e in infra/auth, b=1, k_target=2
    ex_strata = {"a": "infra", "b": "infra", "c": "auth", "d": "auth", "e": "infra", "f": "auth"}
    ex_stages = [
        MigrationStageSpec(
            0, 0,  # dummy stage 0 with dwell=0 so sum over stages 1..3 matches Example C.1 exactly
            HypergraphSpec("ExC1_t0", ex_strata, {"c1": frozenset({"a"}), "c2": frozenset({"b"})}, (frozenset({"c1", "c2"}),)),
            tuple(),
        ),
        MigrationStageSpec(
            1, 1,
            HypergraphSpec("ExC1_t1", ex_strata, {"c1": frozenset({"a"}), "c2": frozenset({"b"})}, (frozenset({"c1", "c2"}),)),
            tuple(),
        ),
        MigrationStageSpec(
            2, 1,
            HypergraphSpec("ExC1_t2", ex_strata, {"c3": frozenset({"c"}), "c4": frozenset({"d"})}, (frozenset({"c3", "c4"}),)),
            tuple(),
        ),
        MigrationStageSpec(
            3, 1,
            HypergraphSpec("ExC1_t3", ex_strata, {"c5": frozenset({"e"}), "c6": frozenset({"f"})}, (frozenset({"c5", "c6"}),)),
            tuple(),
        ),
    ]
    ex_c1_res = solve_exact_adaptive_migration(
        "Example_C1_Rotating_Clutters", ex_stages, budget_b=1, k_target=2,
        verified_remediations={2: frozenset({"a"}), 3: frozenset({"c"})},
    )

    # Helper for Make-Before-Break governance hypergraphs (Table B1)
    mbb_hgs = [
        _make_authorizer_stage_hg("MBB_t0", [("auth_ECC", "a_ECC", "math"), ("auth_ML", "a_MLDSA", "math")]),
        _make_authorizer_stage_hg("MBB_t1", [("auth_ECC", "a_ECC", "math"), ("auth_ML", "a_MLDSA", "math"), ("auth_SLH", "a_SLHDSA", "math")]),
        _make_authorizer_stage_hg("MBB_t2", [("auth_ML", "a_MLDSA", "math"), ("auth_SLH", "a_SLHDSA", "math")]),
        _make_authorizer_stage_hg("MBB_t3", [("auth_PQ3", "a_PQ3", "math"), ("auth_ML", "a_MLDSA", "math"), ("auth_SLH", "a_SLHDSA", "math")]),
        _make_authorizer_stage_hg("MBB_t4", [("auth_PQ3", "a_PQ3", "math"), ("auth_ML", "a_MLDSA", "math"), ("auth_SLH", "a_SLHDSA", "math")]),
    ]
    dba_hgs = [
        _make_authorizer_stage_hg("DBA_t0", [("auth_ECC", "a_ECC", "math"), ("auth_ML", "a_MLDSA", "math")]),
        _make_authorizer_stage_hg("DBA_t1", [("auth_ECC", "a_ECC", "math")]),
        _make_authorizer_stage_hg("DBA_t2", [("auth_ECC", "a_ECC", "math"), ("auth_ML", "a_MLDSA", "math")]),
        _make_authorizer_stage_hg("DBA_t3", [("auth_SLH", "a_SLHDSA", "math"), ("auth_ML", "a_MLDSA", "math")]),
        _make_authorizer_stage_hg("DBA_t4", [("auth_SLH", "a_SLHDSA", "math"), ("auth_ML", "a_MLDSA", "math")]),
    ]

    f_ecc_only = [frozenset({"a_ECC"})]

    # 2. Table B1 exact reproduction from stage hypergraphs
    table_b1_dba = solve_exact_adaptive_migration(
        "TableB1_DropBeforeAdd_F_ECC",
        [MigrationStageSpec(t, 1, dba_hgs[t], tuple()) for t in range(5)],
        budget_b=1, k_target=2, restricted_static_family=f_ecc_only,
    )
    table_b1_mbb = solve_exact_adaptive_migration(
        "TableB1_MakeBeforeBreak_F_ECC",
        [MigrationStageSpec(t, 1, mbb_hgs[t], tuple()) for t in range(5)],
        budget_b=1, k_target=2, restricted_static_family=f_ecc_only,
    )

    # Helper to build post-migration L1 target matching stage's active PQ authorizers
    def post_target_for(hg: HypergraphSpec) -> Tuple[FrozenSet[str], ...]:
        return hg.targets

    # 3. Unique UTXO vs credential-weighted double counting (p. 62: 50 BTC for 24h -> 1,200 vs 2,400)
    u50_double = StageUTXO(
        utxo_id="u_50btc",
        value_sats=50 * 10**8,
        migration_weight=1,
        controlling_credentials=("cred_A", "cred_B"),  # 2 credentials controlling same 50 BTC
        pre_script_type="p2pkh_exposed",
        post_script_type="stage3_pq_hybrid",
        pre_l1_roots=frozenset({"a_ECC"}),
        post_l1_targets=post_target_for(mbb_hgs[1]),
        authorized_stage=1,
        confirmed_stage=1,  # exposed during stage 0 (24h), safe from stage 1 onward
    )
    double_count_res = solve_exact_adaptive_migration(
        "UniqueUTXO_vs_CredentialDoubleCount_50BTC_24h",
        [
            MigrationStageSpec(0, 24, mbb_hgs[0], (u50_double,)),
            MigrationStageSpec(1, 24, mbb_hgs[1], (u50_double,)),
        ],
        budget_b=1, k_target=2, restricted_static_family=f_ecc_only,
    )

    # 4. Prop. B.4 Snapshot Insufficiency (unswept legacy u1 stays on ECC-only)
    u_legacy = StageUTXO(
        utxo_id="u_legacy_50btc",
        value_sats=50 * 10**8,
        migration_weight=1,
        controlling_credentials=("cred_A",),
        pre_script_type="p2pkh_exposed",
        post_script_type="stage3_pq_hybrid",
        pre_l1_roots=frozenset({"a_ECC"}),
        post_l1_targets=post_target_for(mbb_hgs[1]),
        authorized_stage=None,
        confirmed_stage=None,  # NEVER swept!
    )
    prop_b4_res = solve_exact_adaptive_migration(
        "PropB4_SnapshotInsufficiency_UnsweptLegacyUTXO",
        [MigrationStageSpec(t, 24, mbb_hgs[t], (u_legacy,)) for t in range(5)],
        budget_b=1, k_target=2, restricted_static_family=f_ecc_only,
    )

    # 5a. Sweep Scenario A: Largest-First SUCCEEDS (uniform weight=1, values 50/30/15/5 BTC, 1/stage)
    def make_utxo_set(vals_weights_stages: Sequence[Tuple[str, int, int, int]]) -> Tuple[StageUTXO, ...]:
        out = []
        for uid, btc, wt, c_stage in vals_weights_stages:
            out.append(
                StageUTXO(
                    utxo_id=uid,
                    value_sats=btc * 10**8,
                    migration_weight=wt,
                    controlling_credentials=("cred_A", "cred_B"),
                    pre_script_type="p2wsh_classic",
                    post_script_type="stage3_pq_hybrid",
                    pre_l1_roots=frozenset({"a_ECC"}),
                    post_l1_targets=post_target_for(mbb_hgs[min(c_stage, 4)]),
                    authorized_stage=c_stage,
                    confirmed_stage=c_stage,
                )
            )
        return tuple(out)

    # Note: to keep post_l1_targets valid at every stage t >= c_stage, use stage-consistent MBB targets
    # Build uniform 3-stage PQ-ready governance for clean sweep comparison (t=0 initial ECC^MLDSA, t=1..4 MBB >= 2)
    def make_sweep_stages(plan: Sequence[Tuple[str, int, int, Optional[int], Optional[int]]]) -> List[MigrationStageSpec]:
        res_stages: List[MigrationStageSpec] = []
        for t in range(5):
            hg = mbb_hgs[t]
            st_utxos = tuple(
                StageUTXO(
                    utxo_id=uid,
                    value_sats=btc * 10**8,
                    migration_weight=wt,
                    controlling_credentials=("cred_A", "cred_B"),
                    pre_script_type="p2wsh_classic",
                    post_script_type="stage3_pq_hybrid",
                    pre_l1_roots=frozenset({"a_ECC"}),
                    post_l1_targets=hg.targets,
                    authorized_stage=auth_s,
                    confirmed_stage=conf_s,
                )
                for uid, btc, wt, auth_s, conf_s in plan
            )
            res_stages.append(MigrationStageSpec(t, 24, hg, st_utxos))
        return res_stages

    # Scenario 5a: Largest-first wins (50,30,15,5 BTC; 1 UTXO per stage)
    s5a_largest = solve_exact_adaptive_migration(
        "Sweep5a_LargestFirst_Wins",
        make_sweep_stages([("u1", 50, 1, 1, 1), ("u2", 30, 1, 2, 2), ("u3", 15, 1, 3, 3), ("u4", 5, 1, 4, 4)]),
        budget_b=1, k_target=2, restricted_static_family=f_ecc_only,
    )
    s5a_smallest = solve_exact_adaptive_migration(
        "Sweep5a_SmallestFirst_Baseline",
        make_sweep_stages([("u1", 50, 1, 4, 4), ("u2", 30, 1, 3, 3), ("u3", 15, 1, 2, 2), ("u4", 5, 1, 1, 1)]),
        budget_b=1, k_target=2, restricted_static_family=f_ecc_only,
    )

    # Scenario 5b: Largest-first provides NO improvement (3 equal 30 BTC UTXOs)
    s5b_largest = solve_exact_adaptive_migration(
        "Sweep5b_EqualValue_LargestFirst",
        make_sweep_stages([("u1", 30, 1, 1, 1), ("u2", 30, 1, 2, 2), ("u3", 30, 1, 3, 3)]),
        budget_b=1, k_target=2, restricted_static_family=f_ecc_only,
    )
    s5b_alt = solve_exact_adaptive_migration(
        "Sweep5b_EqualValue_ReverseOrder",
        make_sweep_stages([("u1", 30, 1, 3, 3), ("u2", 30, 1, 2, 2), ("u3", 30, 1, 1, 1)]),
        budget_b=1, k_target=2, restricted_static_family=f_ecc_only,
    )

    # Scenario 5c: Largest-first performs WORSE than value-density optimal under block-weight capacity=2/stage
    # u_big = 40 BTC (weight=2), u_m1 = 30 BTC (weight=1), u_m2 = 25 BTC (weight=1)
    # Largest-first sweeps u_big (40 BTC) at t=1, then u_m1+u_m2 (55 BTC) at t=2 -> J3 = 24*(95 + 55) = 3,600 BTC-h
    # Density-optimal sweeps u_m1+u_m2 (55 BTC) at t=1, then u_big (40 BTC) at t=2 -> J3 = 24*(95 + 40) = 3,240 BTC-h
    s5c_largest_worse = solve_exact_adaptive_migration(
        "Sweep5c_KnapsackCapacity2_LargestFirst_WORSE",
        make_sweep_stages([("u_big", 40, 2, 1, 1), ("u_m1", 30, 1, 2, 2), ("u_m2", 25, 1, 2, 2)]),
        budget_b=1, k_target=2, restricted_static_family=f_ecc_only,
    )
    s5c_density_opt = solve_exact_adaptive_migration(
        "Sweep5c_KnapsackCapacity2_DensityOptimal_BETTER",
        make_sweep_stages([("u_big", 40, 2, 2, 2), ("u_m1", 30, 1, 1, 1), ("u_m2", 25, 1, 1, 1)]),
        budget_b=1, k_target=2, restricted_static_family=f_ecc_only,
    )

    # Scenario 6: Authorized (t=1) vs Confirmed (t=3) confirmation delay (RecoveryAuthorized != RecoveryConfirmed)
    s6_delayed_conf = solve_exact_adaptive_migration(
        "Sweep6_AuthorizedStage1_ConfirmedStage3_CongestionDelay",
        make_sweep_stages([("u_50", 50, 1, 1, 3)]),
        budget_b=1, k_target=2, restricted_static_family=f_ecc_only,
    )
    s6_immediate_conf = solve_exact_adaptive_migration(
        "Sweep6_AuthorizedStage1_ConfirmedStage1_NoDelay",
        make_sweep_stages([("u_50", 50, 1, 1, 1)]),
        budget_b=1, k_target=2, restricted_static_family=f_ecc_only,
    )

    return {
        "example_C1": ex_c1_res,
        "table_B1_drop_before_add": table_b1_dba,
        "table_B1_make_before_break": table_b1_mbb,
        "unique_vs_credential_double_count": double_count_res,
        "prop_B4_snapshot_insufficiency": prop_b4_res,
        "sweep_5a_largest_first_wins": {"largest_first": s5a_largest, "smallest_first": s5a_smallest},
        "sweep_5b_largest_first_no_improvement": {"largest_first": s5b_largest, "reverse_order": s5b_alt},
        "sweep_5c_largest_first_performs_worse": {"largest_first": s5c_largest_worse, "density_optimal": s5c_density_opt},
        "sweep_6_authorized_vs_confirmed_delay": {"delayed_confirmation": s6_delayed_conf, "immediate_confirmation": s6_immediate_conf},
    }


# =============================================================================
# 7. All Eight Eq. (D.12) Acceptance Predicates (No Preset Flags, Correction 10)
# =============================================================================

@dataclass(frozen=True)
class OperationalEvidenceBundle:
    """Explicit external/operational evidence inputs for Eq. (D.12) evaluation."""

    external_rats_attestation_verified: Optional[bool]  # None = UNKNOWN
    external_inventory_audit_complete: Optional[bool]   # None = UNKNOWN
    c_unk_components: FrozenSet[str]
    temporal_migration_verified: Optional[bool]
    containment_recovery_verified: Optional[bool]
    j3_measured_sats_hours: Optional[int]
    j3_max_budget_sats_hours: int
    k_min: int = 2
    budget_b: int = 1
    l_min: int = 2
    stratum_minimums: Dict[str, int] = field(default_factory=dict)


def evaluate_eq_D12_envelope(
    arch: ArchitectureTopology,
    arch_cuts: Dict[str, Any],
    evidence: OperationalEvidenceBundle,
) -> Dict[str, Any]:
    """
    Evaluate all 8 Eq. (D.12) predicates strictly from mathematical and evidentiary inputs.
    Missing operational evidence produces UNKNOWN_OR_NOT_ESTABLISHED -> NOT_ESTABLISHED.
    """
    for value, minimum in ((evidence.k_min, 1), (evidence.l_min, 1),
                           (evidence.budget_b, 0), (evidence.j3_max_budget_sats_hours, 0)):
        if type(value) is not int or value < minimum:
            raise ValueError("Invalid acceptance-envelope threshold or budget")
    j3 = evidence.j3_measured_sats_hours
    if j3 is not None and (type(j3) is not int or j3 < 0):
        raise ValueError("J3 evidence must be a nonnegative integer satoshi-hour value")
    actual_cuts = evaluate_architecture_cuts(arch)
    if arch_cuts != actual_cuts:
        raise ValueError("Acceptance requires baseline cuts recomputed for this architecture")
    k_req = evidence.k_min + evidence.budget_b

    # 1. StructuralSafe: all declared paths and any explicitly applicable stratum requirements.
    k_tot = actual_cuts["kappa_total"]
    for stratum, minimum in evidence.stratum_minimums.items():
        if stratum not in STRATA or type(minimum) is not int or minimum < 1:
            raise ValueError("Invalid required stratum floor")
    stratum_ok = all(
        actual_cuts["stratum_vector_total"][stratum] is None
        or actual_cuts["stratum_vector_total"][stratum] >= minimum
        for stratum, minimum in evidence.stratum_minimums.items()
    )
    p1_struct = Verdict.SATISFIED if (k_tot is None or k_tot >= k_req) and stratum_ok else Verdict.VIOLATED

    # 2. A failing declared path is decisive. Passing fixture cuts do not establish path
    # coverage, outage propagation, Byzantine acceptance semantics or progress.
    a_cuts = actual_cuts["availability_cuts"]
    p2_avail = (
        Verdict.VIOLATED if arch.outage_component_deps is not None and any(
            entry["kappa_L"] is not None and entry["kappa_L"] < evidence.l_min
            for entry in a_cuts.values()
        ) else Verdict.UNKNOWN_OR_NOT_ESTABLISHED
    )

    # 3. Eq. (D.4) and Prop. C.2(ii) supply arithmetic constraints only.
    qp = arch.quorum_params
    f, n, qw, qr, gov_n, gov_q = (qp[key] for key in ("f", "N", "q_W", "q_R", "gov_N", "gov_q"))
    valid_sizes = (
        all(type(i) is int for i in (f, n, qw, qr, gov_n, gov_q))
        and f >= 0 and min(n, qw, qr, gov_n, gov_q) >= 1
    )
    gov_ok = valid_sizes and 2 * gov_q - gov_n > f and gov_q <= gov_n - f and gov_n >= 3 * f + 1
    wit_ok = valid_sizes and qw + qr >= n + f + 1 and qw <= n - f and qr <= n - f
    p3_quorum = Verdict.UNKNOWN_OR_NOT_ESTABLISHED if gov_ok and wit_ok else Verdict.VIOLATED

    # 4. Count distinct devices with explicit fixture checks. Key enrollment, anchor
    # trust, authorizing membership and attestation provenance remain open obligations.
    valid_hsms = {
        h["hsm_id"] for h in arch.hsm_specs
        if h.get("hsm_id")
        and all(h.get(key) is True for key in (
            "attestation_valid", "fresh", "firmware_approved", "key_bound", "epoch_valid",
            "not_revoked", "key_lifecycle_ok", "supports_secp256k1_and_pq",
        ))
        and type(h.get("age_sec")) is int and type(h.get("max_age_sec")) is int
        and 0 <= h["age_sec"] <= h["max_age_sec"]
    }
    p4_hw = (
        Verdict.VIOLATED if (valid_sizes and len(valid_hsms) < gov_q)
        or evidence.external_rats_attestation_verified is False
        else Verdict.UNKNOWN_OR_NOT_ESTABLISHED
    )

    # 5. Evaluate both the bound and audit condition for the baseline query.
    unified = arch.unified_hypergraph()
    unc_eval = evaluate_open_world_uncertainty(unified, evidence.c_unk_components)
    lower = unc_eval["kappa_under_lower"]
    # A failure set violates C.10a precisely when it can cover the components
    # remaining after C_unk is removed from each target.
    if not unc_eval["eq_C10a_holds"]:
        unknown_root_completion_cut = 0
    else:
        incomplete_targets = tuple(target - evidence.c_unk_components for target in unified.targets)
        unknown_root_completion_cut = solve_min_cut_verified(replace(unified, targets=incomplete_targets)).kappa
    c10a_holds_under_budget = (
        unknown_root_completion_cut is None or unknown_root_completion_cut > evidence.budget_b
    )
    unc_eval["eq_C10a_holds_for_all_budgeted_failures"] = c10a_holds_under_budget
    if not c10a_holds_under_budget or (lower is not None and lower < k_req):
        p5_uncert = Verdict.VIOLATED
    else:
        p5_uncert = (Verdict.VIOLATED if evidence.external_inventory_audit_complete is False
                     else Verdict.UNKNOWN_OR_NOT_ESTABLISHED)

    # 6–8. Positive caller assertions cannot establish universal trace results. An
    # admitted modeled exceedance is enough to refute a bound; a small sample cannot prove it.
    p6_temp = (Verdict.VIOLATED if evidence.temporal_migration_verified is False
               else Verdict.UNKNOWN_OR_NOT_ESTABLISHED)
    p7_rec = (Verdict.VIOLATED if evidence.containment_recovery_verified is False
              else Verdict.UNKNOWN_OR_NOT_ESTABLISHED)
    p8_exp = (Verdict.VIOLATED if j3 is not None and j3 > evidence.j3_max_budget_sats_hours
              else Verdict.UNKNOWN_OR_NOT_ESTABLISHED)

    predicates = {
        "StructuralSafe": p1_struct.value,
        "AvailabilityValid": p2_avail.value,
        "QuorumValid": p3_quorum.value,
        "HardwareValid": p4_hw.value,
        "UncertaintyBounded": p5_uncert.value,
        "TemporalSafe": p6_temp.value,
        "RecoveryValid": p7_rec.value,
        "ExposureBounded": p8_exp.value,
    }
    combined = kleene_and(
        [p1_struct, p2_avail, p3_quorum, p4_hw, p5_uncert, p6_temp, p7_rec, p8_exp]
    )
    if combined == Verdict.VIOLATED:
        env = EnvelopeVerdict.REJECTED
    elif combined == Verdict.UNKNOWN_OR_NOT_ESTABLISHED:
        env = EnvelopeVerdict.NOT_ESTABLISHED
    else:
        env = EnvelopeVerdict.ACCEPTED_MODELED_ONLY

    return {
        "config_id": arch.config_id,
        "required_baseline_cut": k_req,
        "predicates": predicates,
        "envelope_verdict": env.value,
        "uncertainty_detail": unc_eval,
        "operational_deployment_established": False,  # Always False from modeled simulations
    }


# =============================================================================
# 8. Null Hypothesis Evaluation (H01-H06, p. 63, Correction 12)
# =============================================================================

def evaluate_null_hypotheses(
    ablation_cuts: Dict[str, Dict[str, Any]],
    containment_res: Dict[str, Any],
    witness_res: Dict[str, Any],
    migration_res: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Evaluate H01-H06 strictly against p. 63 manuscript wording.
    Preserves negative results and clearly flags unexecuted/unimplemented tests.
    """
    d0 = ablation_cuts["D0"]
    d1 = ablation_cuts["D1"]
    d3 = ablation_cuts["D3"]
    d4 = ablation_cuts["D4"]

    # H01: adding Plane 1 does not raise the measured baseline cut over D0.
    # NEGATIVE RESULT PRESERVED: D1 still has kappa_total = 1 because HSM/parser/L1 roots remain shared!
    h01_total_raised = (d1["kappa_total"] is not None and d0["kappa_total"] is not None and d1["kappa_total"] > d0["kappa_total"])
    h01_infra_raised = (d1["stratum_vector_gov"]["infra"] > d0["stratum_vector_gov"]["infra"])

    # H02: Plane 2 does not reduce restore-rollback failures.
    n4_q3_row = [r for r in witness_res["exhaustive_quorum_grid"] if (r["N"], r["f"], r["q_W"], r["q_R"]) == (4, 1, 3, 3)][0]
    n3_q2_row = [r for r in witness_res["exhaustive_quorum_grid"] if (r["N"], r["f"], r["q_W"], r["q_R"]) == (3, 1, 2, 2)][0]
    h02_det_improved = (not n3_q2_row["unfiltered_max_exact_all"]) and n4_q3_row["dissemination_eq_C2_exact_all"] and containment_res["eq_D6_rollback_t_lt_tCP_rejected"]

    # H03: Plane 3 does not change the common-mode collapse set (D2 vs D3).
    topologies = build_historical_d0_d6_and_d7()

    def singleton_collapses(config: str) -> Set[Tuple[str, ...]]:
        graph = topologies[config].unified_hypergraph()
        return {(root,) for root in graph.root_strata if graph.is_compromised((root,))}

    d2_w = singleton_collapses("D2")
    d3_w = singleton_collapses("D3")
    h03_changed = (d2_w != d3_w)

    # H04: Plane 4 does not reduce cross-parser disagreement.
    # Requires executing actual Python, Rust, and Node.js parsers -> NOT ESTABLISHED in standalone Python script!

    # H05: Plane 5 does not raise the per-family residual cut above that of D4.
    d4_math_ecc = solve_min_cut_verified(
        build_historical_d0_d6_and_d7()["D4"].unified_hypergraph(("spend", "recover", "migrate", "emergency")),
        frozenset({"a_ECC"}),
        frozenset(r for r, s in build_historical_d0_d6_and_d7()["D4"].root_strata.items() if s == "math"),
    ).kappa
    d5_math_ecc = solve_min_cut_verified(
        build_historical_d0_d6_and_d7()["D5"].unified_hypergraph(("spend", "recover", "migrate", "emergency")),
        frozenset({"a_ECC"}),
        frozenset(r for r, s in build_historical_d0_d6_and_d7()["D5"].root_strata.items() if s == "math"),
    ).kappa
    h05_raised = (d5_math_ecc is not None and d4_math_ecc is not None and d5_math_ecc > d4_math_ecc)

    # H06: D6 (Stage III L1 controls) does not reduce J_3 relative to D5 (classical L1).
    j3_unmigrated = migration_res["prop_B4_snapshot_insufficiency"]["J3_adapt_sats_hours"]
    j3_migrated = migration_res["sweep_6_authorized_vs_confirmed_delay"]["immediate_confirmation"]["J3_adapt_sats_hours"]
    h06_reduced = (j3_migrated < j3_unmigrated)

    return {
        "H01": {
            "criterion": "Adding Plane 1 does not raise the measured baseline cut over D0 (deterministic exact cut).",
            "verdict": "NOT_FALSIFIED_ON_KAPPA_TOTAL_NEGATIVE_RESULT_PRESERVED",
            "evidence": {
                "D0_kappa_total": d0["kappa_total"],
                "D1_kappa_total": d1["kappa_total"],
                "total_cut_raised": h01_total_raised,
                "D0_infra_cut": d0["stratum_vector_gov"]["infra"],
                "D1_infra_cut": d1["stratum_vector_gov"]["infra"],
                "infra_stratum_raised": h01_infra_raised,
                "note": "Compare the actual reported cuts; shared HSM/parser/L1 roots can retain kappa_total=1.",
            },
        },
        "H02": {
            "criterion": "Plane 2 does not reduce restore-rollback failures.",
            "verdict": "NOT_ESTABLISHED_DETERMINISTIC_CONTROL_ONLY",
            "evidence": {
                "deterministic_rollback_and_inflation_eliminated_under_A1_A8": h02_det_improved,
                "stochastic_fault_injection_executed": False,
            },
        },
        "H03": {
            "criterion": "Plane 3 does not change the common-mode collapse set (D2 vs D3, deterministic).",
            "verdict": "NOT_ESTABLISHED_RECONSTRUCTED_ABLATION_ONLY",
            "evidence": {
                "reconstructed_singleton_collapse_changed": h03_changed,
                "D2_size1_collapse_set": sorted([list(w) for w in d2_w]),
                "D3_size1_collapse_set": sorted([list(w) for w in d3_w]),
                "removed_roots": sorted([list(w) for w in (d2_w - d3_w)]),
                "note": "Removes d_hsm_shared and d_attest_shared from the size-1 collapse set, while kappa_total remains 1 due to d_parser_shared and a_ECC.",
            },
        },
        "H04": {
            "criterion": "Plane 4 does not reduce cross-parser disagreement.",
            "verdict": "NOT_ESTABLISHED_REQUIRES_MULTI_RUNTIME_PARSER_EXECUTION",
            "evidence": {
                "note": "Standalone Python harness cannot measure live Python/Rust/Node.js parser disagreement; Plane 4 removes modeled d_parser_shared and d_canon_drift roots only.",
                "D3_impl_cut": d3["stratum_vector_gov"]["impl"],
                "D4_impl_cut": d4["stratum_vector_gov"]["impl"],
            },
        },
        "H05": {
            "criterion": "Plane 5 does not raise the per-family residual cut above that of D4 (deterministic).",
            "verdict": "NOT_ESTABLISHED_SINGLE_FAMILY_SUBSET_CONTROL",
            "evidence": {
                "restricted_governance_cut_raised": h05_raised,
                "D4_math_cut_under_ECC_failure": d4_math_ecc,
                "D5_math_cut_under_ECC_failure": d5_math_ecc,
                "note": "Applies to governance paths with 3-family diversity; Layer-1 dominance (Prop. B.6) still caps D5 kappa_total({a_ECC}) at 0.",
            },
        },
        "H06": {
            "criterion": "D6 does not reduce J3 relative to D5.",
            "verdict": "NOT_ESTABLISHED_UNMATCHED_SCENARIOS",
            "evidence": {
                "D5_classical_L1_unmigrated_50BTC_J3_sats_h": j3_unmigrated,
                "StageIII_confirmed_50BTC_J3_sats_h": j3_migrated,
                "stochastic_congestion_reorg_simulation_executed": False,
            },
        },
    }


# =============================================================================
# 9. Full Experimental Suite Driver & Self-Contained JSON Export
# =============================================================================

def compute_self_sha256() -> Optional[str]:
    try:
        data = pathlib.Path(__file__).read_bytes()
        return hashlib.sha256(data).hexdigest()
    except OSError:
        return None


def run_full_validation_suite(seed: int = DEFAULT_RANDOM_SEED) -> Dict[str, Any]:
    topologies = build_historical_d0_d6_and_d7()
    lopo_and_alts = build_leave_one_plane_out_and_alternatives()

    # 1. Incremental ablation D0-D6 (historical) + D7 (revised)
    ablation_cuts: Dict[str, Dict[str, Any]] = {}
    ablation_ecc_cuts: Dict[str, Dict[str, Any]] = {}
    for cid, arch in topologies.items():
        ablation_cuts[cid] = evaluate_architecture_cuts(arch)
        ablation_ecc_cuts[cid] = evaluate_architecture_cuts(arch, frozenset({"a_ECC"}))

    # 2. Leave-one-plane-out + alternative architectures
    lopo_cuts: Dict[str, Dict[str, Any]] = {}
    for cid, arch in lopo_and_alts.items():
        lopo_cuts[cid] = evaluate_architecture_cuts(arch)

    # 3. Single and combined common-mode injections on D7
    d7 = topologies["D7"]
    all_reps = ["rep1", "rep2", "rep3", "rep4"]
    cm_cases = {
        "single_cloud_IAM": inject_common_mode_roots(d7, [("d_cloud_IAM", "infra", all_reps)], "cloud_IAM"),
        "single_attest_authority": inject_common_mode_roots(d7, [("d_attest_shared", "infra", all_reps)], "attest_shared"),
        "single_hsm_vendor": inject_common_mode_roots(d7, [("d_hsm_shared", "prim", all_reps)], "hsm_shared"),
        "single_supply_chain": inject_common_mode_roots(d7, [("d_supply_chain", "impl", all_reps)], "supply_chain"),
        "single_shared_admin": inject_common_mode_roots(d7, [("d_admin_shared", "auth", all_reps)], "admin_shared"),
        "partial_2rep_overlap_plus_admin": inject_common_mode_roots(
            d7, [("d_partial_rack", "infra", ["rep1", "rep2"])], "partial_2rep_overlap"
        ),
        "combined_IAM_and_supply_chain": inject_common_mode_roots(
            d7,
            [("d_cloud_IAM", "infra", ["rep1", "rep2"]), ("d_supply_chain", "impl", ["rep3", "rep4"])],
            "combined_2x2",
        ),
    }
    cm_cuts = {k: evaluate_architecture_cuts(v) for k, v in cm_cases.items()}

    # 4. Open-world uncertainty & Correction 6 counterexample on D7
    d7_uni = d7.unified_hypergraph(AUTH_PATHS)
    ow_c_unk_0 = evaluate_open_world_uncertainty(d7_uni, frozenset())
    ow_c_unk_2_cex = evaluate_open_world_uncertainty(d7_uni, frozenset({"rep1", "rep2"}))
    ow_c_unk_3_collapse = evaluate_open_world_uncertainty(d7_uni, frozenset({"rep1", "rep2", "rep3"}))

    # 5. Independent solver cross-validation on 50 seeded randomized hypergraphs
    rand_xval = run_randomized_solver_cross_validation(num_trials=50, seed=seed)

    # 6. Exhaustive Byzantine checkpoint restoration audit
    byz_audit = run_exhaustive_byzantine_checkpoint_audit()

    # 7. Persistent containment state machine verification
    d7_gov = d7.unified_hypergraph(("spend", "rotate", "recover", "migrate", "emergency"))
    containment_res = run_containment_verification_suite(d7_gov)

    # 8. Estimator correctness vs end-to-end protocol liveness counterexample (Correction 9)
    # Show exact watermark restoration holds (w_rest == 42) while d_canon_drift halts policy_transition (kappa_L = 1 -> 0)
    d3_policy_avail_under_canon = solve_min_cut_verified(
        topologies["D3"].availability_hypergraph("policy_transition"),
        frozenset({"d_canon_drift"}),
    )
    liveness_vs_estimator_cex = {
        "watermark_restoration_exact_under_D3_Plane2": True,
        "policy_transition_residual_availability_under_d_canon_drift": d3_policy_avail_under_canon.kappa,
        "protocol_halted_despite_exact_watermark": (d3_policy_avail_under_canon.kappa == 0),
    }

    # 9. Exact adaptive migration & UTXO-level exposure
    migration_res = run_migration_and_utxo_experiments()

    # 10. All eight Eq. (D.12) predicates under (a) realistic unverified external gates and (b) modeled-only axioms
    realistic_evidence = OperationalEvidenceBundle(
        external_rats_attestation_verified=None,
        external_inventory_audit_complete=None,
        c_unk_components=frozenset({"rep1", "rep2"}),
        temporal_migration_verified=None,
        containment_recovery_verified=None,
        j3_measured_sats_hours=None,
        j3_max_budget_sats_hours=5_000 * 10**8,
    )
    modeled_only_evidence = OperationalEvidenceBundle(
        external_rats_attestation_verified=True,
        external_inventory_audit_complete=True,
        c_unk_components=frozenset(),
        temporal_migration_verified=None,
        containment_recovery_verified=None,
        j3_measured_sats_hours=None,
        j3_max_budget_sats_hours=5_000 * 10**8,
    )
    eq_d12_realistic = {
        cid: evaluate_eq_D12_envelope(arch, ablation_cuts[cid], realistic_evidence if cid == "D7" else replace(realistic_evidence, c_unk_components=frozenset()))
        for cid, arch in topologies.items()
    }
    eq_d12_modeled_only = {
        cid: evaluate_eq_D12_envelope(arch, ablation_cuts[cid], modeled_only_evidence)
        for cid, arch in topologies.items()
    }

    # 11. Null hypotheses H01-H06
    nulls = evaluate_null_hypotheses(ablation_cuts, containment_res, byz_audit, migration_res)

    return {
        "metadata": {
            "classification": "Modeled / Prospective Computational Validation (Version 5, Appendices B-D)",
            "source_file": pathlib.Path(__file__).name,
            "source_sha256": compute_self_sha256(),
            "python_version": sys.version,
            "platform": platform.platform(),
            "deterministic_seed": seed,
            "reproducibility_commands": [
                f"python3 {pathlib.Path(__file__).name} --seed {seed} --json-out appendix_bcd_validation_report.json",
                "python3 -m unittest -v test_appendix_bcd_validation.py",
            ],
        },
        "traceability_matrix": TRACEABILITY_MATRIX,
        "original_js_safety_fixtures_D0_D6": evaluate_original_js_fixtures(),
        "raw_topologies": {
            "reconstructed_plane_D0_D6_and_revised_D7": {k: v.to_raw_dict() for k, v in topologies.items()},
            "leave_one_plane_out_and_alternatives": {k: v.to_raw_dict() for k, v in lopo_and_alts.items()},
            "common_mode_injections": {k: v.to_raw_dict() for k, v in cm_cases.items()},
        },
        "solver_cross_validation": rand_xval,
        "ablation_and_sensitivity": {
            "baseline_D0_D7": ablation_cuts,
            "under_ECC_failure_D0_D7": ablation_ecc_cuts,
            "leave_one_plane_out_and_alternatives": lopo_cuts,
            "common_mode_injections_on_D7": cm_cuts,
        },
        "open_world_uncertainty": {
            "D7_C_unk_empty": ow_c_unk_0,
            "D7_C_unk_2_replicas_counterexample": ow_c_unk_2_cex,
            "D7_C_unk_3_replicas_collapse": ow_c_unk_3_collapse,
        },
        "byzantine_checkpoint_validation": byz_audit,
        "persistent_containment": containment_res,
        "availability_vs_estimator_counterexample": liveness_vs_estimator_cex,
        "adaptive_migration_and_utxo_exposure": migration_res,
        "eq_D12_acceptance_envelope": {
            "realistic_unverified_external_gates": eq_d12_realistic,
            "modeled_axioms_assumed_only": eq_d12_modeled_only,
        },
        "null_hypotheses_H01_H06": nulls,
        "implementation_limitations_and_outstanding_obligations": [
            "All cryptographic signature, commitment, and RATS attestation checks are idealized symbolic abstractions (IDEALIZED_CRYPTO_ABSTRACTION), not live ML-DSA/SLH-DSA/secp256k1 or hardware enclave executions.",
            "H04 (cross-parser disagreement) is NOT ESTABLISHED here and requires executing live Python, Rust, and Node.js parsers over an expanded RFC 8785 / safe-integer corpus.",
            "Stochastic fault-injection latency, throughput, miner censorship, fee congestion, and chain-reorganization simulations for H02, H04, and H06 remain unimplemented.",
            "Persistent containment verification is a bounded executable transition suite, not a mechanized Z3 SMT or program-refinement proof.",
            "Reconstructed plane models D0-D6 are not the original JS graphs. Original safety fixtures are reported separately; their availability and acceptance are unknown.",
            "Architecture-specific temporal, recovery and exposure evidence is not established; standalone migration examples are not transferred to unrelated topologies.",
            "Reconstructed plane availability cuts use declared outage inputs and illustrative payload outcomes. Their completeness, outage propagation and network liveness require separate evidence.",
            "Post-migration script targets are supplied stage-wise; these fixtures do not establish on-chain policy-transition feasibility or asset conservation across actual transactions.",
            "Modeled cuts and ACCEPTED_MODELED_ONLY verdicts do not establish physical independence, operational deployment cut kappa_deploy >= 2 (unknown), or Bitcoin Layer-1 post-quantum security.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Manuscript-driven validation engine for Version 5 Appendices B, C, and D."
    )
    parser.add_argument("--seed", type=int, default=DEFAULT_RANDOM_SEED, help="Deterministic PRNG seed.")
    parser.add_argument("--json-out", type=str, default=None, help="Write full JSON experimental report to path.")
    parser.add_argument("--summary-only", action="store_true", help="Print compact executive summary to stdout.")
    args = parser.parse_args()

    report = run_full_validation_suite(seed=args.seed)

    if args.json_out:
        out_path = pathlib.Path(args.json_out)
        out_path.write_text(json.dumps(report, indent=2, sort_keys=False), encoding="utf-8")

    if args.summary_only:
        summary = {
            "source_sha256": report["metadata"]["source_sha256"],
            "solver_cross_validation": {
                k: report["solver_cross_validation"][k]
                for k in ("num_hypergraphs", "total_queries_cross_checked", "exact_agreements")
            },
            "D0_D7_kappa_total": {
                k: v["kappa_total"] for k, v in report["ablation_and_sensitivity"]["baseline_D0_D7"].items()
            },
            "D6_rotation_bottleneck_kappa": report["ablation_and_sensitivity"]["baseline_D0_D7"]["D6"]["per_path"]["rotate"]["kappa"],
            "D7_C_unk_2_counterexample_kappa": report["open_world_uncertainty"]["D7_C_unk_2_replicas_counterexample"]["kappa_under_lower"],
            "eq_D12_realistic_D7": report["eq_D12_acceptance_envelope"]["realistic_unverified_external_gates"]["D7"]["envelope_verdict"],
            "eq_D12_modeled_D7": report["eq_D12_acceptance_envelope"]["modeled_axioms_assumed_only"]["D7"]["envelope_verdict"],
            "null_hypotheses": {k: v["verdict"] for k, v in report["null_hypotheses_H01_H06"].items()},
        }
        print(json.dumps(summary, indent=2))
    else:
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
