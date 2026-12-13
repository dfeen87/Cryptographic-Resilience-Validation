"""Complete finite-state Pareto-frontier & inductive-cycle solver for d-step maintenance.

Resolves the Phase 15A `max_steps=25` timeout ambiguity by separating:
  - PROVEN_INFEASIBLE_EMPTY_FRONTIER: lossless canonical Pareto frontier reaches empty set
  - CERTIFIED_INFINITE_CYCLE: concrete prefix+cycle verified by Kuhn matching + inductive capped state invariant
  - UNRESOLVED_BUDGET_EXCEEDED: explicit step budget exhausted without proof either way

Supports arbitrary d >= 1 under BOTH immediate revocation and overlap models.
"""
from collections import deque
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

from common import max_bipartite_matching, max_matching_from_ages

STATUS_INFEASIBLE = "PROVEN_INFEASIBLE_EMPTY_FRONTIER"
STATUS_SURVIVES = "CERTIFIED_INFINITE_CYCLE"
STATUS_UNRESOLVED = "UNRESOLVED_BUDGET_EXCEEDED"


def _dom_vec(x: Sequence[int], y: Sequence[int]) -> bool:
    """Componentwise nonincreasing-age dominance: len(x) == len(y) and x_i <= y_i."""
    return len(x) == len(y) and all(a <= b for a, b in zip(x, y))


def _dom_ov(x: Tuple[Tuple[int, ...], Tuple[Tuple[int, ...], ...]], y: Tuple[Tuple[int, ...], Tuple[Tuple[int, ...], ...]]) -> bool:
    """Componentwise dominance for overlap state (online_ages, offline_age_slots)."""
    if len(x[0]) != len(y[0]) or len(x[1]) != len(y[1]):
        return False
    if not all(a <= b for a, b in zip(x[0], y[0])):
        return False
    return all(_dom_vec(sx, sy) for sx, sy in zip(x[1], y[1]))


@dataclass
class MultiStepResult:
    status: str
    n: int
    q: int
    d: int
    overlap: bool
    regime: int
    R: int
    S: int
    K_cap: int
    steps_explored: int
    max_frontier_size: int
    prefix: Optional[List[int]] = None
    cycle: Optional[List[int]] = None
    loop_start_step: Optional[int] = None
    loop_end_step: Optional[int] = None
    reason: str = ""


