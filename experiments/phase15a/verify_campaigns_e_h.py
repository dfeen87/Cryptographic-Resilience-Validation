"""Clean-room independent verification & adversarial suite for Campaigns E-H."""
from collections import deque
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
import math
import random
from typing import Dict, FrozenSet, List, Optional, Sequence, Set, Tuple

from common import max_bipartite_matching


# ===========================================================================
# CAMPAIGN E: Theorem 13f One-Step Maintenance + BFS Defect Audit + d=2
# ===========================================================================

def theorem_13f_feasible(n: int, q: int, b: int, a: int, overlap: bool, regime: int) -> Optional[Tuple[int, int]]:
    """Theorem 13f exact integer product feasibility condition. Returns witnessing (W, p) or None."""
    R = (q - b - 1) if regime == 3 else (2 * q - n - b - 1)
    S = n - q - b - a
    if R < 0 or S < 1:
        return None
    for W in range(1, S):
        if overlap:
            p = min(R, S - W + 1)
        else:
            p = min(R, S - W) + 1
        if W * p >= n and p >= 2:
            return W, p
    return None


def pareto_arbitrary_one_step(n: int, q: int, b: int, a: int, overlap: bool, regime: int) -> bool:
    """Zero-truncation Pareto-minimal frontier reachability & cycle detection on capped age-suffix vectors.

    Preserves all non-periodic variable-batch schedules via componentwise monotonicity.
    """
    R = (q - b - 1) if regime == 3 else (2 * q - n - b - 1)
    S = n - q - b - a
    if R < 0 or S < 1 or n < 1:
        return False
    K = max(R, S) + 1
    init_s = (0,) * K

    def dom(x: Tuple[int, ...], y: Tuple[int, ...]) -> bool:
        return all(xi <= yi for xi, yi in zip(x, y))

    ancestors: Dict[Tuple[int, ...], Set[Tuple[int, ...]]] = {init_s: set()}
    frontier: List[Tuple[int, ...]] = [init_s]
    while frontier:
        nxt_frontier: List[Tuple[int, ...]] = []
        nxt_anc: Dict[Tuple[int, ...], Set[Tuple[int, ...]]] = {}
        for s in frontier:
            if overlap:
                m_all = min([n] + [s[j - 1] + j for j in range(1, K + 1)])
                if m_all > R:
                    continue
            for w in range(0, min(n, S) + 1):
                m_out = min([n - w] + [max(0, s[j - 1] - w) + j for j in range(1, K + 1)])
                if w + m_out > S:
                    break
                if not overlap and m_out > R:
                    continue
                nxt = (n - w,) + tuple(max(0, s[j - 1] - w) for j in range(1, K))
                if dom(nxt, s) or any(dom(nxt, anc) for anc in ancestors[s]):
                    return True
                if any(dom(ex, nxt) for ex in nxt_frontier):
                    continue
                nxt_frontier = [ex for ex in nxt_frontier if not dom(nxt, ex)]
                nxt_frontier.append(nxt)
                nxt_anc[nxt] = ancestors[s] | {s}
        frontier = nxt_frontier
        ancestors = nxt_anc
    return False


