"""Module 2: Exact Theorem 4 effective-version reuse & weighted exposure.

Models SHRINCS stateful counter rollback (`Reverse` transition) vs. stateless
signing fallback under Section 5 hypotheses:
- n authorization lanes, threshold 1 <= q <= n, persistent bound g(b), unit
  mobile capacity c_t = 1 per use, and at most d >= 1 effective versions.
- Safe uses per effective version: r = max(0, q - g(b) - 1).
- Exposed uses lower bound: h = max(0, N - d * r).
- Theorem 4 weighted optimum: sum of the h smallest weights among
  positions r, ..., N - 1 (zero-based indexing).

All outputs are conditional finite-world witnesses under granted failure Q.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Any, Sequence

from .core import CONDITIONAL_DISCLAIMER, CONDITIONAL_WITNESS_TAGS, fraction_to_dict

# Dec 12, 2026 shrincs-bip minimum stateful signature size (548 B) vs stateless fallback (5777 B).
SHRINCS_STATEFUL_MIN_BYTES = 548
SHRINCS_STATEFUL_BASE_BYTES = SHRINCS_STATEFUL_MIN_BYTES
SHRINCS_STATEFUL_STEP_BYTES = 0
SHRINCS_STATELESS_FALLBACK_BYTES = 5777


@dataclass(frozen=True)
class Theorem4Result:
    """Exact Theorem 4 optimal weighted exposure and attaining schedule."""

    q: int
    g_b: int
    d: int
    N: int
    r: int
    h: int
    weights: tuple[Fraction, ...]
    optimal_exposure: Fraction
    naive_all_positions_sum: Fraction
    exposed_indices: tuple[int, ...]
    attaining_schedule: tuple[int, ...]
    simulated_exposed_count: int
    simulated_exposure: Fraction
    hard_containment_feasible: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "q": self.q,
            "g_b": self.g_b,
            "d": self.d,
            "N": self.N,
            "r": self.r,
            "h": self.h,
            "weights": [fraction_to_dict(w) for w in self.weights],
            "optimal_exposure": fraction_to_dict(self.optimal_exposure),
            "naive_all_positions_sum": fraction_to_dict(self.naive_all_positions_sum),
            "exposed_indices": list(self.exposed_indices),
            "attaining_schedule": list(self.attaining_schedule),
            "simulated_exposed_count": self.simulated_exposed_count,
            "simulated_exposure": fraction_to_dict(self.simulated_exposure),
            "hard_containment_feasible": self.hard_containment_feasible,
        }


def simulate_version_schedule(
    r: int,
    schedule: Sequence[int],
    weights: Sequence[Fraction],
) -> tuple[int, Fraction, tuple[int, ...]]:
    """Simulate Section 5 attaining adversary rule along a realized version sequence."""
    if len(schedule) != len(weights):
        raise ValueError("Schedule and weights must have equal length")
    counts: dict[int, int] = {}
    exposed_pos: list[int] = []
    exposure = Fraction(0)
    for idx, (ver, weight) in enumerate(zip(schedule, weights)):
        used = counts.get(ver, 0) + 1
        counts[ver] = used
        if used > r:
            exposed_pos.append(idx)
            exposure += weight
    return len(exposed_pos), exposure, tuple(exposed_pos)


def solve_theorem4(
    q: int,
    g_b: int,
    d: int,
    weights: Sequence[Fraction | int],
) -> Theorem4Result:
    """Compute exact Theorem 4 minimum weighted exposure and attaining schedule."""
    if q < 1:
        raise ValueError("Threshold q must be >= 1")
    if g_b < 0:
        raise ValueError("Persistent bound g(b) must be >= 0")
    if d < 1:
        raise ValueError("Effective version count d must be >= 1")

    exact_weights = tuple(
        w if isinstance(w, Fraction) else Fraction(w) for w in weights
    )
    for w in exact_weights:
        if w < 0:
            raise ValueError("Probe weights must be nonnegative")

    n_uses = len(exact_weights)
    r = max(0, q - g_b - 1)
    h = max(0, n_uses - d * r)

    sorted_all = sorted(exact_weights)
    naive_sum = sum(sorted_all[:h], Fraction(0))

    if r == 0:
        exposed_indices = tuple(range(n_uses))
        opt_exposure = sum(exact_weights, Fraction(0))
        schedule = (0,) * n_uses
    elif n_uses <= r or h == 0:
        exposed_indices = ()
        opt_exposure = Fraction(0)
        if n_uses <= r:
            schedule = (0,) * n_uses
        else:
            # Distribute uses across versions 0..d-1 with at most r each.
            schedule = tuple(idx // r for idx in range(n_uses))
    else:
        suffix_indexed = sorted(
            ((exact_weights[idx], idx) for idx in range(r, n_uses)),
            key=lambda pair: (pair[0], pair[1]),
        )
        chosen = sorted(idx for _, idx in suffix_indexed[:h])
        exposed_indices = tuple(chosen)
        exposed_set = set(chosen)
        opt_exposure = sum((exact_weights[idx] for idx in chosen), Fraction(0))

        # Assign version 0 to first r uses and to the h chosen exposed positions,
        # then distribute remaining N - r - h <= (d - 1) * r positions over 1..d-1.
        sched_list = [-1] * n_uses
        for idx in range(r):
            sched_list[idx] = 0
        for idx in chosen:
            sched_list[idx] = 0
        rem_slots = [idx for idx in range(r, n_uses) if idx not in exposed_set]
        for k_pos, idx in enumerate(rem_slots):
            sched_list[idx] = 1 + (k_pos // r)
        schedule = tuple(sched_list)

    sim_count, sim_exp, sim_pos = simulate_version_schedule(r, schedule, exact_weights)
    if sim_count != h or sim_exp != opt_exposure or sim_pos != exposed_indices:
        raise AssertionError(
            "Theorem 4 simulation mismatch: "
            f"sim=({sim_count}, {sim_exp}, {sim_pos}) vs exact=({h}, {opt_exposure}, {exposed_indices})"
        )

    return Theorem4Result(
        q=q,
        g_b=g_b,
        d=d,
        N=n_uses,
        r=r,
        h=h,
        weights=exact_weights,
        optimal_exposure=opt_exposure,
        naive_all_positions_sum=naive_sum,
        exposed_indices=exposed_indices,
        attaining_schedule=schedule,
        simulated_exposed_count=sim_count,
        simulated_exposure=sim_exp,
        hard_containment_feasible=(h == 0),
    )


def shrincs_stateful_tx_bytes(leaf_uses_prior: int = 0) -> int:
    """Dec 12, 2026 shrincs-bip minimum stateful signature size (548 B)."""
    if leaf_uses_prior < 0:
        raise ValueError("leaf_uses_prior must be >= 0")
    return SHRINCS_STATEFUL_BASE_BYTES + SHRINCS_STATEFUL_STEP_BYTES * leaf_uses_prior


def evaluate_shrincs_rollback_vs_stateless() -> dict[str, Any]:
    """Compare SHRINCS stateful counter rollback (`Reverse`) vs stateless signing."""
    # 1. Exact preprint diagnostic witness from Section 5 (page 7):
    # q=3, g(b)=1, d=2, weights=(1, 4, 1, 9) -> r=1, h=2, OPT=5 (naive=2), schedule=(0,0,0,1).
    preprint_diag = solve_theorem4(q=3, g_b=1, d=2, weights=(1, 4, 1, 9))

    # 2. SHRINCS custody rollback witness (`Reverse` transition):
    # N = 8 sequential BTC custody spends (weights in BTC):
    # first spend weight 2.5 BTC cannot be sacrificed to protect later spends.
    # Snapshot rollback limits distinct non-reverted effective versions to d = 4
    # in a 3-of-5 custody policy with g(b) = 1 -> r = 1 safe use per version.
    btc_spend_weights = (
        Fraction(25, 10),   # pos 0: 2.5 BTC (protected by first-r slot)
        Fraction(10, 1),    # pos 1: 10.0 BTC
        Fraction(5, 10),    # pos 2: 0.5 BTC (cheapest suffix)
        Fraction(12, 1),    # pos 3: 12.0 BTC
        Fraction(4, 1),     # pos 4: 4.0 BTC
        Fraction(1, 1),     # pos 5: 1.0 BTC
        Fraction(15, 1),    # pos 6: 15.0 BTC
        Fraction(3, 1),     # pos 7: 3.0 BTC
    )
    stateful_rollback = solve_theorem4(q=3, g_b=1, d=4, weights=btc_spend_weights)

    # 3. Single-signer WOTS+C rollback sweep: effective version cap d in {1..8} at r = 1.
    # Shows exposed uses h = max(0, N - d) as counter rollback shrinks distinct versions d.
    rollback_sweep = [
        {
            "effective_versions_d": d_val,
            "exposed_uses_h": res.h,
            "optimal_weighted_exposure_btc": fraction_to_dict(res.optimal_exposure),
            "hard_containment_feasible": res.hard_containment_feasible,
        }
        for d_val in range(1, len(btc_spend_weights) + 1)
        for res in (solve_theorem4(q=3, g_b=1, d=d_val, weights=btc_spend_weights),)
    ]

    # 4. SHRINCS Stateless Fallback (SPHINCS+-style):
    # Each spend uses an independent randomized stateless signing path (d_eff = N = 8),
    # yielding h = (N - N*r)+ = 0 version-reuse exposure, at explicit byte overhead.
    stateless_fallback = solve_theorem4(
        q=3, g_b=1, d=len(btc_spend_weights), weights=btc_spend_weights
    )

    stateful_total_bytes = sum(shrincs_stateful_tx_bytes(i) for i in range(len(btc_spend_weights)))
    stateless_total_bytes = len(btc_spend_weights) * SHRINCS_STATELESS_FALLBACK_BYTES

    return {
        "module": "rollback",
        "preprint_section5_diagnostic": preprint_diag.to_dict(),
        "shrincs_stateful_rollback": {
            **stateful_rollback.to_dict(),
            "stateful_sig_bytes_min": SHRINCS_STATEFUL_MIN_BYTES,
            "stateful_total_witness_bytes": stateful_total_bytes,
            "stateful_mean_sig_bytes": Fraction(stateful_total_bytes, len(btc_spend_weights)).__float__(),
            "reverse_transition_hazard": (
                "Counter rollback across finite effective versions d=4 forces h=4 "
                "reused WOTS+C leaf signatures; minimum unavoidable exposure is 8.5 BTC "
                "even under optimal oracle placement on cheapest suffix spends."
            ),
        },
        "shrincs_stateless_fallback": {
            **stateless_fallback.to_dict(),
            "stateless_sig_bytes_per_tx": SHRINCS_STATELESS_FALLBACK_BYTES,
            "stateless_total_witness_bytes": stateless_total_bytes,
            "byte_overhead_ratio": {
                "numerator": stateless_total_bytes,
                "denominator": stateful_total_bytes,
                "decimal": f"{stateless_total_bytes / stateful_total_bytes:.4f}",
            },
            "table2_reverse_watermark_requirement": (
                "Stateless fallback eliminates leaf-counter reuse exposure (h=0) under "
                "Theorem 4, but Table 2 Reverse still requires an external non-rewinding "
                "watermark so restored snapshots cannot double-spend returned outputs."
            ),
        },
        "effective_version_sweep": rollback_sweep,
        "metadata": CONDITIONAL_WITNESS_TAGS,
        "disclaimer": CONDITIONAL_DISCLAIMER,
    }