def solve_multistep_exact(
    n: int,
    q: int,
    d: int,
    overlap: bool,
    regime: int,
    b: int = 1,
    a: int = 1,
    max_steps: int = 200,
    max_frontier_cap: Optional[int] = None,
) -> MultiStepResult:
    """Complete canonical Pareto-frontier search for arbitrary d >= 1 from clean start (1,)^n.

    Theorem (Canonical Truncation & Oldest-First Completeness):
      1. Capping every positive age at K_cap = max(R, S) + 1 preserves exact Hall truth
         values of (m_out <= R), (m_out + w + ao <= S), and (m_all <= R) identically.
      2. Oldest-first batch selection of size w minimizes all capped online & offline
         ages componentwise among every w-lane subset of currently online lanes.
      3. Since capped states with fixed pipeline shape form a finite poset, any
         ancestor-dominated transition certifies an inductive infinite-horizon cycle,
         while an empty frontier certifies that NO infinite schedule exists.
    """
    R = (q - b - 1) if regime == 3 else (2 * q - n - b - 1)
    S = n - q - b - a
    K_cap = max(max(R, 0), max(S, 0)) + 1

    if d < 1 or n < 1 or R < 0 or S < 0:
        return MultiStepResult(STATUS_INFEASIBLE, n, q, d, overlap, regime, R, S, K_cap, 0, 0, reason="Negative R or S")
    if S < n and not overlap and R < d:
        return MultiStepResult(STATUS_INFEASIBLE, n, q, d, overlap, regime, R, S, K_cap, 0, 0, reason="Immediate revoc violates R >= d")
    if R < n and S < n and overlap and R < 2 * d:
        return MultiStepResult(STATUS_INFEASIBLE, n, q, d, overlap, regime, R, S, K_cap, 0, 0, reason="Overlap violates R >= 2d")

    def wcap(age: int) -> int:
        return age if age <= K_cap else K_cap

    max_f = 1

    if not overlap:
        init_off = (0,) * (d - 1)
        init_on = (1,) * n
        frontier: Dict[Tuple[int, ...], List[Tuple[int, ...]]] = {init_off: [init_on]}
        ancestors: Dict[Tuple[Tuple[int, ...], Tuple[int, ...]], Tuple[Tuple[int, ...], List[int]]] = {
            (init_off, init_on): (frozenset(), [])  # type: ignore[dict-item]
        }

        for step in range(max_steps):
            if not frontier:
                return MultiStepResult(
                    STATUS_INFEASIBLE, n, q, d, overlap, regime, R, S, K_cap,
                    step, max_f, reason=f"Frontier exhausted at step {step}",
                )
            tot_f = sum(len(v) for v in frontier.values())
            if tot_f > max_f:
                max_f = tot_f
            if max_frontier_cap is not None and tot_f > max_frontier_cap:
                return MultiStepResult(
                    STATUS_UNRESOLVED, n, q, d, overlap, regime, R, S, K_cap,
                    step, max_f, reason=f"Frontier size {tot_f} exceeded cap {max_frontier_cap}",
                )

            nxt_frontier: Dict[Tuple[int, ...], List[Tuple[int, ...]]] = {}
            nxt_anc: Dict[Tuple[Tuple[int, ...], Tuple[int, ...]], Tuple[frozenset, List[int]]] = {}  # type: ignore[type-arg]

            for off_pipe, ages_list in frontier.items():
                already_off = sum(off_pipe)
                returning = off_pipe[0] if d > 1 else 0
                for on_ages in ages_list:
                    anc_set, hist_ws = ancestors[(off_pipe, on_ages)]  # type: ignore[misc]
                    max_w = min(len(on_ages), S - already_off)
                    for w in range(0, max_w + 1):
                        rem_on = on_ages[w:]
                        m_out = max_matching_from_ages(rem_on)
                        if already_off + w + m_out > S:
                            break
                        if m_out > R:
                            continue
                        ret_add = w if d == 1 else returning
                        nxt_on = tuple(wcap(L + 1) for L in rem_on) + (1,) * ret_add
                        nxt_off = () if d == 1 else (off_pipe[1:] + (w,))
                        new_hist = hist_ws + [w]

                        if nxt_off == off_pipe and _dom_vec(nxt_on, on_ages):
                            return MultiStepResult(
                                STATUS_SURVIVES, n, q, d, overlap, regime, R, S, K_cap,
                                step + 1, max_f,
                                prefix=hist_ws, cycle=[w],
                                loop_start_step=len(hist_ws), loop_end_step=step + 1,
                                reason="Self-dominating cyclic fixed point",
                            )
                        for anc_off, anc_on, anc_step in anc_set:
                            if anc_off == nxt_off and _dom_vec(nxt_on, anc_on):
                                return MultiStepResult(
                                    STATUS_SURVIVES, n, q, d, overlap, regime, R, S, K_cap,
                                    step + 1, max_f,
                                    prefix=new_hist[:anc_step], cycle=new_hist[anc_step:],
                                    loop_start_step=anc_step, loop_end_step=step + 1,
                                    reason="Inductive ancestor dominance cycle certified",
                                )

                        lst = nxt_frontier.setdefault(nxt_off, [])
                        if any(_dom_vec(ex, nxt_on) for ex in lst):
                            continue
                        lst[:] = [ex for ex in lst if not _dom_vec(nxt_on, ex)]
                        lst.append(nxt_on)
                        nxt_anc[(nxt_off, nxt_on)] = (anc_set | {(off_pipe, on_ages, step)}, new_hist)

            frontier = nxt_frontier
            ancestors = nxt_anc  # type: ignore[assignment]

        if not frontier:
            return MultiStepResult(
                STATUS_INFEASIBLE, n, q, d, overlap, regime, R, S, K_cap,
                max_steps, max_f, reason=f"Frontier exhausted at step {max_steps}",
            )
        return MultiStepResult(
            STATUS_UNRESOLVED, n, q, d, overlap, regime, R, S, K_cap,
            max_steps, max_f, reason=f"Exceeded max_steps={max_steps} with {sum(len(v) for v in frontier.values())} live states",
        )

    else:
        # Arbitrary d >= 1 overlap mode: key by offline pipeline shape (len(slot_0), ..., len(slot_{d-2}))
        init_shape = () if d == 1 else (0,) * (d - 1)
        init_state = ((1,) * n, () if d == 1 else tuple(() for _ in range(d - 1)))
        frontier_ov: Dict[Tuple[int, ...], List[Tuple[Tuple[int, ...], Tuple[Tuple[int, ...], ...]]]] = {
            init_shape: [init_state]
        }
        ancestors_ov: Dict[Tuple[Tuple[int, ...], Tuple[Tuple[int, ...], ...]], Tuple[frozenset, List[int]]] = {
            init_state: (frozenset(), [])
        }

        for step in range(max_steps):
            if not frontier_ov:
                return MultiStepResult(
                    STATUS_INFEASIBLE, n, q, d, overlap, regime, R, S, K_cap,
                    step, max_f, reason=f"Frontier exhausted at step {step}",
                )
            tot_f = sum(len(v) for v in frontier_ov.values())
            if tot_f > max_f:
                max_f = tot_f
            if max_frontier_cap is not None and tot_f > max_frontier_cap:
                return MultiStepResult(
                    STATUS_UNRESOLVED, n, q, d, overlap, regime, R, S, K_cap,
                    step, max_f, reason=f"Frontier size {tot_f} exceeded cap {max_frontier_cap}",
                )

            nxt_ov: Dict[Tuple[int, ...], List[Tuple[Tuple[int, ...], Tuple[Tuple[int, ...], ...]]]] = {}
            nxt_anc_ov: Dict[Tuple[Tuple[int, ...], Tuple[Tuple[int, ...], ...]], Tuple[frozenset, List[int]]] = {}

            for shape, pair_list in frontier_ov.items():
                already_off = sum(shape)
                ret_len = shape[0] if d > 1 else 0
                for state in pair_list:
                    on_ages, off_slots = state
                    all_ages = on_ages + tuple(age for sl in off_slots for age in sl)
                    if max_matching_from_ages(all_ages) > R:
                        continue
                    anc_set, hist_ws = ancestors_ov[state]
                    max_w = min(len(on_ages), S - already_off)
                    for w in range(0, max_w + 1):
                        rem_on = on_ages[w:]
                        m_out = max_matching_from_ages(rem_on)
                        if already_off + w + m_out > S:
                            break
                        if d == 1:
                            nxt_on = tuple(sorted([wcap(L + 1) for L in rem_on] + [1] * w, reverse=True))
                            nxt_slots: Tuple[Tuple[int, ...], ...] = ()
                            nxt_shape: Tuple[int, ...] = ()
                        else:
                            nxt_on = tuple(wcap(L + 1) for L in rem_on) + (1,) * ret_len
                            pushed_slot = tuple(wcap(L + 1) for L in on_ages[:w])
                            nxt_slots = off_slots[1:] + (pushed_slot,)
                            nxt_shape = shape[1:] + (w,)
                        nxt_state = (nxt_on, nxt_slots)
                        new_hist = hist_ws + [w]

                        if nxt_shape == shape and _dom_ov(nxt_state, state):
                            return MultiStepResult(
                                STATUS_SURVIVES, n, q, d, overlap, regime, R, S, K_cap,
                                step + 1, max_f,
                                prefix=hist_ws, cycle=[w],
                                loop_start_step=len(hist_ws), loop_end_step=step + 1,
                                reason="Self-dominating cyclic fixed point",
                            )
                        for anc_shape, anc_state, anc_step in anc_set:
                            if anc_shape == nxt_shape and _dom_ov(nxt_state, anc_state):
                                return MultiStepResult(
                                    STATUS_SURVIVES, n, q, d, overlap, regime, R, S, K_cap,
                                    step + 1, max_f,
                                    prefix=new_hist[:anc_step], cycle=new_hist[anc_step:],
                                    loop_start_step=anc_step, loop_end_step=step + 1,
                                    reason="Inductive ancestor dominance cycle certified",
                                )

                        lst = nxt_ov.setdefault(nxt_shape, [])
                        if any(_dom_ov(ex, nxt_state) for ex in lst):
                            continue
                        lst[:] = [ex for ex in lst if not _dom_ov(nxt_state, ex)]
                        lst.append(nxt_state)
                        nxt_anc_ov[nxt_state] = (anc_set | {(shape, state, step)}, new_hist)

            frontier_ov = nxt_ov
            ancestors_ov = nxt_anc_ov

        if not frontier_ov:
            return MultiStepResult(
                STATUS_INFEASIBLE, n, q, d, overlap, regime, R, S, K_cap,
                max_steps, max_f, reason=f"Frontier exhausted at step {max_steps}",
            )
        return MultiStepResult(
            STATUS_UNRESOLVED, n, q, d, overlap, regime, R, S, K_cap,
            max_steps, max_f, reason=f"Exceeded max_steps={max_steps} with {sum(len(v) for v in frontier_ov.values())} live states",
        )