def reproduce_capped_bfs_ghost_edge_defect(n: int, q: int, overlap: bool, regime: int = 4, max_states: int = 400) -> dict:
    """Reproduce the exact Campaign E initial BFS defect under state-cap truncation."""
    R = (q - 2) if regime == 3 else (2 * q - n - 2)
    S = n - q - 2
    assert R >= 0 and S >= 1
    K = max(R, S) + 1
    init_s = (0,) * K

    adj: Dict[Tuple[int, ...], List[Tuple[int, ...]]] = {}
    q_bfs = deque([init_s])
    seen = {init_s}
    truncated = False
    while q_bfs:
        st = q_bfs.popleft()
        adj[st] = []
        if overlap:
            m_all = min([n] + [st[j - 1] + j for j in range(1, K + 1)])
            if m_all > R:
                continue
        for w in range(0, min(n, S) + 1):
            m_out = min([n - w] + [max(0, st[j - 1] - w) + j for j in range(1, K + 1)])
            if w + m_out > S:
                break
            if not overlap and m_out > R:
                continue
            nxt = (n - w,) + tuple(max(0, st[j - 1] - w) for j in range(1, K))
            # DEFECTIVE ORDERING: append edge BEFORE checking max_states truncation
            adj[st].append(nxt)
            if nxt not in seen:
                if len(seen) >= max_states:
                    truncated = True
                    break
                seen.add(nxt)
                q_bfs.append(nxt)
        if truncated:
            break

    # Buggy Kahn peeling keeping ghost edges to unexpanded `seen \ adj` nodes
    rev_adj: Dict[Tuple[int, ...], List[Tuple[int, ...]]] = {}
    out_deg: Dict[Tuple[int, ...], int] = {}
    for u, nbrs in adj.items():
        out_deg[u] = len(nbrs)
        for v in nbrs:
            rev_adj.setdefault(v, []).append(u)
    peel = deque([u for u, d in out_deg.items() if d == 0])
    dead = set(peel)
    while peel:
        v = peel.popleft()
        for u in rev_adj.get(v, ()):
            if u not in dead:
                out_deg[u] -= 1
                if out_deg[u] == 0:
                    dead.add(u)
                    peel.append(u)
    buggy_reports_feasible = init_s not in dead

    # Corrected Kahn peeling restricted to expanded nodes
    exp_out: Dict[Tuple[int, ...], int] = {u: sum(1 for v in nbrs if v in adj) for u, nbrs in adj.items()}
    exp_rev: Dict[Tuple[int, ...], List[Tuple[int, ...]]] = {}
    for u, nbrs in adj.items():
        for v in nbrs:
            if v in adj:
                exp_rev.setdefault(v, []).append(u)
    peel2 = deque([u for u, d in exp_out.items() if d == 0])
    dead2 = set(peel2)
    while peel2:
        v = peel2.popleft()
        for u in exp_rev.get(v, ()):
            if u not in dead2:
                exp_out[u] -= 1
                if exp_out[u] == 0:
                    dead2.add(u)
                    peel2.append(u)
    corrected_reports_feasible = init_s not in dead2
    return {
        "truncated": truncated,
        "expanded_nodes": len(adj),
        "buggy_reports_feasible": buggy_reports_feasible,
        "corrected_reports_feasible": corrected_reports_feasible,
    }


def direct_cyclic_witness_check(n: int, q: int, batches: Sequence[int], overlap: bool, regime: int, b: int = 1, a: int = 1, steps: int = 35) -> bool:
    """Direct bipartite-matching verification of cyclic witness schedules."""
    p = len(batches)
    assert sum(batches) == n
    lane_install = [0] * n
    batch_ranges = []
    pos = 0
    for sz in batches:
        batch_ranges.append(list(range(pos, pos + sz)))
        pos += sz

    for t in range(steps):
        cur_batch = set(batch_ranges[t % p])
        out_lanes = [i for i in range(n) if i not in cur_batch]
        all_lanes = list(range(n))
        adj_out = [list(range(lane_install[i], t + 1)) for i in out_lanes]
        adj_all = [list(range(lane_install[i], t + 1)) for i in all_lanes]
        m_out = max_bipartite_matching(adj_out, t + 1)
        m_all = max_bipartite_matching(adj_all, t + 1)
        m_unauth = m_all if overlap else m_out
        if regime == 3:
            if m_unauth + b >= q:
                return False
        else:
            if 2 * q - n <= m_unauth + b:
                return False
        if len(cur_batch) + b + a + m_out > n - q:
            return False
        for i in cur_batch:
            lane_install[i] = t + 1
    return True


