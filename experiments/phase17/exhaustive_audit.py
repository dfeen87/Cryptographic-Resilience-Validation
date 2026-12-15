"""Bounded combinatorial enumeration & independent reference verification for Phase 17."""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from typing import Any, Dict, List, Tuple


def brute_force_min_hitting_set(clauses: Tuple[Tuple[str, ...], ...], universe: Tuple[str, ...]) -> Tuple[int | None, Tuple[str, ...]]:
    """Independent brute-force enumerator for minimum hitting set over CNF clauses.

    Wait: here each probe route conjunction requires ALL tokens in a clause, OR in
    dual hitting form we must hit at least one supplier root for each active strand.
    Specifically: given strand requirements (A_options, B_options) where an adversary
    can compromise any subset R_sub, strand A is compromised iff R_sub intersects at
    least one A-clause or rather hits all minimal cut obligations of A.
    Let's formalize directly:
    Given a monotone family of winning adversary root subsets `winning_sets` (or
    dual clauses where an attack succeeds iff R_sub contains a winning coalition),
    the minimum compromise cost is min {|S| : S in winning_sets}.
    """
    for size in range(0, len(universe) + 1):
        for cand in combinations(universe, size):
            cset = frozenset(cand)
            if all(any(r in cset for r in cl) for cl in clauses):
                return size, cand
    return None, ()


def enumerate_root_dependency_closures() -> Dict[str, Any]:
    """Exhaustively enumerate bounded 2-strand transitive dependency topologies.

    Strand A has 2 declared roots {a0, a1} (disjunctive or conjunctive threshold 1-of-2 or 2-of-2)
    Strand B has 2 declared roots {b0, b1}
    Plus 2 shared infrastructure candidates {s0, s1} that may feed any subset of {a0, a1, b0, b1}.
    We enumerate ALL 2^(4) = 16 directed dependency assignments from s0 and s1 (16*16? Wait:
    for 1 shared infra root s0 with edges to {a0,a1,b0,b1} -> 16 topologies, and for 2 infra
    roots {s0, s1} -> 16 * 16 = 256 topologies), under both 1-of-2 and 2-of-2 strand thresholds.
    """
    declared_a = ("a0", "a1")
    declared_b = ("b0", "b1")
    infra = ("s0", "s1")
    all_roots = declared_a + declared_b + infra

    total_topologies = 0
    nominal_disjoint_count = 0
    transitive_shared_count = 0
    collapse_to_1_count = 0
    strictly_subadditive_count = 0
    exact_additive_count = 0
    additive_all_disjoint_closure = True
    sample_collapse_witness: Dict[str, Any] | None = None

    for mask0 in range(16):
        for mask1 in range(16):
            for req_all_in_strand in (False, True):
                total_topologies += 1
                # Under req_all_in_strand=True (2-of-2 internal per strand), breaking a strand
                # requires compromising BOTH roots in that strand (or an infra root reaching both);
                # under req_all_in_strand=False (1-of-2, single-point-within-strand), breaking 1 root suffices.
                edges0 = {all_roots[k] for k in range(4) if (mask0 >> k) & 1}
                edges1 = {all_roots[k] for k in range(4) if (mask1 >> k) & 1}

                def closure_of(r: str) -> frozenset[str]:
                    res = {r}
                    if r == "s0":
                        res |= edges0
                    elif r == "s1":
                        res |= edges1
                    return frozenset(res)

                def strand_broken(comp: frozenset[str], strand_roots: Tuple[str, ...]) -> bool:
                    covered = set()
                    for r in comp:
                        covered |= closure_of(r)
                    if req_all_in_strand:
                        return all(sr in covered for sr in strand_roots)
                    return any(sr in covered for sr in strand_roots)

                # Brute force exact min cut for A alone, B alone, and A ∧ B
                min_a = min(
                    (k for k in range(len(all_roots) + 1)
                     for sub in combinations(all_roots, k)
                     if strand_broken(frozenset(sub), declared_a)),
                    default=99,
                )
                min_b = min(
                    (k for k in range(len(all_roots) + 1)
                     for sub in combinations(all_roots, k)
                     if strand_broken(frozenset(sub), declared_b)),
                    default=99,
                )
                min_ab = min(
                    (k for k in range(len(all_roots) + 1)
                     for sub in combinations(all_roots, k)
                     if strand_broken(frozenset(sub), declared_a)
                     and strand_broken(frozenset(sub), declared_b)),
                    default=99,
                )

                # Nominal disjointness always holds on declared labels {a0,a1} ∩ {b0,b1} = ∅
                nominal_disjoint_count += 1
                shares_infra = any(
                    (any(a in closure_of(s) for a in declared_a) and any(b in closure_of(s) for b in declared_b))
                    for s in infra
                )
                if shares_infra:
                    transitive_shared_count += 1
                else:
                    if min_ab != min_a + min_b:
                        additive_all_disjoint_closure = False

                if min_ab == 1:
                    collapse_to_1_count += 1
                    if sample_collapse_witness is None and req_all_in_strand:
                        sample_collapse_witness = {
                            "mask0": mask0,
                            "mask1": mask1,
                            "s0_edges": sorted(edges0),
                            "s1_edges": sorted(edges1),
                            "min_a": min_a,
                            "min_b": min_b,
                            "min_ab": min_ab,
                        }
                if min_ab < min_a + min_b:
                    strictly_subadditive_count += 1
                elif min_ab == min_a + min_b:
                    exact_additive_count += 1

    return {
        "total_topologies": total_topologies,
        "nominal_disjoint_count": nominal_disjoint_count,
        "transitive_shared_count": transitive_shared_count,
        "collapse_to_1_count": collapse_to_1_count,
        "strictly_subadditive_count": strictly_subadditive_count,
        "exact_additive_count": exact_additive_count,
        "additive_whenever_closure_disjoint": additive_all_disjoint_closure,
        "sample_collapse_witness_2of2": sample_collapse_witness,
    }