def verify_schedule_inductive_invariant(
    n: int,
    q: int,
    d: int,
    overlap: bool,
    regime: int,
    prefix: Sequence[int],
    cycle: Sequence[int],
    b: int = 1,
    a: int = 1,
    max_cycle_unroll: int = 12,
) -> dict:
    """Certify infinite survival of (prefix, cycle) via Kuhn matching + inductive capped state invariant.

    Simulates uncapped concrete per-lane credentials oldest-first along prefix + up to
    `max_cycle_unroll` repetitions of `cycle`, checking every step t via clean-room Kuhn
    bipartite matching (`max_bipartite_matching`), and certifies an inductive cycle step
    `t_loop = len(prefix) + k0 * len(cycle)` -> `t_next = len(prefix) + k1 * len(cycle)`
    such that capped canonical states satisfy `capped(t_next) <= capped(t_loop)` componentwise.
    """
    R = (q - b - 1) if regime == 3 else (2 * q - n - b - 1)
    S = n - q - b - a
    K_cap = max(max(R, 0), max(S, 0)) + 1
    assert len(cycle) >= 1 and d >= 1

    # Lane state: (is_offline_until: Optional[int], valid_since: int)
    # Using exact oldest-first selection (smallest valid_since -> largest age).
    install = [0] * n
    rem_off = [0] * n
    seq = list(prefix) + list(cycle) * max_cycle_unroll
    snapshots: Dict[int, Tuple] = {}

    def capped_snapshot(t: int) -> Tuple:
        wcap = lambda L: L if L <= K_cap else K_cap
        on_ages = tuple(sorted([wcap(t - install[i] + 1) for i in range(n) if rem_off[i] == 0], reverse=True))
        if not overlap:
            # Exact pipeline shape vector (count with rem_off == rem for rem = 1..d-1)
            off_shape = tuple(sum(1 for i in range(n) if rem_off[i] == r) for r in range(1, d))
            return (off_shape, on_ages)
        off_slots = tuple(
            tuple(sorted([wcap(t - install[i] + 1) for i in range(n) if rem_off[i] == r], reverse=True))
            for r in range(1, d)
        )
        return (tuple(len(sl) for sl in off_slots), (on_ages, off_slots))

    P = len(cycle)
    base = len(prefix)

    for t, w in enumerate(seq):
        if (t - base) % P == 0 and t >= base:
            cur_snap = capped_snapshot(t)
            for prev_t, prev_snap in snapshots.items():
                if prev_snap[0] == cur_snap[0]:
                    ok_dom = (_dom_vec(cur_snap[1], prev_snap[1]) if not overlap else _dom_ov(cur_snap[1], prev_snap[1]))
                    if ok_dom:
                        return {
                            "certified": True,
                            "loop_start_step": prev_t,
                            "loop_end_step": t,
                            "steps_kuhn_verified": t,
                            "period": t - prev_t,
                            "K_cap": K_cap,
                            "capped_invariant_at_loop": cur_snap,
                        }
            snapshots[t] = cur_snap

        online = [i for i in range(n) if rem_off[i] == 0]
        online.sort(key=lambda i: (install[i], i))
        if w > len(online):
            raise AssertionError(f"w={w} exceeds online count {len(online)} at t={t}")
        chosen = set(online[:w])
        offline_now = {i for i in range(n) if rem_off[i] > 0} | chosen
        out_lanes = [i for i in range(n) if i not in offline_now]

        adj_out = [list(range(install[i], t + 1)) for i in out_lanes]
        m_out = max_bipartite_matching(adj_out, t + 1)

        if overlap:
            adj_all = [list(range(install[i], t + 1)) for i in range(n)]
            m_unauth = max_bipartite_matching(adj_all, t + 1)
        else:
            m_unauth = m_out

        assert m_unauth <= R, f"Safety failure at t={t}: m_unauth={m_unauth} > R={R}"
        assert len(offline_now) + m_out <= S, f"Availability failure at t={t}: off={len(offline_now)}+m_out={m_out} > S={S}"

        for i in range(n):
            if i in chosen:
                if d == 1:
                    install[i] = t + 1
                    rem_off[i] = 0
                else:
                    rem_off[i] = d - 1
            elif rem_off[i] > 0:
                rem_off[i] -= 1
                if rem_off[i] == 0:
                    install[i] = t + 1

    raise AssertionError(f"Schedule did not close an inductive cycle within {len(seq)} steps")