def run_campaign_e() -> dict:
    """Clean-room reproduction & forensic defect audit for Campaign E."""
    scan_agree = 0
    min_found = {}
    for regime, max_n in ((3, 16), (4, 36)):
        for overlap in (False, True):
            key = f"R{regime}_{'overlap' if overlap else 'revoc'}"
            for n in range(1, max_n + 1):
                for q in range(1, n + 1):
                    t13f = theorem_13f_feasible(n, q, 1, 1, overlap, regime) is not None
                    pareto = pareto_arbitrary_one_step(n, q, 1, 1, overlap, regime)
                    assert t13f == pareto, f"Mismatch {key} n={n} q={q}: {t13f} vs {pareto}"
                    scan_agree += 1
                    if t13f and key not in min_found:
                        min_found[key] = (n, q)
    assert min_found == {
        "R3_revoc": (12, 3),
        "R3_overlap": (14, 4),
        "R4_revoc": (30, 18),
        "R4_overlap": (32, 19),
    }

    grid_agree = 0
    grid_feasible = 0
    quad_gap = 0
    for b in (0, 1, 2):
        for a in (0, 1, 2):
            for overlap in (False, True):
                for regime, max_n in ((3, 22), (4, 28)):
                    for n in range(2, max_n + 1):
                        for q in range(1, n + 1):
                            t13f = theorem_13f_feasible(n, q, b, a, overlap, regime) is not None
                            pareto = pareto_arbitrary_one_step(n, q, b, a, overlap, regime)
                            assert t13f == pareto
                            grid_agree += 1
                            if t13f:
                                grid_feasible += 1
                            if regime == 3:
                                rhs = n - 2 * b - a + (1 if not overlap else 0)
                                quad_ok = rhs > 0 and (rhs * rhs >= 8 * n)
                            else:
                                rhs = n - 3 * b - 2 * a + 1 + (1 if not overlap else 0)
                                quad_ok = rhs > 0 and (rhs * rhs >= 24 * n)
                            if t13f:
                                assert quad_ok
                            elif quad_ok:
                                quad_gap += 1
    assert grid_agree == 11826 and grid_feasible == 1030 and quad_gap == 2846

    assert direct_cyclic_witness_check(14, 5, [5, 5, 4], True, 3)
    assert direct_cyclic_witness_check(14, 4, [7, 7], True, 3)
    assert direct_cyclic_witness_check(12, 4, [4, 4, 4], False, 3)
    assert direct_cyclic_witness_check(12, 3, [6, 6], False, 3)
    assert direct_cyclic_witness_check(32, 19, [8, 8, 8, 8], True, 4)
    assert direct_cyclic_witness_check(30, 18, [6, 6, 6, 6, 6], False, 4)

    # Correlated 2-lane outage witness: a=2 breaks (14,5) R3 overlap, min becomes (15,5) with [5,5,5]
    assert theorem_13f_feasible(14, 5, 1, 2, True, 3) is None
    assert direct_cyclic_witness_check(15, 5, [5, 5, 5], True, 3, b=1, a=2)

    defect_demo = reproduce_capped_bfs_ghost_edge_defect(29, 18, True, regime=4, max_states=400)
    assert defect_demo["truncated"] and defect_demo["buggy_reports_feasible"] and not defect_demo["corrected_reports_feasible"]

    return {
        "threshold_scan_agreements": scan_agree,
        "min_architectures": min_found,
        "grid_agreements": grid_agree,
        "grid_feasible": grid_feasible,
        "quadratic_integrality_gaps": quad_gap,
        "cyclic_witnesses_verified": 6,
        "bfs_ghost_edge_defect_reproduced": defect_demo,
        "discrepancies": 0,
    }


# ===========================================================================
# CAMPAIGN F: Theorem 13g Reactive Defense Minimax
# ===========================================================================

def theorem_13g_formula(N: int, k: int, A: int, mu: int, phi: int) -> Tuple[Optional[int], int, int, Optional[int]]:
    c_stat = (N - 1) // (k - 1)
    if A < k:
        return 0, 0, c_stat, None
    if mu >= k - 1 or A >= N:
        return c_stat, c_stat, c_stat, None
    r = k - 1 - mu
    J = 1 + (A + phi - k) // r
    ub = min(c_stat, J)
    thm_exact = J if N >= k * J else None
    return thm_exact, ub, c_stat, J


