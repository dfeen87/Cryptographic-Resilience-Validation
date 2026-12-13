"""Clean-room mathematical primitives for Phase 15A independent qualification.

Implements exact integer, rational (fractions.Fraction), finite-field GF(p),
bipartite matching, Hall/transversal matroid, and Edmonds matroid intersection
with min-max rank-partition certification without importing Phase 11/14 helpers.
"""
from fractions import Fraction
from itertools import combinations
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple


# ---------------------------------------------------------------------------
# Exact bipartite matching & transversal matroid
# ---------------------------------------------------------------------------

def max_bipartite_matching(adj: Sequence[Sequence[int]], n_right: int) -> int:
    """Kuhn augmenting-path maximum bipartite matching cardinality."""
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


def transversal_rank(windows: Sequence[Iterable[int]], capacities: Sequence[int], subset: Iterable[int]) -> int:
    """Exact rank m(subset) in transversal matroid via slot-expanded bipartite matching."""
    sub = list(subset)
    if not sub:
        return 0
    slot_map: List[int] = []
    for t, cap in enumerate(capacities):
        slot_map.extend([t] * cap)
    if not slot_map:
        return 0
    win_sets = [set(windows[i]) for i in sub]
    adj = [[idx for idx, t in enumerate(slot_map) if t in win_sets[pos]] for pos in range(len(sub))]
    return max_bipartite_matching(adj, len(slot_map))


def is_transversal_independent(windows: Sequence[Iterable[int]], capacities: Sequence[int], subset: Iterable[int]) -> bool:
    """True iff subset is completely matchable into eligible capacity-expanded slots."""
    sub = list(subset)
    return transversal_rank(windows, capacities, sub) == len(sub)


def is_truncated_transversal_independent(
    windows: Sequence[Iterable[int]],
    capacities: Sequence[int],
    B_m: int,
    subset: Iterable[int],
) -> bool:
    """Truncated matroid independence: |subset| <= B_m and matchable."""
    sub = list(subset)
    if len(sub) > B_m:
        return False
    return transversal_rank(windows, capacities, sub) == len(sub)


# ---------------------------------------------------------------------------
# Exact GF(p) linear algebra & RREF subspace enumeration
# ---------------------------------------------------------------------------

def gf_rank(rows: Sequence[Sequence[int]], p: int) -> int:
    """Exact row rank over GF(p) via Gaussian elimination."""
    if not rows:
        return 0
    ncols = len(rows[0])
    mat = [[x % p for x in r] for r in rows]
    rank = 0
    for col in range(ncols):
        piv = -1
        for r in range(rank, len(mat)):
            if mat[r][col] != 0:
                piv = r
                break
        if piv == -1:
            continue
        mat[rank], mat[piv] = mat[piv], mat[rank]
        inv = pow(mat[rank][col], p - 2, p)
        mat[rank] = [(val * inv) % p for val in mat[rank]]
        for r in range(len(mat)):
            if r != rank and mat[r][col] != 0:
                factor = mat[r][col]
                mat[r] = [(mat[r][c] - factor * mat[rank][c]) % p for c in range(ncols)]
        rank += 1
    return rank


def gf_rref_basis(rows: Sequence[Sequence[int]], p: int) -> Tuple[List[Tuple[int, ...]], List[int]]:
    """Return RREF nonzero basis rows and pivot column indices over GF(p)."""
    if not rows:
        return [], []
    ncols = len(rows[0])
    mat = [[x % p for x in r] for r in rows]
    rank = 0
    pivots: List[int] = []
    for col in range(ncols):
        piv = -1
        for r in range(rank, len(mat)):
            if mat[r][col] != 0:
                piv = r
                break
        if piv == -1:
            continue
        mat[rank], mat[piv] = mat[piv], mat[rank]
        inv = pow(mat[rank][col], p - 2, p)
        mat[rank] = [(val * inv) % p for val in mat[rank]]
        for r in range(len(mat)):
            if r != rank and mat[r][col] != 0:
                factor = mat[r][col]
                mat[r] = [(mat[r][c] - factor * mat[rank][c]) % p for c in range(ncols)]
        pivots.append(col)
        rank += 1
    return [tuple(mat[i]) for i in range(rank)], pivots