def test_alternative_pipeline_policies(n: int, q: int, d: int, overlap: bool, regime: int, b: int = 1, a: int = 1, max_steps: int = 20) -> dict:
    """Evaluate local single-step oldest-first heuristics vs global survival at d >= 2."""
    R = (q - b - 1) if regime == 3 else (2 * q - n - b - 1)
    S = n - q - b - a
    K_cap = max(max(R, 0), max(S, 0)) + 1

    def wcap(age: int) -> int:
        return age if age <= K_cap else K_cap

    def run_policy(rule: str) -> int:
        on_ages = (1,) * n
        off_slots: Tuple[Tuple[int, ...], ...] = tuple(() for _ in range(d - 1))
        for step in range(max_steps):
            if overlap and max_matching_from_ages(on_ages + tuple(x for sl in off_slots for x in sl)) > R:
                return step
            ao = sum(len(sl) for sl in off_slots)
            legal_choices = []
            for w in range(min(len(on_ages), S - ao) + 1):
                rem = on_ages[w:]
                mo = max_matching_from_ages(rem)
                if ao + w + mo <= S and (overlap or mo <= R):
                    ret = off_slots[0] if d > 1 else ()
                    nxt_on = tuple(wcap(L + 1) for L in rem) + (1,) * len(ret)
                    nxt_off = off_slots[1:] + (tuple(wcap(L + 1) for L in on_ages[:w]),) if d > 1 else ()
                    nxt_ao = sum(len(sl) for sl in nxt_off)
                    nxt_has_legal = False
                    if not (overlap and max_matching_from_ages(nxt_on + tuple(x for sl in nxt_off for x in sl)) > R):
                        for w2 in range(min(len(nxt_on), S - nxt_ao) + 1):
                            mo2 = max_matching_from_ages(nxt_on[w2:])
                            if nxt_ao + w2 + mo2 <= S and (overlap or mo2 <= R):
                                nxt_has_legal = True
                                break
                    nxt_m = max_matching_from_ages(nxt_on + (tuple(x for sl in nxt_off for x in sl) if overlap else ()))
                    legal_choices.append((w, nxt_has_legal, nxt_m, nxt_on, nxt_off))
            if not legal_choices:
                return step
            if rule == "greedy_max":
                pick = legal_choices[-1]
            elif rule == "greedy_min":
                pick = legal_choices[0]
            elif rule == "lookahead_1_max":
                surv1 = [c for c in legal_choices if c[1]]
                pick = surv1[-1] if surv1 else legal_choices[-1]
            elif rule == "lookahead_1_min":
                surv1 = [c for c in legal_choices if c[1]]
                pick = surv1[0] if surv1 else legal_choices[0]
            elif rule == "min_next_matching":
                surv1 = [c for c in legal_choices if c[1]]
                pool = surv1 if surv1 else legal_choices
                pick = min(pool, key=lambda c: (c[2], -c[0]))
            else:
                raise ValueError(rule)
            on_ages, off_slots = pick[3], pick[4]
        return max_steps

    return {
        rule: run_policy(rule)
        for rule in ("greedy_max", "greedy_min", "lookahead_1_max", "lookahead_1_min", "min_next_matching")
    }