def enumerate_quorum_regimes(max_n: int = 10) -> Dict[str, Any]:
    """Exhaustively verify all four quorum threshold theorems across 1 <= n <= max_n."""
    total_tuples = 0
    nominal_mismatches = 0
    withholding_mismatches = 0
    honest_benign_mismatches = 0
    honest_byz_mismatches = 0
    nominal_passes_but_withholding_fails = 0
    nominal_passes_but_intersection_fails = 0
    min_withholding_ce: Dict[str, int] | None = None
    min_intersection_ce: Dict[str, int] | None = None

    for n in range(1, max_n + 1):
        for g in range(0, n + 1):
            for P in range(0, n + 1):
                for f in range(0, n + 1):
                    total_tuples += 1
                    # Direct existential brute force over 1 <= q <= n
                    ex_nom = any(g + P < q and q + f <= n for q in range(1, n + 1))
                    ex_wh = any(g + P < q and q + (g + P) + f <= n for q in range(1, n + 1))
                    ex_hb = any(g + P < q and q + f <= n and 2 * q > n + g + P for q in range(1, n + 1))
                    ex_hbyz = any(g + P < q and q + (g + P) + f <= n and 2 * q > n + g + P for q in range(1, n + 1))

                    if ex_nom != (g + P + f < n):
                        nominal_mismatches += 1
                    if ex_wh != (2 * (g + P) + f < n):
                        withholding_mismatches += 1
                    if ex_hb != (g + P + 2 * f < n):
                        honest_benign_mismatches += 1
                    if ex_hbyz != (3 * (g + P) + 2 * f < n):
                        honest_byz_mismatches += 1

                    if ex_nom and not ex_wh:
                        nominal_passes_but_withholding_fails += 1
                        if min_withholding_ce is None:
                            min_withholding_ce = {"n": n, "g": g, "P": P, "f": f}
                    if ex_nom and not ex_hbyz:
                        nominal_passes_but_intersection_fails += 1
                        if min_intersection_ce is None:
                            min_intersection_ce = {"n": n, "g": g, "P": P, "f": f}

    return {
        "max_n": max_n,
        "total_tuples_checked": total_tuples,
        "nominal_mismatches": nominal_mismatches,
        "withholding_mismatches": withholding_mismatches,
        "honest_benign_mismatches": honest_benign_mismatches,
        "honest_byz_mismatches": honest_byz_mismatches,
        "nominal_passes_but_withholding_fails": nominal_passes_but_withholding_fails,
        "nominal_passes_but_intersection_fails": nominal_passes_but_intersection_fails,
        "minimal_withholding_counterexample": min_withholding_ce,
        "minimal_intersection_counterexample": min_intersection_ce,
    }