def exact_reactive_minimax(N: int, k: int, A: int, mu: int, phi: int) -> int:
    def prune(states: Set[Tuple[int, int, int, int]]) -> Tuple[Tuple[int, int, int, int], ...]:
        res: List[Tuple[int, int, int, int]] = []
        for cand in sorted(states, key=lambda x: (-x[0], x[1], x[2], x[3])):
            u, a, fn, fp = cand
            if not any(ku >= u and ka <= a and kfn <= fn and kfp <= fp for ku, ka, kfn, kfp in res):
                res.append(cand)
        return tuple(res)

    @lru_cache(None)
    def solve(t: int, belief: Tuple[Tuple[int, int, int, int], ...]) -> float:
        if t == N:
            return 0

        def step_after(b_cur: Tuple[Tuple[int, int, int, int], ...]) -> float:
            for u, a, _, _ in b_cur:
                if u >= k or (u + 1 >= k and a + 1 <= A):
                    return math.inf
            worst = 0.0
            for y in (0, 1):
                nxt: Set[Tuple[int, int, int, int]] = set()
                for u, a, fn, fp in b_cur:
                    if y == 0:
                        nxt.add((u, a, fn, fp))
                        if a + 1 <= A and fn + 1 <= mu:
                            nxt.add((u + 1, a + 1, fn + 1, fp))
                    else:
                        if fp + 1 <= phi:
                            nxt.add((u, a, fn, fp + 1))
                        if a + 1 <= A:
                            nxt.add((u + 1, a + 1, fn, fp))
                if nxt:
                    val = solve(t + 1, prune(nxt))
                    if val == math.inf:
                        return math.inf
                    if val > worst:
                        worst = val
            return worst

        best = step_after(belief)
        if t > 0:
            b_res = prune({(0, a, fn, fp) for _, a, fn, fp in belief})
            c_res = step_after(b_res)
            if c_res < math.inf:
                best = min(best, 1 + c_res)
        return best

    ans = solve(0, ((0, 0, 0, 0),))
    assert ans != math.inf
    return int(ans)


def run_campaign_f() -> dict:
    """Clean-room reproduction & boundary checks for Campaign F."""
    total_1512 = 0
    thm_exact_cnt = 0
    all_eq_min = 0
    for N in range(2, 9):
        for k in range(2, 5):
            for A in range(1, 7):
                for mu in range(0, 4):
                    for phi in range(0, 3):
                        opt = exact_reactive_minimax(N, k, A, mu, phi)
                        thm_ex, ub, c_stat, J = theorem_13g_formula(N, k, A, mu, phi)
                        assert opt <= ub
                        if thm_ex is not None:
                            assert opt == thm_ex
                            thm_exact_cnt += 1
                        if opt == ub:
                            all_eq_min += 1
                        total_1512 += 1
    assert total_1512 == 1512 and thm_exact_cnt == 1402 and all_eq_min == 1512

    curves = [
        (16, 4, 6, 0, [1, 2, 3, 5]),
        (15, 4, 7, 1, [2, 3, 4, 4]),
        (18, 5, 8, 0, [1, 2, 2, 4, 4]),
    ]
    curve_pts = 0
    for N, k, A, phi, expected in curves:
        for mu, exp_val in enumerate(expected):
            assert exact_reactive_minimax(N, k, A, mu, phi) == exp_val
            curve_pts += 1

    return {
        "baseline_1512_total": total_1512,
        "theorem_13g_exact_cases": thm_exact_cnt,
        "all_min_cstatic_J_exact": all_eq_min,
        "phase_transition_points_verified": curve_pts,
        "discrepancies": 0,
    }


# ===========================================================================
# CAMPAIGN G: Selective Renewal, Thm 13h, Thm 13i Disjoint, Thm 13j Reuse
# ===========================================================================

def theorem_8_selective_dp(prices: Sequence[int], q: int, b: int, loads: Sequence[int], a: int = 0, regime: int = 3) -> Optional[int]:
    n = len(prices)
    if regime == 4:
        k_eff = min(2 * q - n - b, n - q - b - a + 1)
    else:
        k_eff = min(q - b, n - q - b - a + 1) if a > 0 else (q - b)
    if k_eff <= 0:
        return None
    N = len(loads)
    sorted_p = sorted(prices)
    pref = [0]
    for p in sorted_p:
        pref.append(pref[-1] + p)
    best: Dict[int, int] = {0: 0}
    for end in range(1, N + 1):
        demand = 0
        choices = []
        for start in range(end - 1, -1, -1):
            demand += loads[start]
            if demand >= k_eff:
                break
            if start == 0:
                choices.append(0)
            elif start in best:
                cnt = n - k_eff + 1 + demand
                if cnt <= n:
                    choices.append(best[start] + pref[cnt])
        if choices:
            best[end] = min(choices)
    return best.get(N)