def gf_quotient_projection(
    rows: Sequence[Sequence[int]],
    base_rows: Sequence[Sequence[int]],
    p: int,
) -> Tuple[List[Tuple[int, ...]], int]:
    """Project each row in `rows` modulo span(base_rows) onto non-pivot coordinates of base_rows.

    Actually computes a full basis of span(base_rows + rows) / span(base_rows), returning
    k-dimensional coordinate tuples for each row in `rows` over GF(p)^k.
    """
    ncols = len(rows[0]) if rows else (len(base_rows[0]) if base_rows else 0)
    b_basis, b_pivots = gf_rref_basis(base_rows, p)
    # Reduce rows modulo b_basis
    reduced_rows: List[List[int]] = []
    for row in rows:
        v = [x % p for x in row]
        for brow, pcol in zip(b_basis, b_pivots):
            if v[pcol] != 0:
                fac = v[pcol]
                v = [(v[c] - fac * brow[c]) % p for c in range(ncols)]
        reduced_rows.append(v)
    q_basis, q_pivots = gf_rref_basis(reduced_rows, p)
    k = len(q_basis)
    if k == 0:
        return [() for _ in rows], 0
    # Express each reduced row in coordinates of q_basis (reading its q_pivots entries!).
    # Wait: because q_basis is in RREF, for any v in span(q_basis), v = sum_i v[q_pivots[i]] * q_basis[i]!
    coords = [tuple(v[pc] for pc in q_pivots) for v in reduced_rows]
    return coords, k


def enumerate_rref_subspaces(k: int, p: int) -> List[List[Tuple[int, ...]]]:
    """Enumerate all subspaces W <= GF(p)^k represented by their RREF basis rows."""
    if k == 0:
        return [[]]
    subspaces: List[List[Tuple[int, ...]]] = []

    def gen_for_dim(d: int) -> None:
        for pivs in combinations(range(k), d):
            free_cols = [c for c in range(k) if c not in pivs]
            # Number of free entries: for pivot i (at col pivs[i]), free entries are at columns > pivs[i] not in pivs
            slots: List[Tuple[int, int]] = []
            for r_idx, pc in enumerate(pivs):
                for fc in free_cols:
                    if fc > pc:
                        slots.append((r_idx, fc))
            n_free = len(slots)
            total = p ** n_free
            for code in range(total):
                mat = [[0] * k for _ in range(d)]
                for r_idx, pc in enumerate(pivs):
                    mat[r_idx][pc] = 1
                tmp = code
                for r_idx, fc in slots:
                    mat[r_idx][fc] = tmp % p
                    tmp //= p
                subspaces.append([tuple(row) for row in mat])

    for d in range(k + 1):
        gen_for_dim(d)
    return subspaces


def in_subspace_rref(vec: Tuple[int, ...], rref_rows: Sequence[Tuple[int, ...]], p: int) -> bool:
    """Check if `vec` lies in the span of `rref_rows` over GF(p)."""
    if not rref_rows:
        return all(x == 0 for x in vec)
    k = len(vec)
    v = list(vec)
    for row in rref_rows:
        # find leading 1 of RREF row
        piv = -1
        for c in range(k):
            if row[c] != 0:
                piv = c
                break
        if piv != -1 and v[piv] != 0:
            fac = v[piv]
            v = [(v[c] - fac * row[c]) % p for c in range(k)]
    return all(x == 0 for x in v)


# ---------------------------------------------------------------------------
# Edmonds Unweighted Matroid Intersection + Min-Max Certificate
# ---------------------------------------------------------------------------