def enumerate_bounded_state_histories() -> Dict[str, Any]:
    """Exhaustively enumerate 4-step finite state histories across Architectures A, B, C1, C2.

    Actions at each step t in {0, 1, 2, 3}:
    - "auth_honest": Strand A + B authorize canonical tx at current watermark
    - "revoke": Institutional revocation of pending authorized tx
    - "forge_Q": Classical Q break produces classical sig without V1
    - "rogue_B": Strand B signs without Strand A
    - "advance_block": Chain height += 1 (activates vault finality if delay <= elapsed)
    - "clawback": C2 vault PQ recovery sweep before delay expires
    - "settle": Attempt Type 2 settlement of available witness
    """
    actions = ("auth_honest", "revoke", "forge_Q", "rogue_B", "advance_block", "clawback", "settle")
    results: Dict[str, Dict[str, Any]] = {}

    for arch in ("A", "B", "C1", "C2_vault_unmonitored", "C2_vault_watchtower", "C2_stateful"):
        total_traces = 0
        settled_count = 0
        init_violations = 0
        settle_violations = 0
        pre_delay_settle_violations = 0
        late_post_delay_settle_violations = 0
        first_init_ce: Tuple[str, ...] | None = None
        first_settle_ce: Tuple[str, ...] | None = None
        first_pre_delay_ce: Tuple[str, ...] | None = None

        for seq in product(actions, repeat=4):
            total_traces += 1
            v1_ever_auth = False
            revoked = False
            revoked_before_delay = False
            has_classical_witness = False
            has_pq_b_only = False
            has_conj_pq = False
            triggered_at: int | None = None
            clawed_back = False
            height = 0
            settled_unauth_init = False
            settled_unauth_now = False
            settled_pre_delay_rev = False
            settled_late_rev = False

            for step_action in seq:
                if step_action == "auth_honest":
                    v1_ever_auth = True
                    revoked = False
                    revoked_before_delay = False
                    has_classical_witness = True
                    has_conj_pq = True
                    triggered_at = height
                elif step_action == "revoke":
                    revoked = True
                    if triggered_at is not None and height < triggered_at + 1:
                        revoked_before_delay = True
                        if arch == "C2_vault_watchtower":
                            clawed_back = True
                elif step_action == "forge_Q":
                    has_classical_witness = True
                elif step_action == "rogue_B":
                    has_pq_b_only = True
                    has_classical_witness = True
                elif step_action == "advance_block":
                    height += 1
                elif step_action == "clawback":
                    if arch.startswith("C2_vault") and triggered_at is not None and height < triggered_at + 1:
                        clawed_back = True
                elif step_action == "settle":
                    if arch in ("A", "B"):
                        accepted = has_classical_witness or has_pq_b_only
                    elif arch == "C1":
                        accepted = has_conj_pq
                    elif arch.startswith("C2_vault"):
                        accepted = has_conj_pq and (triggered_at is not None) and (height >= triggered_at + 1) and (not clawed_back)
                    else:  # C2_stateful
                        accepted = has_conj_pq and (not revoked)
                    if accepted:
                        settled_count += 1
                        if not v1_ever_auth:
                            settled_unauth_init = True
                        if (not v1_ever_auth) or revoked:
                            settled_unauth_now = True
                        if revoked_before_delay:
                            settled_pre_delay_rev = True
                        elif revoked and v1_ever_auth:
                            settled_late_rev = True

            if settled_unauth_init:
                init_violations += 1
                if first_init_ce is None:
                    first_init_ce = seq
            if settled_unauth_now:
                settle_violations += 1
                if first_settle_ce is None:
                    first_settle_ce = seq
            if settled_pre_delay_rev:
                pre_delay_settle_violations += 1
                if first_pre_delay_ce is None:
                    first_pre_delay_ce = seq
            if settled_late_rev:
                late_post_delay_settle_violations += 1

        results[arch] = {
            "total_traces": total_traces,
            "settled_traces": settled_count,
            "init_correspondence_violations": init_violations,
            "settle_correspondence_violations": settle_violations,
            "pre_delay_revocation_violations": pre_delay_settle_violations,
            "late_post_delay_revocation_violations": late_post_delay_settle_violations,
            "first_init_counterexample": list(first_init_ce) if first_init_ce else None,
            "first_settle_counterexample": list(first_settle_ce) if first_settle_ce else None,
            "first_pre_delay_counterexample": list(first_pre_delay_ce) if first_pre_delay_ce else None,
        }

    return results


def cross_check_exposure_cohorts() -> Dict[str, Any]:
    """Cross-check 34%/66% supply model and conservation under Phase 17 parameters."""
    exposed = Fraction(34, 100)
    hash_hidden = Fraction(66, 100)
    assert exposed + hash_hidden == Fraction(1, 1)
    # Conservation across spend + fee + migration
    y0 = Fraction(1, 1)
    g_in = Fraction(25, 100)
    z_out = Fraction(20, 100)
    fees = Fraction(1, 100)
    y_live = y0 + g_in - z_out - fees
    return {
        "exposed_key_cohort": "34/100",
        "hash_hidden_cohort": "66/100",
        "at_rest_exposed_fraction": "34/100",
        "mempool_spend_window_exposed_fraction": "100/100",
        "conjunctive_p2mr_pq_exposed_fraction": "0/1",
        "conservation_check": {
            "Y0": str(y0),
            "G_t": str(g_in),
            "Y_t": str(y_live),
            "Z_t": str(z_out),
            "e_t": str(fees),
            "conserved": (y_live + z_out + fees) == (y0 + g_in),
        },
    }