def thm13i_sync_dp(domain_prices: Sequence[Sequence[int]], b: int, q: int, loads: Sequence[int]) -> Optional[int]:
    n = sum(len(dp) for dp in domain_prices)
    N = len(loads)
    max_sz = max(len(dp) for dp in domain_prices)
    sorted_doms = [sorted(dp) for dp in domain_prices]

    def p_disj(K: int) -> Optional[int]:
        best = None
        for tau in range(0, max_sz + 1):
            pool = []
            for dp in sorted_doms:
                pool.extend(dp[:min(tau, len(dp))])
            need = K + b * tau
            if len(pool) >= need:
                pool.sort()
                cost = sum(pool[:need])
                if best is None or cost < best:
                    best = cost
        return best

    max_DB = sum(sorted((len(dp) for dp in domain_prices), reverse=True)[:b])
    k_free = q - max_DB
    best: Dict[int, int] = {0: 0}
    for end in range(1, N + 1):
        demand = 0
        choices = []
        for start in range(end - 1, -1, -1):
            demand += loads[start]
            if start == 0:
                if demand < k_free:
                    choices.append(0)
            elif start in best:
                sc = p_disj(n - q + 1 + demand)
                if sc is not None:
                    choices.append(best[start] + sc)
        if choices:
            best[end] = min(choices)
    return best.get(N)


def thm13i_decoupled_dp(domain_prices: Sequence[Sequence[int]], q: int, loads: Sequence[int]) -> Optional[int]:
    """Exact asynchronous DP when b = m - 1 (Theorem 13i decoupled case)."""
    n = sum(len(dp) for dp in domain_prices)
    tot = 0
    for dp in domain_prices:
        k_i = len(dp) - (n - q)
        c_i = theorem_8_selective_dp(dp, k_i, 0, loads)
        if c_i is None:
            return None
        tot += c_i
    return tot


def thm13j_reuse_dp(weights: Sequence[int], loads: Sequence[int], d: int, r: int) -> int:
    cap = r + 1
    states: Dict[Tuple[int, ...], int] = {(0,) * d: 0}
    for w, c in zip(weights, loads):
        nxt: Dict[Tuple[int, ...], int] = {}
        for st, cost in states.items():
            seen_vals: Set[int] = set()
            for v in range(d):
                if st[v] in seen_vals:
                    continue
                seen_vals.add(st[v])
                new_load = min(cap, st[v] + c)
                new_st = tuple(sorted(st[:v] + (new_load,) + st[v + 1:]))
                new_c = cost + (w if new_load == cap else 0)
                if new_st not in nxt or new_c < nxt[new_st]:
                    nxt[new_st] = new_c
        states = nxt
    return min(states.values())


def thm13j_brute_force(weights: Sequence[int], loads: Sequence[int], d: int, r: int) -> int:
    N = len(weights)
    best = sum(weights) + 1
    for plan in product(range(d), repeat=N):
        used = [0] * d
        exp = 0
        for v, w, c in zip(plan, weights, loads):
            used[v] += c
            if used[v] >= r + 1:
                exp += w
        if exp < best:
            best = exp
    return best


def verify_thm13h_vc_instance(n_v: int, edges: Sequence[Tuple[int, int]]) -> Tuple[int, int]:
    """Build exact Theorem 13h reduction instance and compare schedule OPT vs VC(G)+1."""
    # n = n_v + 1 lanes (vertices 0..n_v-1, extra lane u = n_v), q = n, N = 3, unit loads, unit prices
    n = n_v + 1
    q = n
    # Exact VC(G)
    vc = n_v
    for sz in range(n_v + 1):
        found = False
        for comb in combinations(range(n_v), sz):
            cs = set(comb)
            if all(u in cs or v in cs for u, v in edges):
                vc = sz
                found = True
                break
        if found:
            break
    # Exact schedule enumeration over t=1 and t=2 renewals (cost = |R_1| + |R_2|)
    # Note: for N=3, safety at t=0,1 automatic; at t=2 for each edge e=(u,v), let C_e = {u, v, n_v}.
    # Need m_2(C_e) <= 2 (since n - 3 persistent lanes controlled by root r_e => q - 1 - (n - 3) = 2).
    # Enumerate subsets R_1, R_2 <= {0..n-1} up to total size vc + 2
    opt = 2 * n
    for r1_sz in range(vc + 2):
        for r1 in combinations(range(n), r1_sz):
            s1 = set(r1)
            for r2_sz in range(vc + 2 - r1_sz):
                if r1_sz + r2_sz >= opt:
                    break
                for r2 in combinations(range(n), r2_sz):
                    s2 = set(r2)
                    ok = True
                    for u, v in edges:
                        comp = (u, v, n_v)
                        # check matching of comp against {0,1,2} where install time is 2 if in s2, 1 if in s1\s2, else 0
                        adj = []
                        for x in comp:
                            if x in s2:
                                adj.append([2])
                            elif x in s1:
                                adj.append([1, 2])
                            else:
                                adj.append([0, 1, 2])
                        if max_bipartite_matching(adj, 3) > 2:
                            ok = False
                            break
                    if ok:
                        opt = r1_sz + r2_sz
                        break
    return opt, vc + 1