def edmonds_matroid_intersection(
    ground: Sequence[int],
    indep1,
    indep2,
) -> Tuple[Set[int], Set[int]]:
    """Exact polynomial-time Edmonds unweighted matroid intersection.

    Returns (I, U) where I is a maximum common independent set in `ground`,
    and U <= ground is the BFS reachable set from X1 at termination, which
    certifies optimality via Edmonds' min-max identity:
        r1(U) + r2(ground \\ U) == |I|.
    """
    E = list(ground)
    I: Set[int] = set()
    while True:
        # Elements not in I that can be added while keeping I+{e} independent in M1 / M2
        X1 = [e for e in E if e not in I and indep1(I | {e})]
        X2 = {e for e in E if e not in I and indep2(I | {e})}
        # Check direct singleton augmentation
        direct = [e for e in X1 if e in X2]
        if direct:
            I.add(direct[0])
            continue

        # Build directed exchange graph:
        # For y in E \ I, x in I:
        #   edge x -> y if (I \ {x}) U {y} in I1 (i.e. adding y to I creates circuit containing x in M1)
        #   edge y -> x if (I \ {x}) U {y} in I2
        # Wait: standard orientation:
        #   source -> X1
        #   x in I -> y in E\I if (I\{x})U{y} in I1  (if y not in I, wait: standard is:
        #     if indep1(I U {y}), y in X1; otherwise for x in I, x -> y if indep1((I\{x})U{y}).
        #     if indep2(I U {y}), y in X2; otherwise for x in I, y -> x if indep2((I\{x})U{y}).
        #   Wait! Let's check orientation carefully so BFS from X1 reaching X2 yields alternating path,
        #   and unreachable / reachable partition U certifies r1(U) + r2(E\U) = |I|!
        # Let's check orientation:
        # Suppose path X1 -> x1 -> y1 -> x2 -> ... -> X2:
        #   y0 in X1 (indep1(I U {y0})). If edge y0 -> x1 exists when (I\{x1})U{y0} in I2,
        #   then swapping y0 in and x1 out preserves I2!
        #   Then edge x1 -> y1 exists when (I\{x1})U{y1} in I1, swapping x1 out and y1 in preserves I1!
        #   Finally y_k in X2 (indep2(I U {y_k})) finishes I2!
        # Let's verify the min-max set U when BFS from X1 CANNOT reach X2!
        # Let R be the set of vertices in E reachable from X1 via:
        #   y in E\I -> x in I iff indep2((I\{x})U{y})
        #   x in I   -> y in E\I iff indep1((I\{x})U{y})
        # Wait: if y in E\I is NOT in R, could y be added to I in M1? NO, because X1 <= R!
        # Could (I \ R) have a y in E\I \ R that can exchange with x in I cap R in M1? No, because then x -> y would put y in R!
        # Therefore, NO element of (E \ I) \ R can enter I in M1 using only elements outside I \ R -> span1(I cap (E\R))? Wait:
        # Check which side gives r1 and r2!
        # If edge y -> x is M2 and x -> y is M1, and R is reachable from X1:
        #   - For any y in (E\I) \ R: y is NOT in X1, so I U {y} is dependent in M1; and no x in I cap R has x -> y, so (I cap R) U (I \ R) = I:
        #     actually ALL elements x in I that could be replaced by y in M1 must NOT be in R (so x in I \ R)!
        #     Hence the unique M1-circuit of I U {y} is contained in (I \ R) U {y}!
        #     Thus r1(E \ R) = |I \ R|!!
        #   - And for any y in (E\I) cap R: y is NOT in X2 (since R misses X2!), so I U {y} is dependent in M2;
        #     and no x in I \ R has y -> x (else x would be in R!), so the unique M2-circuit of I U {y} is contained in (I cap R) U {y}!
        #     Thus r2(R) = |I cap R|!!
        #   - Therefore r1(E \ R) + r2(R) = |I \ R| + |I cap R| = |I|!!
        # Setting U = E \ R gives r1(U) + r2(E \ U) = |I|!!
        from collections import deque

        adj: Dict[int, List[int]] = {e: [] for e in E}
        outside = [e for e in E if e not in I]
        inside = list(I)
        for y in outside:
            for x in inside:
                cand = (I - {x}) | {y}
                if indep2(cand):
                    adj[y].append(x)
                if indep1(cand):
                    adj[x].append(y)

        parent: Dict[int, Optional[int]] = {}
        q: deque = deque()
        for y in X1:
            parent[y] = None
            q.append(y)

        target: Optional[int] = None
        while q:
            u = q.popleft()
            if u in X2:
                target = u
                break
            for v in adj[u]:
                if v not in parent:
                    parent[v] = u
                    q.append(v)

        if target is None:
            R = set(parent.keys())
            U = set(E) - R
            return I, U

        # Augment along shortest path from X1 to target
        path = []
        cur: Optional[int] = target
        while cur is not None:
            path.append(cur)
            cur = parent[cur]
        for v in path:
            if v in I:
                I.remove(v)
            else:
                I.add(v)
