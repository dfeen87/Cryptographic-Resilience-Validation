"""Shared clean-room primitives for Phase 15B qualification and verification.

Reuses verified independent primitives from Phase 15A where identical while
providing Phase 15B deterministic SHA-256 checks, Kuhn bipartite matching,
exact capped Hall matching, and async/sync DP evaluators without touching frozen
Phase 10/11/14/15A artifacts.
"""
from fractions import Fraction
import hashlib
from itertools import combinations, product
from pathlib import Path
import shutil
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple
import subprocess


def repo_root() -> Path:
    """Return the repository root containing `experiments/phase15b`."""
    return Path(__file__).resolve().parents[2]


def sha256_file(path: Path) -> str:
    """Compute hex SHA-256 digest of a file."""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def max_bipartite_matching(adj: Sequence[Sequence[int]], n_right: int) -> int:
    """Clean-room Kuhn augmenting-path maximum bipartite matching."""
    match_r = [-1] * n_right

    def dfs(u: int, vis: List[bool]) -> bool:
        for v in adj[u]:
            if not vis[v]:
                vis[v] = True
                if match_r[v] == -1 or dfs(match_r[v], vis):
                    match_r[v] = u
                    return True
        return False

    total = 0
    for u in range(len(adj)):
        if dfs(u, [False] * n_right):
            total += 1
    return total


def max_matching_from_ages(ages: Sequence[int]) -> int:
    """Compute exact nested-window maximum matching rank from positive integer ages.

    Given lane ages L_i = t - s_i(t) + 1 >= 1 (desc or unsorted), Hall's
    nested-window theorem gives m = min_{k >= 1} (#{i : L_i >= k} + k - 1).
    """
    if not ages:
        return 0
    m = max(ages)
    s = [0] * (m + 3)
    for L in ages:
        s[L] += 1
    for k in range(m, 0, -1):
        s[k] += s[k + 1]
    return min(s[k] + k - 1 for k in range(1, m + 2))


def thm13i_sync_dp(domain_prices: Sequence[Sequence[int]], b: int, q: int, loads: Sequence[int]) -> Optional[int]:
    """Exact synchronized disjoint-domain renewal DP across tau cutoffs."""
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


def exact_async_small(domain_prices: Sequence[Sequence[int]], b: int, q: int, loads: Sequence[int]) -> Optional[int]:
    """Exact state-based asynchronous disjoint-domain renewal optimizer for small instances."""
    m = len(domain_prices)
    n = sum(len(dp) for dp in domain_prices)
    N = len(loads)
    max_DB = sum(sorted((len(dp) for dp in domain_prices), reverse=True)[:b])
    if max_DB + loads[0] >= q:
        return None
    states = {tuple((0,) * len(dp) for dp in domain_prices): 0}
    dom_masks = [
        [(mask, sum(prices[i] for i in range(len(prices)) if (mask >> i) & 1))
         for mask in range(1 << len(prices))]
        for prices in domain_prices
    ]
    b_tuples = list(combinations(range(m), b))
    for t in range(1, N):
        C = [sum(loads[j:t + 1]) for j in range(t + 1)]
        needs = [n - q + 1 + C[j] for j in range(t + 1)]
        dom_trans = [{} for _ in range(m)]
        for d in range(m):
            sd = len(domain_prices[d])
            for dst in {st[d] for st in states}:
                best_nst: Dict[Tuple[int, ...], int] = {}
                for mask, add_c in dom_masks[d]:
                    nst_d = tuple(t if (mask >> i) & 1 else dst[i] for i in range(sd))
                    if nst_d not in best_nst or add_c < best_nst[nst_d]:
                        best_nst[nst_d] = add_c
                dom_trans[d][dst] = [
                    (nst_d, tuple(sum(1 for x in nst_d if x >= j) for j in range(t + 1)), add_c)
                    for nst_d, add_c in best_nst.items()
                ]
        nxt: Dict[Tuple[Tuple[int, ...], ...], int] = {}
        for st, cost in states.items():
            for picks in product(*(dom_trans[d][st[d]] for d in range(m))):
                vecs = [p[1] for p in picks]
                tot_vec = [sum(vecs[d][j] for d in range(m)) for j in range(t + 1)]
                if all(any(tot_vec[j] - sum(vecs[d][j] for d in B) >= needs[j] for j in range(t + 1)) for B in b_tuples):
                    nc = cost + sum(p[2] for p in picks)
                    nst = tuple(p[0] for p in picks)
                    if nst not in nxt or nc < nxt[nst]:
                        nxt[nst] = nc
        states = nxt
        if not states:
            return None
    return min(states.values())


def run_z3_script(smt2: str, z3_bin: Optional[str] = None) -> str:
    """Run an SMT-LIB2 string via Z3 CLI and return stripped stdout."""
    resolved = z3_bin or shutil.which("z3")
    if resolved is None and Path("/opt/homebrew/bin/z3").exists():
        resolved = "/opt/homebrew/bin/z3"
    if resolved is None:
        raise FileNotFoundError("z3 binary not found on PATH or /opt/homebrew/bin/z3")
    proc = subprocess.run([resolved, "-in"], input=smt2, text=True, capture_output=True)
    if proc.returncode != 0 and "unsat" not in proc.stdout and "sat" not in proc.stdout:
        raise RuntimeError(f"Z3 failed ({proc.returncode}): {proc.stderr}\n{proc.stdout}")
    return proc.stdout.strip()