def run_campaign_g(raw_records: dict) -> dict:
    """Clean-room reproduction & adversarial testing for Campaign G."""
    # 1. Manuscript fixtures
    assert theorem_8_selective_dp([1, 1, 1, 1, 100], 4, 1, [1] * 6) == 16
    assert theorem_8_selective_dp([1, 1, 1, 1, 1, 1, 1, 100], 4, 1, [1] * 6, a=1) == 28
    assert theorem_8_selective_dp([1] * 11 + [100], 8, 1, [1] * 6, regime=4) == 44
    assert theorem_8_selective_dp([1, 1, 1, 1], 4, 1, [1] * 6) == 8

    # Crucial manuscript typo check on Page 38 ("q=4" vs "q=6" for disjoint sync=66 vs async=56):
    # Under q=4 with n=6, b=1, |D0|=|D1|=3: infeasible!
    assert thm13i_sync_dp([[1, 1, 100], [10, 10, 10]], 1, 4, [1] * 5) is None
    assert thm13i_decoupled_dp([[1, 1, 100], [10, 10, 10]], 4, [1] * 5) is None
    # Under q=6 (giving free prefix length 2 and k_i = 3): sync=66, async=56!
    assert thm13i_sync_dp([[1, 1, 100], [10, 10, 10]], 1, 6, [1] * 5) == 66
    assert thm13i_decoupled_dp([[1, 1, 100], [10, 10, 10]], 6, [1] * 5) == 56

    # Nonuniform reuse exposure=20 fixture (d=2, r=3, four loads of 2, four weights of 10)
    assert thm13j_reuse_dp([10, 10, 10, 10], [2, 2, 2, 2], 2, 3) == 20
    assert thm13j_brute_force([10, 10, 10, 10], [2, 2, 2, 2], 2, 3) == 20

    # 2. Selective renewal DP vs brute-force schedule + bipartite matching (300 trials)
    rng = random.Random(1461)
    sel_agree = 0
    for _ in range(300):
        n = rng.randint(3, 4)
        N = rng.randint(3, 4)
        b = rng.randint(0, 1)
        q = rng.randint(1, n)
        loads = [rng.randint(0, 2) for _ in range(N)]
        prices = [rng.randint(1, 20) for _ in range(n)]
        dp_val = theorem_8_selective_dp(prices, q, b, loads)
        # Brute-force over subset choices at t=1..N-1
        all_subs = [tuple(c) for k in range(n + 1) for c in combinations(range(n), k)]
        bf_val = None
        for seq in product(all_subs, repeat=N - 1):
            cost = sum(prices[i] for s in seq for i in s)
            if bf_val is not None and cost >= bf_val:
                continue
            install = [0] * n
            ok = True
            slots = []
            for t in range(N):
                slots.extend([t] * loads[t])
                if t > 0:
                    for i in seq[t - 1]:
                        install[i] = t
                # check worst matching of n-b lanes? By symmetry/exhaustiveness check all (n choose b) complements!
                for perm_set in combinations(range(n), b):
                    ps = set(perm_set)
                    adj = [[idx for idx, st in enumerate(slots) if st >= install[i]] for i in range(n) if i not in ps]
                    if b + max_bipartite_matching(adj, len(slots)) >= q:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                bf_val = cost
        assert dp_val == bf_val
        sel_agree += 1

    # 3. Theorem 13h Vertex Cover reductions (150 graphs, n_v in 3..5)
    rng_vc = random.Random(1462)
    vc_agree = 0
    for _ in range(150):
        n_v = rng_vc.randint(3, 5)
        all_e = list(combinations(range(n_v), 2))
        edges = [e for e in all_e if rng_vc.random() < 0.45]
        if not edges:
            edges = [rng_vc.choice(all_e)]
        opt, pred = verify_thm13h_vc_instance(n_v, edges)
        assert opt == pred
        vc_agree += 1

    # 4. Theorem 13j non-uniform reuse (500 trials, including c_t = 0 cases!)
    rng_j = random.Random(1464)
    reuse_agree = 0
    zero_def_pos_exp = 0
    for idx in range(500):
        d = rng_j.randint(2, 3)
        N = rng_j.randint(4, 6)
        r = rng_j.randint(1, 4)
        loads = [0 if (idx < 50 and i == N - 1) else rng_j.randint(1, max(2, r)) for i in range(N)]
        weights = [rng_j.randint(1, 20) for _ in range(N)]
        dp_val = thm13j_reuse_dp(weights, loads, d, r)
        bf_val = thm13j_brute_force(weights, loads, d, r)
        assert dp_val == bf_val
        reuse_agree += 1
        if sum(loads) <= d * r and dp_val > 0:
            zero_def_pos_exp += 1

    return {
        "selective_dp_agreements": sel_agree,
        "thm13h_vc_agreements": vc_agree,
        "thm13j_reuse_agreements": reuse_agree,
        "thm13j_zero_deficit_pos_exposure": zero_def_pos_exp,
        "page38_q4_infeasible_confirmed": True,
        "page38_q6_matches_66_vs_56": True,
        "discrepancies": 0,
    }


