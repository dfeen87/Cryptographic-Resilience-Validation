"""Module 1: Exact Section 4 route containment & max exposure at b = 0.

Applies Theorems 1 and 2 from Containment After Classical Signature Failure to
late-2026 Bitcoin post-quantum proposals:
- Legacy exposed-key outputs (34% UTXO cohort weight)
- Hash-hidden outputs (66% UTXO cohort weight): at-rest vs. mempool spend window
- BIP-360 P2MR alone (witness v2, key-path removed): at-rest vs. mempool spend
- Disjunctive secp256k1 OR SHRINCS
- Conjunctive secp256k1 AND SHRINCS
- BIP-361 Phase A vs. Phase B legacy sunset (with Y_t + Z_t + e_t = Y_0 + G_t)
- Type 1 off-chain 3-of-5 overlay counterexample vs. Type 2 settlement route

All outputs are conditional finite-world witnesses under granted failure Q.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from .core import (
    CONDITIONAL_DISCLAIMER,
    CONDITIONAL_WITNESS_TAGS,
    ExposureResult,
    ProbeSpec,
    Route,
    RoutePair,
    TokenSpec,
    WorldSpec,
    evaluate_exposure,
    format_cost,
    fraction_to_dict,
    rho,
    verify_exposure_conservation,
)

GRANTED_Q = "secp256k1_sig"

COHORT_EXPOSED_KEY = Fraction(34, 100)
COHORT_HASH_HIDDEN = Fraction(66, 100)
UNIT_WEIGHT = Fraction(1, 1)


@dataclass(frozen=True)
class RouteScenarioReport:
    """Exact Theorem 1 & 2 witness evaluation for one Bitcoin route scenario."""

    scenario_id: str
    label: str
    proposal: str
    phase_or_window: str
    cohort_weight: Fraction
    rho_target: int | None
    hitting_set: tuple[str, ...]
    exposure: ExposureResult
    note: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "scenario_id": self.scenario_id,
            "label": self.label,
            "proposal": self.proposal,
            "phase_or_window": self.phase_or_window,
            "cohort_weight": fraction_to_dict(self.cohort_weight),
            "rho_target": self.rho_target,
            "rho_target_display": format_cost(self.rho_target),
            "hitting_set": list(self.hitting_set),
            "exposure": self.exposure.to_dict(),
            "note": self.note,
        }


def _shared_tokens() -> dict[str, TokenSpec]:
    """Canonical cryptographic capability tokens used across Bitcoin route worlds."""
    return {
        "secp256k1_sig": TokenSpec("secp256k1_sig", frozenset({"ecdsa_schnorr_root"}), frozenset()),
        "pubkey_preimage": TokenSpec("pubkey_preimage", frozenset({"hash160_preimage_root"}), frozenset()),
        "merkle_leaf_preimage": TokenSpec("merkle_leaf_preimage", frozenset({"sha256_merkle_root"}), frozenset()),
        "shrincs_pq_sig": TokenSpec("shrincs_pq_sig", frozenset({"sha256_pq_root"}), frozenset()),
        "pq_rescue_proof": TokenSpec("pq_rescue_proof", frozenset({"zk_pq_rescue_root"}), frozenset()),
        "lane_1": TokenSpec("lane_1", frozenset({"custodian_root_1"}), frozenset()),
        "lane_2": TokenSpec("lane_2", frozenset({"custodian_root_2"}), frozenset()),
        "lane_3": TokenSpec("lane_3", frozenset({"custodian_root_3"}), frozenset()),
        "lane_4": TokenSpec("lane_4", frozenset({"custodian_root_4"}), frozenset()),
        "lane_5": TokenSpec("lane_5", frozenset({"custodian_root_5"}), frozenset()),
    }


_BASE_ROOTS = frozenset(
    {
        "ecdsa_schnorr_root",
        "hash160_preimage_root",
        "sha256_merkle_root",
        "sha256_pq_root",
        "zk_pq_rescue_root",
        "custodian_root_1",
        "custodian_root_2",
        "custodian_root_3",
        "custodian_root_4",
        "custodian_root_5",
    }
)


def _eval_single_probe_scenario(
    scenario_id: str,
    label: str,
    proposal: str,
    phase_or_window: str,
    worlds: tuple[WorldSpec, ...],
    probe_id: str,
    cohort_weight: Fraction,
    note: str,
    budget: int = 0,
) -> RouteScenarioReport:
    """Run exact Theorem 1 and Theorem 2 solvers on a scenario."""
    rho_res = rho(worlds, (probe_id,))
    exp_res = evaluate_exposure(worlds, budget=budget)
    return RouteScenarioReport(
        scenario_id=scenario_id,
        label=label,
        proposal=proposal,
        phase_or_window=phase_or_window,
        cohort_weight=cohort_weight,
        rho_target=rho_res.cost,
        hitting_set=rho_res.hitting_set,
        exposure=exp_res,
        note=note,
    )


def build_legacy_exposed_world(weight: Fraction = COHORT_EXPOSED_KEY) -> WorldSpec:
    """Legacy exposed-key outputs (P2PK, P2TR key-path, reused P2PKH/P2WPKH)."""
    probe = ProbeSpec(
        probe_id="spend_legacy_exposed",
        time=0,
        weight=weight,
        routes=(Route("classical_exposed_key", (RoutePair("secp256k1_sig", 0),)),),
        description="Public key already visible on-chain at rest",
    )
    return WorldSpec(
        world_id="w_legacy_exposed",
        initial_knowledge=frozenset({GRANTED_Q}),
        roots=_BASE_ROOTS,
        discrepancies=(),
        tokens=_shared_tokens(),
        capacities=(0,),
        probes={probe.probe_id: probe},
    )


def build_hash_hidden_worlds(weight: Fraction = COHORT_HASH_HIDDEN) -> tuple[WorldSpec, WorldSpec]:
    """Hash-hidden outputs (unreused P2PKH/P2SH/P2WPKH/P2WSH): at-rest vs mempool."""
    probe_rest = ProbeSpec(
        probe_id="spend_hash_hidden",
        time=0,
        weight=weight,
        routes=(
            Route(
                "hash_hidden_at_rest",
                (RoutePair("pubkey_preimage", 0), RoutePair("secp256k1_sig", 0)),
            ),
        ),
        description="Pubkey committed only via HASH160/SHA256 at rest",
    )
    w_rest = WorldSpec(
        world_id="w_hash_hidden_rest",
        initial_knowledge=frozenset({GRANTED_Q}),
        roots=_BASE_ROOTS,
        discrepancies=(),
        tokens=_shared_tokens(),
        capacities=(0,),
        probes={probe_rest.probe_id: probe_rest},
    )

    probe_mempool = ProbeSpec(
        probe_id="spend_hash_hidden",
        time=1,
        weight=weight,
        routes=(
            Route(
                "hash_hidden_mempool_race",
                (RoutePair("pubkey_preimage", 1), RoutePair("secp256k1_sig", 1)),
            ),
        ),
        description="Broadcast witness places pubkey in public mempool knowledge",
    )
    w_mempool = WorldSpec(
        world_id="w_hash_hidden_mempool",
        initial_knowledge=frozenset({GRANTED_Q, "pubkey_preimage"}),
        roots=_BASE_ROOTS,
        discrepancies=(),
        tokens=_shared_tokens(),
        capacities=(0, 0),
        probes={probe_mempool.probe_id: probe_mempool},
    )
    return w_rest, w_mempool


def build_p2mr_alone_worlds(weight: Fraction = UNIT_WEIGHT) -> tuple[WorldSpec, WorldSpec]:
    """BIP-360 P2MR alone (no key-path, classical Tapscript leaf): at-rest vs mempool."""
    probe_rest = ProbeSpec(
        probe_id="spend_p2mr_alone",
        time=0,
        weight=weight,
        routes=(
            Route(
                "p2mr_script_tree_at_rest",
                (RoutePair("merkle_leaf_preimage", 0), RoutePair("secp256k1_sig", 0)),
            ),
        ),
        description="P2MR bc1z commits strictly to Merkle root; no pubkey at rest",
    )
    w_rest = WorldSpec(
        world_id="w_p2mr_rest",
        initial_knowledge=frozenset({GRANTED_Q}),
        roots=_BASE_ROOTS,
        discrepancies=(),
        tokens=_shared_tokens(),
        capacities=(0,),
        probes={probe_rest.probe_id: probe_rest},
    )

    probe_mempool = ProbeSpec(
        probe_id="spend_p2mr_alone",
        time=1,
        weight=weight,
        routes=(
            Route(
                "p2mr_classical_witness_mempool",
                (RoutePair("merkle_leaf_preimage", 1), RoutePair("secp256k1_sig", 1)),
            ),
        ),
        description="Spending a classical Tapscript leaf exposes leaf & pubkey in mempool",
    )
    w_mempool = WorldSpec(
        world_id="w_p2mr_mempool",
        initial_knowledge=frozenset({GRANTED_Q, "merkle_leaf_preimage"}),
        roots=_BASE_ROOTS,
        discrepancies=(),
        tokens=_shared_tokens(),
        capacities=(0, 0),
        probes={probe_mempool.probe_id: probe_mempool},
    )
    return w_rest, w_mempool


def build_disjunctive_world(weight: Fraction = UNIT_WEIGHT) -> WorldSpec:
    """Disjunctive secp256k1 OR SHRINCS (e.g., classical key-path or dual-leaf script)."""
    probe = ProbeSpec(
        probe_id="spend_disjunctive",
        time=0,
        weight=weight,
        routes=(
            Route("leaf_classical_secp256k1", (RoutePair("secp256k1_sig", 0),)),
            Route("leaf_pq_shrincs", (RoutePair("shrincs_pq_sig", 0),)),
        ),
        description="Alternative routes: classical secp256k1 OR SHRINCS",
    )
    return WorldSpec(
        world_id="w_disjunctive_or",
        initial_knowledge=frozenset({GRANTED_Q}),
        roots=_BASE_ROOTS,
        discrepancies=(),
        tokens=_shared_tokens(),
        capacities=(0,),
        probes={probe.probe_id: probe},
    )


def build_conjunctive_worlds(weight: Fraction = UNIT_WEIGHT) -> tuple[WorldSpec, WorldSpec]:
    """Conjunctive secp256k1 AND SHRINCS (both at rest and during mempool spend)."""
    probe_rest = ProbeSpec(
        probe_id="spend_conjunctive",
        time=0,
        weight=weight,
        routes=(
            Route(
                "hybrid_mandatory_and_rest",
                (
                    RoutePair("merkle_leaf_preimage", 0),
                    RoutePair("secp256k1_sig", 0),
                    RoutePair("shrincs_pq_sig", 0),
                ),
            ),
        ),
    )
    w_rest = WorldSpec(
        world_id="w_conjunctive_rest",
        initial_knowledge=frozenset({GRANTED_Q}),
        roots=_BASE_ROOTS,
        discrepancies=(),
        tokens=_shared_tokens(),
        capacities=(0,),
        probes={probe_rest.probe_id: probe_rest},
    )

    probe_mempool = ProbeSpec(
        probe_id="spend_conjunctive",
        time=1,
        weight=weight,
        routes=(
            Route(
                "hybrid_mandatory_and_mempool",
                (
                    RoutePair("merkle_leaf_preimage", 1),
                    RoutePair("secp256k1_sig", 1),
                    RoutePair("shrincs_pq_sig", 1),
                ),
            ),
        ),
    )
    w_mempool = WorldSpec(
        world_id="w_conjunctive_mempool",
        initial_knowledge=frozenset({GRANTED_Q, "merkle_leaf_preimage"}),
        roots=_BASE_ROOTS,
        discrepancies=(),
        tokens=_shared_tokens(),
        capacities=(0, 0),
        probes={probe_mempool.probe_id: probe_mempool},
    )
    return w_rest, w_mempool


def build_bip361_phase_worlds(
    new_inflow_weight: Fraction = Fraction(25, 100),
) -> tuple[WorldSpec, WorldSpec]:
    """BIP-361 Phase A (halted legacy deposits) vs Phase B (legacy spend sunset)."""
    # Phase A: new inflows must use PQ P2MR+SHRINCS, but unmigrated legacy stock
    # retains its active classical spend path at the final verifier.
    probes_a = {
        "cohort_legacy_exposed": ProbeSpec(
            "cohort_legacy_exposed",
            0,
            COHORT_EXPOSED_KEY,
            (Route("legacy_exposed_spend", (RoutePair("secp256k1_sig", 0),)),),
        ),
        "cohort_legacy_hash_hidden_rest": ProbeSpec(
            "cohort_legacy_hash_hidden_rest",
            0,
            COHORT_HASH_HIDDEN,
            (
                Route(
                    "legacy_hash_hidden_rest",
                    (RoutePair("pubkey_preimage", 0), RoutePair("secp256k1_sig", 0)),
                ),
            ),
        ),
        "cohort_phase_a_new_inflow": ProbeSpec(
            "cohort_phase_a_new_inflow",
            0,
            new_inflow_weight,
            (
                Route(
                    "p2mr_shrincs_inflow",
                    (RoutePair("merkle_leaf_preimage", 0), RoutePair("shrincs_pq_sig", 0)),
                ),
            ),
        ),
    }
    w_phase_a = WorldSpec(
        world_id="w_bip361_phase_a",
        initial_knowledge=frozenset({GRANTED_Q}),
        roots=_BASE_ROOTS,
        discrepancies=(),
        tokens=_shared_tokens(),
        capacities=(0,),
        probes=probes_a,
    )

    # Phase B: consensus flag-day sunset invalidates direct classical spends on legacy
    # UTXOs, leaving only a PQ/ZK rescue route at the final verifier.
    probes_b = {
        "cohort_legacy_exposed": ProbeSpec(
            "cohort_legacy_exposed",
            0,
            COHORT_EXPOSED_KEY,
            (Route("phase_b_pq_rescue", (RoutePair("pq_rescue_proof", 0),)),),
        ),
        "cohort_legacy_hash_hidden": ProbeSpec(
            "cohort_legacy_hash_hidden",
            0,
            COHORT_HASH_HIDDEN,
            (Route("phase_b_pq_rescue", (RoutePair("pq_rescue_proof", 0),)),),
        ),
        "cohort_phase_b_new_inflow": ProbeSpec(
            "cohort_phase_b_new_inflow",
            0,
            new_inflow_weight,
            (
                Route(
                    "p2mr_shrincs_inflow",
                    (RoutePair("merkle_leaf_preimage", 0), RoutePair("shrincs_pq_sig", 0)),
                ),
            ),
        ),
    }
    w_phase_b = WorldSpec(
        world_id="w_bip361_phase_b",
        initial_knowledge=frozenset({GRANTED_Q}),
        roots=_BASE_ROOTS,
        discrepancies=(),
        tokens=_shared_tokens(),
        capacities=(0,),
        probes=probes_b,
    )
    return w_phase_a, w_phase_b


def build_type1_overlay_counterexample_worlds(
    vault_weight: Fraction = UNIT_WEIGHT,
) -> tuple[WorldSpec, WorldSpec]:
    """Type 1 off-chain 3-of-5 overlay vs Type 1 + Type 2 classical settlement route."""
    from itertools import combinations

    quorum_routes = tuple(
        Route(
            f"overlay_3of5_{'_'.join(str(i) for i in combo)}",
            tuple(RoutePair(f"lane_{i}", 0) for i in combo),
        )
        for combo in combinations((1, 2, 3, 4, 5), 3)
    )

    probe_overlay = ProbeSpec(
        probe_id="vault_spend",
        time=0,
        weight=vault_weight,
        routes=quorum_routes,
        description="Off-chain 3-of-5 PQ custodian overlay alone",
    )
    w_overlay = WorldSpec(
        world_id="w_type1_overlay_3of5",
        initial_knowledge=frozenset({GRANTED_Q}),
        roots=_BASE_ROOTS,
        discrepancies=(),
        tokens=_shared_tokens(),
        capacities=(0,),
        probes={probe_overlay.probe_id: probe_overlay},
    )

    probe_with_settlement = ProbeSpec(
        probe_id="vault_spend",
        time=0,
        weight=vault_weight,
        routes=quorum_routes
        + (
            Route(
                "type2_onchain_classical_settlement",
                (RoutePair("secp256k1_sig", 0),),
                description="Unrevoked Taproot key-path / classical settlement leaf",
            ),
        ),
        description="Same 3-of-5 overlay coexisting with Type 2 classical settlement path",
    )
    w_settlement = WorldSpec(
        world_id="w_type1_plus_type2_settlement",
        initial_knowledge=frozenset({GRANTED_Q}),
        roots=_BASE_ROOTS,
        discrepancies=(),
        tokens=_shared_tokens(),
        capacities=(0,),
        probes={probe_with_settlement.probe_id: probe_with_settlement},
    )
    return w_overlay, w_settlement


def run_routes_analysis(budget: int = 0) -> dict[str, Any]:
    """Compute exact Section 4 containment matrix across all Bitcoin PQ routes."""
    w_exposed = build_legacy_exposed_world()
    w_hh_rest, w_hh_mempool = build_hash_hidden_worlds()
    w_p2mr_rest, w_p2mr_mempool = build_p2mr_alone_worlds()
    w_disj = build_disjunctive_world()
    w_conj_rest, w_conj_mempool = build_conjunctive_worlds()
    w_phase_a, w_phase_b = build_bip361_phase_worlds()
    w_type1, w_type2 = build_type1_overlay_counterexample_worlds()

    # Combined UTXO baseline at rest (34% exposed-key + 66% hash-hidden).
    w_utxo_baseline_rest = WorldSpec(
        world_id="w_utxo_baseline_at_rest",
        initial_knowledge=frozenset({GRANTED_Q}),
        roots=_BASE_ROOTS,
        discrepancies=(),
        tokens=_shared_tokens(),
        capacities=(0,),
        probes={
            **w_exposed.probes,
            **w_hh_rest.probes,
        },
    )

    scenarios = [
        _eval_single_probe_scenario(
            "legacy_exposed_key",
            "Legacy exposed-key (P2PK/P2TR/reused)",
            "Baseline UTXO cohort",
            "At rest",
            (w_exposed,),
            "spend_legacy_exposed",
            COHORT_EXPOSED_KEY,
            "On-chain pubkey in K yields rho=0; full 34% cohort weight exposed at b=0.",
            budget=budget,
        ),
        _eval_single_probe_scenario(
            "hash_hidden_at_rest",
            "Hash-hidden (P2PKH/P2WPKH/P2SH/P2WSH, at rest)",
            "Baseline UTXO cohort",
            "At rest",
            (w_hh_rest,),
            "spend_hash_hidden",
            COHORT_HASH_HIDDEN,
            "Unrevealed HASH160/SHA256 preimage keeps rho=1 > 0 and E(0; w)=0 at rest.",
            budget=budget,
        ),
        _eval_single_probe_scenario(
            "hash_hidden_mempool",
            "Hash-hidden (mempool spend window)",
            "Baseline UTXO cohort",
            "Mempool spend window",
            (w_hh_mempool,),
            "spend_hash_hidden",
            COHORT_HASH_HIDDEN,
            "Once broadcast, witness pubkey enters K and competing spend achieves rho=0.",
            budget=budget,
        ),
        _eval_single_probe_scenario(
            "p2mr_alone_at_rest",
            "BIP-360 P2MR alone (bc1z, at rest)",
            "BIP-360 P2MR",
            "At rest",
            (w_p2mr_rest,),
            "spend_p2mr_alone",
            UNIT_WEIGHT,
            "Key-path removal eliminates at-rest pubkey; TapLeaf preimage forces rho=1 > 0.",
            budget=budget,
        ),
        _eval_single_probe_scenario(
            "p2mr_alone_mempool",
            "BIP-360 P2MR (classical leaf, on-spend)",
            "BIP-360 P2MR",
            "Mempool spend window",
            (w_p2mr_mempool,),
            "spend_p2mr_alone",
            UNIT_WEIGHT,
            "Spending a classical Tapscript leaf exposes pubkey in mempool; rho=0.",
            budget=budget,
        ),
        _eval_single_probe_scenario(
            "disjunctive_secp256k1_or_shrincs",
            "Disjunctive secp256k1 OR SHRINCS",
            "Hybrid OR leaf / key-path",
            "At rest / spend",
            (w_disj,),
            "spend_disjunctive",
            UNIT_WEIGHT,
            "Theorem 1 minimizes over routes; enabled classical branch keeps rho=0.",
            budget=budget,
        ),
        _eval_single_probe_scenario(
            "conjunctive_secp256k1_and_shrincs",
            "Conjunctive secp256k1 AND SHRINCS",
            "BIP-360 P2MR + mandatory SHRINCS",
            "At rest & mempool spend",
            (w_conj_rest, w_conj_mempool),
            "spend_conjunctive",
            UNIT_WEIGHT,
            "Both routes require sha256_pq_root even in mempool; rho=1 > 0 and E(0; w)=0.",
            budget=budget,
        ),
        RouteScenarioReport(
            scenario_id="bip361_phase_a",
            label="BIP-361 Phase A (~3y deposit halt)",
            proposal="BIP-361 Phase A",
            phase_or_window="Legacy inflows halted; spends active",
            cohort_weight=COHORT_EXPOSED_KEY + COHORT_HASH_HIDDEN,
            rho_target=rho((w_phase_a,), ("cohort_legacy_exposed",)).cost,
            hitting_set=rho((w_phase_a,), ("cohort_legacy_exposed",)).hitting_set,
            exposure=evaluate_exposure((w_phase_a,), budget=budget),
            note="New inflows contained (rho=1), but unmigrated 34% exposed stock stays at rho=0.",
        ),
        RouteScenarioReport(
            scenario_id="bip361_phase_b",
            label="BIP-361 Phase B (~5y legacy sunset)",
            proposal="BIP-361 Phase B",
            phase_or_window="Consensus sunset at final verifier",
            cohort_weight=COHORT_EXPOSED_KEY + COHORT_HASH_HIDDEN,
            rho_target=rho((w_phase_b,), ("cohort_legacy_exposed",)).cost,
            hitting_set=rho((w_phase_b,), ("cohort_legacy_exposed",)).hitting_set,
            exposure=evaluate_exposure((w_phase_b,), budget=budget),
            note="Sunset removes Q-only spend route at final verifier: rho=1, E(0)=0 (freezes unmigrated classical keys).",
        ),
        _eval_single_probe_scenario(
            "type1_overlay_only",
            "Type 1 off-chain 3-of-5 overlay",
            "External custody overlay",
            "Overlay-only model",
            (w_type1,),
            "vault_spend",
            UNIT_WEIGHT,
            "Five independent PQ custodian lanes give rho_Type1=3; contained at b=0,1,2.",
            budget=budget,
        ),
        _eval_single_probe_scenario(
            "type1_plus_type2_settlement",
            "Type 1 overlay + Type 2 classical route",
            "Settlement counterexample",
            "Full Type 2 acceptance rules",
            (w_type2,),
            "vault_spend",
            UNIT_WEIGHT,
            "Adding classical settlement path drops rho from 3 to 0, refuting governance lifting.",
            budget=budget,
        ),
    ]

    # Exact Section 3 cohort conservation checks: Y_t + Z_t + e_t = Y_0 + G_t.
    # Cohort opening stock Y_0 = 1.00 (0.34 exposed + 0.66 hash-hidden),
    # Phase A inflows G_t = 0.25 into PQ P2MR+SHRINCS, 0.20 voluntary migration exits + 0.01 fees.
    conservation_baseline = verify_exposure_conservation(
        opening_stock=COHORT_EXPOSED_KEY + COHORT_HASH_HIDDEN,
        cumulative_inflows=Fraction(0),
        live_stock=COHORT_EXPOSED_KEY + COHORT_HASH_HIDDEN,
        cumulative_exits=Fraction(0),
        cumulative_fees=Fraction(0),
    )
    conservation_phase_a = verify_exposure_conservation(
        opening_stock=UNIT_WEIGHT,
        cumulative_inflows=Fraction(25, 100),
        live_stock=Fraction(104, 100),
        cumulative_exits=Fraction(20, 100),
        cumulative_fees=Fraction(1, 100),
    )

    baseline_combined_exp = evaluate_exposure((w_utxo_baseline_rest,), budget=budget)

    return {
        "module": "routes",
        "budget_b": budget,
        "cohort_split": {
            "exposed_key": fraction_to_dict(COHORT_EXPOSED_KEY),
            "hash_hidden": fraction_to_dict(COHORT_HASH_HIDDEN),
            "baseline_at_rest_exposure": baseline_combined_exp.to_dict(),
        },
        "scenarios": [s.to_dict() for s in scenarios],
        "type1_vs_type2_counterexample": {
            "rho_type1_overlay_only": scenarios[-2].rho_target,
            "rho_type1_plus_type2_settlement": scenarios[-1].rho_target,
            "overlay_max_safe_budget": 2,
            "combined_exposure_at_b0": fraction_to_dict(
                scenarios[-1].exposure.max_exposure or Fraction(0)
            ),
            "corollary1_violation": (scenarios[-1].rho_target or 0) < (scenarios[-2].rho_target or 0),
        },
        "conservation_checks": {
            "baseline_at_rest": conservation_baseline,
            "phase_a_migration": conservation_phase_a,
        },
        "metadata": CONDITIONAL_WITNESS_TAGS,
        "disclaimer": CONDITIONAL_DISCLAIMER,
    }
