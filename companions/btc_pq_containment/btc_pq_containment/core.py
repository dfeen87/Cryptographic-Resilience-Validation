"""Exact Section 3-4 solver (Theorems 1 & 2) and deterministic output helpers.

Implements:
- Finite worlds, granted failure Q, persistent root domains R, discrepancy
  scopes D, time-limited mobile capacities c_s, tokens (D_i, A_i), and probes.
- Theorem 1: exact joint persistent cost rho(S) via earliest-deadline reduction,
  inclusion-minimal Hall-deficient circuits C, and exact minimum hitting set tau.
- Theorem 2: exact admissibility check rho(empty) <= b, universal containment
  equivalence min_j rho({j}) > b, and aligned per-world max exposure E(b; w).
- Section 3 conservation check: Y_t + Z_t + e_t = Y_0 + G_t.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations, product
import json
from typing import Any, Iterable, Sequence

CONDITIONAL_DISCLAIMER = (
    "CONDITIONAL FINITE-WORLD WITNESSES UNDER GRANTED FAILURE Q: "
    "These results establish neither probability nor deployment assurance "
    "nor quantum resistance."
)

CONDITIONAL_WITNESS_TAGS: dict[str, Any] = {
    "witness_nature": "conditional_finite_world_witness_under_granted_failure_Q",
    "granted_failure_Q": "secp256k1 classical ECDSA/Schnorr signature primitive break",
    "establishes_probability": False,
    "establishes_deployment_assurance": False,
    "establishes_quantum_resistance": False,
    "disclaimer": CONDITIONAL_DISCLAIMER,
}


def fraction_to_dict(value: Fraction) -> dict[str, Any]:
    """Serialize an exact Fraction deterministically without precision loss."""
    pct = value * 100
    decimal_str = f"{float(value):.6f}".rstrip("0").rstrip(".")
    if not decimal_str:
        decimal_str = "0"
    pct_str = f"{float(pct):.4f}".rstrip("0").rstrip(".")
    if not pct_str:
        pct_str = "0"
    return {
        "numerator": value.numerator,
        "denominator": value.denominator,
        "decimal": decimal_str,
        "percent": f"{pct_str}%",
    }


def canonical_json_dumps(payload: Any) -> str:
    """Serialize payload to deterministic, trailing-newline canonical JSON."""
    return json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def format_cost(cost: int | None) -> str:
    """Format an exact persistent-root cost (None represents infinity)."""
    return "∞" if cost is None else str(cost)


@dataclass(frozen=True)
class TokenSpec:
    """A capability token with persistent suppliers D_i and acquisition times A_i."""

    token_id: str
    suppliers: frozenset[str] = field(default_factory=frozenset)
    acquisition_times: frozenset[int] = field(default_factory=frozenset)


@dataclass(frozen=True)
class RoutePair:
    """One conjunctive requirement (token_id, deadline) within a probe route."""

    token_id: str
    deadline: int


@dataclass(frozen=True)
class Route:
    """Conjunction of (token_id, deadline) pairs enabling a probe."""

    route_id: str
    pairs: tuple[RoutePair, ...] = ()
    description: str = ""


@dataclass(frozen=True)
class ProbeSpec:
    """A probe j at decision time t_j with exact nonnegative weight and routes."""

    probe_id: str
    time: int
    weight: Fraction
    routes: tuple[Route, ...]
    description: str = ""

    def __post_init__(self) -> None:
        if self.time < 0:
            raise ValueError(f"Probe {self.probe_id} time must be nonnegative")
        if self.weight < 0:
            raise ValueError(f"Probe {self.probe_id} weight must be nonnegative")
        for route in self.routes:
            for pair in route.pairs:
                if not 0 <= pair.deadline <= self.time:
                    raise ValueError(
                        f"Route {route.route_id} pair ({pair.token_id}, {pair.deadline}) "
                        f"violates 0 <= d <= t_j={self.time}"
                    )


@dataclass(frozen=True)
class WorldSpec:
    """One finite candidate world in Section 3-4 notation."""

    world_id: str
    initial_knowledge: frozenset[str]
    roots: frozenset[str]
    discrepancies: tuple[frozenset[str], ...]
    tokens: dict[str, TokenSpec]
    capacities: tuple[int, ...]
    probes: dict[str, ProbeSpec]
    description: str = ""

    def __post_init__(self) -> None:
        for cap in self.capacities:
            if cap < 0:
                raise ValueError(f"World {self.world_id} has negative capacity {cap}")


@dataclass(frozen=True)
class JointCostResult:
    """Exact Theorem 1 output and witness certificate."""

    cost: int | None
    world_id: str | None
    route_ids: dict[str, str]
    minimal_circuits: tuple[tuple[str, ...], ...]
    obligations: tuple[tuple[str, ...], ...]
    hitting_set: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "cost": self.cost,
            "cost_display": format_cost(self.cost),
            "is_infinite": self.cost is None,
            "world_id": self.world_id,
            "route_ids": dict(sorted(self.route_ids.items())),
            "minimal_circuits": [list(c) for c in self.minimal_circuits],
            "obligations": [list(ob) for ob in self.obligations],
            "hitting_set": list(self.hitting_set),
        }


@dataclass(frozen=True)
class WorldExposureBreakdown:
    """Per-world exact Theorem 2 evaluation."""

    world_id: str
    admissible: bool
    rho_empty: int | None
    min_singleton_cost: int | None
    contained_in_world: bool
    max_exposure: Fraction
    witness_probes: tuple[str, ...]
    witness_cost: int | None
    witness_routes: dict[str, str]
    witness_hitting_set: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "world_id": self.world_id,
            "admissible": self.admissible,
            "rho_empty": self.rho_empty,
            "rho_empty_display": format_cost(self.rho_empty),
            "min_singleton_cost": self.min_singleton_cost,
            "min_singleton_cost_display": format_cost(self.min_singleton_cost),
            "contained_in_world": self.contained_in_world,
            "max_exposure": fraction_to_dict(self.max_exposure),
            "witness_probes": list(self.witness_probes),
            "witness_cost": self.witness_cost,
            "witness_routes": dict(sorted(self.witness_routes.items())),
            "witness_hitting_set": list(self.witness_hitting_set),
        }


@dataclass(frozen=True)
class ExposureResult:
    """Exact Theorem 2 containment and maximum weighted exposure result."""

    status: str
    budget: int
    rho_empty: int | None
    min_singleton_cost: int | None
    contained: bool | None
    max_exposure: Fraction | None
    witness_world_id: str | None
    witness_probes: tuple[str, ...]
    witness_routes: dict[str, str]
    witness_hitting_set: tuple[str, ...]
    per_world: tuple[WorldExposureBreakdown, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "budget": self.budget,
            "rho_empty": self.rho_empty,
            "rho_empty_display": format_cost(self.rho_empty),
            "min_singleton_cost": self.min_singleton_cost,
            "min_singleton_cost_display": format_cost(self.min_singleton_cost),
            "contained": self.contained,
            "max_exposure": (
                None if self.max_exposure is None else fraction_to_dict(self.max_exposure)
            ),
            "witness_world_id": self.witness_world_id,
            "witness_probes": list(self.witness_probes),
            "witness_routes": dict(sorted(self.witness_routes.items())),
            "witness_hitting_set": list(self.witness_hitting_set),
            "per_world": [item.to_dict() for item in self.per_world],
            "scope_note": CONDITIONAL_DISCLAIMER,
        }


def _minimalize_obligations(obligations: Iterable[frozenset[str]]) -> tuple[frozenset[str], ...] | None:
    """Remove supersets while flagging any empty obligation (tau = infinity)."""
    unique = sorted({ob for ob in obligations}, key=lambda s: (len(s), tuple(sorted(s))))
    if not unique:
        return ()
    if not unique[0]:
        return None
    minimal: list[frozenset[str]] = []
    for ob in unique:
        if not any(prev <= ob for prev in minimal):
            minimal.append(ob)
    return tuple(minimal)


def minimum_hitting_set(
    obligations: Sequence[frozenset[str]],
    universe: frozenset[str],
) -> tuple[int, tuple[str, ...]] | None:
    """Exact minimum hitting-set solver returning (tau, lexicographically_first_witness).

    Implements Section 4's hitting-set semantics:
    - tau(empty) = 0
    - tau({empty} U F) = infinity (represented by None)
    """
    minimal = _minimalize_obligations(obligations)
    if minimal is None:
        return None
    if not minimal:
        return (0, ())
    restricted = [ob & universe for ob in minimal]
    if any(not ob for ob in restricted):
        return None

    # Sort candidate roots deterministically; search smallest cardinality first.
    candidates = sorted(set().union(*restricted))
    # Order obligations smallest-first so branch-and-bound prunes quickly.
    ordered_obs = sorted(restricted, key=lambda ob: (len(ob), tuple(sorted(ob))))

    for target_size in range(1, len(candidates) + 1):
        # Collect lexicographically smallest witness at exact minimum cardinality.
        for combo in combinations(candidates, target_size):
            combo_set = frozenset(combo)
            if all(combo_set & ob for ob in ordered_obs):
                return (target_size, combo)
    return None


def minimal_deficient_circuits(
    deadlines: dict[str, int],
    tokens: dict[str, TokenSpec],
    capacities: tuple[int, ...],
) -> tuple[tuple[str, ...], ...]:
    """Find all inclusion-minimal Hall-deficient subsets C of T (Eq. 1)."""
    ordered_tokens = sorted(deadlines.keys())
    if not ordered_tokens:
        return ()

    windows: dict[str, frozenset[int]] = {}
    for tid in ordered_tokens:
        spec = tokens.get(tid, TokenSpec(token_id=tid))
        d_i = deadlines[tid]
        windows[tid] = frozenset(s for s in spec.acquisition_times if 0 <= s <= d_i)

    def window_capacity(subset: Sequence[str]) -> int:
        active_times: set[int] = set()
        for tid in subset:
            active_times.update(windows[tid])
        return sum(capacities[s] for s in active_times if 0 <= s < len(capacities))

    circuits: list[frozenset[str]] = []
    for size in range(1, len(ordered_tokens) + 1):
        for subset in combinations(ordered_tokens, size):
            sub_set = frozenset(subset)
            if any(c <= sub_set for c in circuits):
                continue
            if len(sub_set) > window_capacity(subset):
                circuits.append(sub_set)
    return tuple(tuple(sorted(c)) for c in circuits)


def rho_in_world(world: WorldSpec, probe_ids: Iterable[str]) -> JointCostResult:
    """Compute exact Theorem 1 joint persistent cost within one fixed world."""
    req_ids = sorted(set(probe_ids))
    for pid in req_ids:
        if pid not in world.probes or not world.probes[pid].routes:
            return JointCostResult(None, None, {}, (), (), ())

    route_lists = [world.probes[pid].routes for pid in req_ids]
    best: JointCostResult | None = None

    # Empty request case still needs to evaluate world discrepancy scopes D.
    route_iter = [()] if not req_ids else product(*route_lists)
    for combo in route_iter:
        deadlines: dict[str, int] = {}
        route_map = {pid: r.route_id for pid, r in zip(req_ids, combo)}
        for route in combo:
            for pair in route.pairs:
                if pair.token_id in world.initial_knowledge:
                    continue
                prev = deadlines.get(pair.token_id)
                if prev is None or pair.deadline < prev:
                    deadlines[pair.token_id] = pair.deadline

        circuits = minimal_deficient_circuits(deadlines, world.tokens, world.capacities)
        circuit_obligations = [
            frozenset().union(*(world.tokens.get(tid, TokenSpec(tid)).suppliers for tid in circ))
            for circ in circuits
        ]
        all_obligations = list(world.discrepancies) + circuit_obligations
        hit = minimum_hitting_set(all_obligations, world.roots)
        if hit is None:
            continue
        cost, witness = hit
        minimal_obs = _minimalize_obligations(all_obligations) or ()
        candidate = JointCostResult(
            cost=cost,
            world_id=world.world_id,
            route_ids=route_map,
            minimal_circuits=circuits,
            obligations=tuple(tuple(sorted(ob)) for ob in minimal_obs),
            hitting_set=witness,
        )
        if best is None or (
            candidate.cost is not None
            and (
                best.cost is None
                or (candidate.cost, candidate.hitting_set) < (best.cost, best.hitting_set)
            )
        ):
            best = candidate

    if best is None:
        return JointCostResult(None, None, {}, (), (), ())
    return best


def rho(worlds: Sequence[WorldSpec], probe_ids: Iterable[str]) -> JointCostResult:
    """Compute exact Theorem 1 minimum joint persistent cost across all worlds."""
    req_ids = tuple(sorted(set(probe_ids)))
    best: JointCostResult | None = None
    for world in sorted(worlds, key=lambda w: w.world_id):
        res = rho_in_world(world, req_ids)
        if res.cost is None:
            continue
        if best is None or best.cost is None or (res.cost, world.world_id) < (
            best.cost,
            best.world_id or "",
        ):
            best = res
    if best is None:
        return JointCostResult(None, None, {}, (), (), ())
    return best


def _min_cost(a: int | None, b: int | None) -> int | None:
    if a is None:
        return b
    if b is None:
        return a
    return min(a, b)


def evaluate_exposure(
    worlds: Sequence[WorldSpec],
    budget: int,
    probe_ids: Sequence[str] | None = None,
) -> ExposureResult:
    """Compute exact Theorem 2 containment check and per-world max exposure E(b; w)."""
    if budget < 0:
        raise ValueError("Budget b must be nonnegative")

    empty_res = rho(worlds, ())
    if empty_res.cost is None or empty_res.cost > budget:
        per_world_empty = tuple(
            WorldExposureBreakdown(
                world_id=w.world_id,
                admissible=False,
                rho_empty=rho_in_world(w, ()).cost,
                min_singleton_cost=None,
                contained_in_world=False,
                max_exposure=Fraction(0),
                witness_probes=(),
                witness_cost=None,
                witness_routes={},
                witness_hitting_set=(),
            )
            for w in sorted(worlds, key=lambda item: item.world_id)
        )
        return ExposureResult(
            status="INCONSISTENT_OR_UNKNOWN",
            budget=budget,
            rho_empty=empty_res.cost,
            min_singleton_cost=None,
            contained=None,
            max_exposure=None,
            witness_world_id=None,
            witness_probes=(),
            witness_routes={},
            witness_hitting_set=(),
            per_world=per_world_empty,
        )

    breakdowns: list[WorldExposureBreakdown] = []
    global_min_singleton: int | None = None
    best_world_id: str | None = None
    best_exposure = Fraction(-1)
    best_probes: tuple[str, ...] = ()
    best_routes: dict[str, str] = {}
    best_hitting_set: tuple[str, ...] = ()

    for world in sorted(worlds, key=lambda item: item.world_id):
        w_empty = rho_in_world(world, ())
        if w_empty.cost is None or w_empty.cost > budget:
            breakdowns.append(
                WorldExposureBreakdown(
                    world_id=world.world_id,
                    admissible=False,
                    rho_empty=w_empty.cost,
                    min_singleton_cost=None,
                    contained_in_world=True,
                    max_exposure=Fraction(0),
                    witness_probes=(),
                    witness_cost=w_empty.cost,
                    witness_routes={},
                    witness_hitting_set=w_empty.hitting_set,
                )
            )
            continue

        pids = (
            sorted(world.probes.keys())
            if probe_ids is None
            else [pid for pid in sorted(set(probe_ids)) if pid in world.probes]
        )

        # Evaluate singletons first for Theorem 2 equivalence check.
        w_min_singleton: int | None = None
        feasible_singletons: list[str] = []
        for pid in pids:
            s_res = rho_in_world(world, (pid,))
            w_min_singleton = _min_cost(w_min_singleton, s_res.cost)
            global_min_singleton = _min_cost(global_min_singleton, s_res.cost)
            if s_res.cost is not None and s_res.cost <= budget:
                feasible_singletons.append(pid)

        # Downward-closed branch search over feasible singletons in this world.
        w_best_weight = Fraction(0)
        w_best_probes: tuple[str, ...] = ()
        w_best_res = w_empty

        def search(idx: int, current: list[str], current_weight: Fraction, last_res: JointCostResult) -> None:
            nonlocal w_best_weight, w_best_probes, w_best_res
            if current_weight > w_best_weight or (
                current_weight == w_best_weight and tuple(current) < w_best_probes
            ):
                w_best_weight = current_weight
                w_best_probes = tuple(current)
                w_best_res = last_res
            # Prune if even adding all remaining feasible singletons cannot beat best.
            remaining_max = sum(
                (world.probes[feasible_singletons[k]].weight for k in range(idx, len(feasible_singletons))),
                Fraction(0),
            )
            if current_weight + remaining_max < w_best_weight:
                return
            for nxt in range(idx, len(feasible_singletons)):
                pid = feasible_singletons[nxt]
                current.append(pid)
                nxt_res = rho_in_world(world, current)
                if nxt_res.cost is not None and nxt_res.cost <= budget:
                    search(nxt + 1, current, current_weight + world.probes[pid].weight, nxt_res)
                current.pop()

        search(0, [], Fraction(0), w_empty)
        w_contained = w_min_singleton is None or w_min_singleton > budget
        breakdowns.append(
            WorldExposureBreakdown(
                world_id=world.world_id,
                admissible=True,
                rho_empty=w_empty.cost,
                min_singleton_cost=w_min_singleton,
                contained_in_world=w_contained,
                max_exposure=w_best_weight,
                witness_probes=w_best_probes,
                witness_cost=w_best_res.cost,
                witness_routes=w_best_res.route_ids,
                witness_hitting_set=w_best_res.hitting_set,
            )
        )

        if w_best_weight > best_exposure or (
            w_best_weight == best_exposure
            and (best_world_id is None or world.world_id < best_world_id)
        ):
            best_exposure = w_best_weight
            best_world_id = world.world_id
            best_probes = w_best_probes
            best_routes = w_best_res.route_ids
            best_hitting_set = w_best_res.hitting_set

    contained = global_min_singleton is None or global_min_singleton > budget
    if best_exposure < 0:
        best_exposure = Fraction(0)

    return ExposureResult(
        status="CONTAINED" if contained else "EXPOSED",
        budget=budget,
        rho_empty=empty_res.cost,
        min_singleton_cost=global_min_singleton,
        contained=contained,
        max_exposure=best_exposure,
        witness_world_id=best_world_id,
        witness_probes=best_probes,
        witness_routes=best_routes,
        witness_hitting_set=best_hitting_set,
        per_world=tuple(breakdowns),
    )


def verify_exposure_conservation(
    opening_stock: Fraction,
    cumulative_inflows: Fraction,
    live_stock: Fraction,
    cumulative_exits: Fraction,
    cumulative_fees: Fraction,
) -> dict[str, Any]:
    """Verify Section 3 conservation of exposure: Y_t + Z_t + e_t = Y_0 + G_t."""
    lhs = live_stock + cumulative_exits + cumulative_fees
    rhs = opening_stock + cumulative_inflows
    return {
        "conserved": lhs == rhs,
        "lhs_Y_plus_Z_plus_e": fraction_to_dict(lhs),
        "rhs_Y0_plus_G": fraction_to_dict(rhs),
        "Y0_opening_stock": fraction_to_dict(opening_stock),
        "G_inflows": fraction_to_dict(cumulative_inflows),
        "Y_live_stock": fraction_to_dict(live_stock),
        "Z_exits": fraction_to_dict(cumulative_exits),
        "e_fees": fraction_to_dict(cumulative_fees),
    }