# ===========================================================================
# CAMPAIGN H: Theorem 13d Polymatroid Shannon Entropy Bounds
# ===========================================================================

def exact_shannon_entropy(dist: Dict[Tuple[int, ...], Fraction], cols: Sequence[int]) -> float:
    """Compute exact marginal Shannon entropy H(X_cols) in bits from rational probabilities."""
    if not cols:
        return 0.0
    marg: Dict[Tuple[int, ...], Fraction] = {}
    for vec, prob in dist.items():
        if prob == 0:
            continue
        key = tuple(vec[c] for c in cols)
        marg[key] = marg.get(key, Fraction(0)) + prob
    h = 0.0
    for prob in marg.values():
        p_f = float(prob)
        if p_f > 0.0:
            h -= p_f * math.log2(p_f)
    return h


def exact_cond_entropy(dist: Dict[Tuple[int, ...], Fraction], S: Sequence[int], I: Sequence[int]) -> float:
    S_u_I = sorted(set(S) | set(I))
    return exact_shannon_entropy(dist, S_u_I) - exact_shannon_entropy(dist, sorted(set(I)))


def exact_map_pguess(dist: Dict[Tuple[int, ...], Fraction], S: Sequence[int], I: Sequence[int]) -> Fraction:
    """Exact rational Bayes-optimal MAP guessing probability P_guess(X_S | X_I)."""
    fibers: Dict[Tuple[int, ...], Dict[Tuple[int, ...], Fraction]] = {}
    I_s = sorted(set(I))
    S_s = sorted(set(S))
    for vec, prob in dist.items():
        if prob == 0:
            continue
        ik = tuple(vec[c] for c in I_s)
        sk = tuple(vec[c] for c in S_s)
        b = fibers.setdefault(ik, {})
        b[sk] = b.get(sk, Fraction(0)) + prob
    return sum((max(b.values()) for b in fibers.values()), Fraction(0))


def run_campaign_h() -> dict:
    """Clean-room reproduction & adversarial testing for Campaign H."""
    from common import is_transversal_independent, transversal_rank

    # 1. Reproduce all 3 Section 3.14 witnesses
    # (a) Mixture triple: 1/2 uniform identical + 1/2 uniform independent over {0,1}^3
    mix: Dict[Tuple[int, ...], Fraction] = {}
    for x in product((0, 1), repeat=3):
        p = Fraction(1, 16)
        if x[0] == x[1] == x[2]:
            p += Fraction(1, 4)
        mix[x] = p
    assert abs(exact_shannon_entropy(mix, [0]) - 1.0) < 1e-11
    assert abs(exact_shannon_entropy(mix, [0, 1]) - (3 - 0.75 * math.log2(3))) < 1e-9
    assert abs(exact_shannon_entropy(mix, [0, 1, 2]) - (4 - 0.625 * math.log2(5))) < 1e-9
    assert exact_map_pguess(mix, [0, 1, 2], [0, 1]) == Fraction(3, 4)

    # (b) Min-entropy submodularity counterexample: uniform on {000, 001, 010, 100}
    sub_cex = {v: Fraction(1, 4) for v in ((0, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0))}
    hinf_1 = -math.log2(float(exact_map_pguess(sub_cex, [0], [])))
    hinf_12 = -math.log2(float(exact_map_pguess(sub_cex, [0, 1], [])))
    hinf_13 = -math.log2(float(exact_map_pguess(sub_cex, [0, 2], [])))
    hinf_123 = -math.log2(float(exact_map_pguess(sub_cex, [0, 1, 2], [])))
    assert hinf_12 + hinf_13 < hinf_1 + hinf_123

    # (c) Spiked 256-symbol distribution
    h_spiked = -0.75 * math.log2(0.75) - 255 * (0.25 / 255) * math.log2(0.25 / 255)
    assert abs(h_spiked - 2.809866) < 1e-5
    assert 0.75 / (2 ** (-h_spiked)) > 5.25

    # 2. Randomized Theorem 13d polymatroid entropy check (1,000 distributions)
    rng = random.Random(1471)
    tol = 1e-11
    dists_checked = 0
    subset_checks = 0
    strict_loss_cnt = 0
    submod_viol = 0
    for _ in range(1000):
        n = rng.randint(3, 4)
        alpha = rng.choice([2, 3])
        supp_sz = rng.randint(4, min(12, alpha ** n))
        universe = list(product(range(alpha), repeat=n))
        chosen = rng.sample(universe, supp_sz)
        wts = [rng.randint(1, 10) for _ in range(supp_sz)]
        tot_w = sum(wts)
        dist = {vec: Fraction(w, tot_w) for vec, w in zip(chosen, wts)}

        n_slots = rng.randint(1, 3)
        caps = [rng.randint(0, 2) for _ in range(n_slots)]
        windows = [[t for t in range(n_slots) if rng.random() < 0.55] for _ in range(n)]
        cap_lim = rng.choice([None, 1, 2])

        def is_ind(sub):
            if cap_lim is not None and len(sub) > cap_lim:
                return False
            return is_transversal_independent(windows, caps, sub)

        def m_rank(sub):
            # truncated transversal rank
            r = transversal_rank(windows, caps, sub)
            return min(r, cap_lim) if cap_lim is not None else r

        L = max(exact_shannon_entropy(dist, [e]) for e in range(n))
        all_E = list(range(n))
        m_E = m_rank(all_E)
        h_E = exact_shannon_entropy(dist, all_E)
        # h_p(E) = min_{U <= E} (L * m(U) + H(E \ U))
        h_p_E = min(
            L * m_rank(U) + exact_shannon_entropy(dist, [e for e in all_E if e not in set(U)])
            for k in range(n + 1)
            for U in combinations(all_E, k)
        )
        Delta_p = L * n - L * m_E - h_E + h_p_E
        indep_sets = [
            list(c)
            for k in range(n + 1)
            for c in combinations(all_E, k)
            if is_ind(c)
        ]

        max_err = 0.0
        for k in range(1, n + 1):
            for S in combinations(all_E, k):
                d0_H = L * (len(S) - m_rank(S))
                d_H = min(exact_cond_entropy(dist, S, I) for I in indep_sets)
                assert -tol <= d0_H - d_H <= Delta_p + tol
                max_err = max(max_err, d0_H - d_H)
                subset_checks += 1
        if Delta_p - max_err > 1e-9:
            strict_loss_cnt += 1
        # Check min-entropy submodularity on {0,1,2}
        h0 = -math.log2(float(exact_map_pguess(dist, [0], [])))
        h1 = -math.log2(float(exact_map_pguess(dist, [1], [])))
        h01 = -math.log2(float(exact_map_pguess(dist, [0, 1], [])))
        h02 = -math.log2(float(exact_map_pguess(dist, [0, 2], [])))
        h012 = -math.log2(float(exact_map_pguess(dist, [0, 1, 2], [])))
        if h01 + h02 < h0 + h012 - 1e-9:
            submod_viol += 1
        dists_checked += 1

    return {
        "section_3_14_witnesses_verified": 3,
        "distributions_checked": dists_checked,
        "subset_checks": subset_checks,
        "strict_loss_of_sharpness_cases": strict_loss_cnt,
        "min_entropy_submodularity_violations": submod_viol,
        "discrepancies": 0,
    }
