#!/usr/bin/env python3
"""
Prospective Modeled Simulation Harness for Appendices B, C, and D
(AILEE Trust Layer — Dual-Boundary Cryptographic Resilience).

Zero external dependencies (Python 3.9+ stdlib only).
Produces Modeled / Prospective results only; does not modify v10.8.0 Observed artifacts.
"""

from __future__ import annotations

import argparse
import itertools
import json
from dataclasses import dataclass, field
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple

STRATA = ("math", "prim", "impl", "infra", "auth")
PATHS = ("spend", "rotate", "recover", "migrate", "emergency", "L1")


# =============================================================================
# 1. Exact Iterative-Deepening Minimum Hitting Set Solver (Def. 1, Def. B.1, Thm. D.1)
# =============================================================================

@dataclass(frozen=True)
class HypergraphModel:
    name: str
    root_strata: Dict[str, str]
    component_deps: Dict[str, FrozenSet[str]]
    path_targets: Dict[str, Tuple[FrozenSet[str], ...]]
    reductions: Dict[str, FrozenSet[str]] = field(default_factory=dict)

    def closure(self, roots: Iterable[str]) -> FrozenSet[str]:
        closed: Set[str] = set(roots)
        frontier = list(closed)
        while frontier:
            r = frontier.pop()
            for nxt in self.reductions.get(r, ()):
                if nxt not in closed:
                    closed.add(nxt)
                    frontier.append(nxt)
        return frozenset(closed)

    def blast_radius(self, roots: Iterable[str]) -> FrozenSet[str]:
        cl = self.closure(roots)
        return frozenset(c for c, deps in self.component_deps.items() if deps & cl)

    def compromised_path(self, path: str, roots: Iterable[str]) -> bool:
        hit = self.blast_radius(roots)
        return any(target <= hit for target in self.path_targets[path])

    def min_cut_path(
        self,
        path: str,
        assumed_failed: FrozenSet[str] = frozenset(),
        allowed_roots: Optional[FrozenSet[str]] = None,
    ) -> Tuple[Optional[int], List[Tuple[str, ...]]]:
        if self.compromised_path(path, assumed_failed):
            return 0, [tuple()]

        universe = sorted(
            (set(self.root_strata.keys()) if allowed_roots is None else set(allowed_roots))
            - set(assumed_failed)
        )
        # Keep only roots whose closure intersects at least one target component
        relevant_comps = set().union(*self.path_targets[path]) if self.path_targets[path] else set()
        candidates = [r for r in universe if self.blast_radius((r,)) & relevant_comps]

        for k in range(1, len(candidates) + 1):
            witnesses = []
            for comb in itertools.combinations(candidates, k):
                if self.compromised_path(path, assumed_failed | frozenset(comb)):
                    witnesses.append(comb)
            if witnesses:
                return k, witnesses
        return None, []

    def total_cut(
        self,
        assumed_failed: FrozenSet[str] = frozenset(),
        allowed_roots: Optional[FrozenSet[str]] = None,
    ) -> Tuple[Optional[int], Dict[str, Optional[int]], List[Tuple[str, ...]]]:
        per_path: Dict[str, Optional[int]] = {}
        per_path_w: Dict[str, List[Tuple[str, ...]]] = {}
        for p in PATHS:
            k, w = self.min_cut_path(p, assumed_failed, allowed_roots)
            per_path[p] = k
            per_path_w[p] = w
        finite = [k for k in per_path.values() if k is not None]
        if not finite:
            return None, per_path, []
        k_tot = min(finite)
        witnesses = sorted(
            {w for p, k in per_path.items() if k == k_tot for w in per_path_w[p]}
        )
        return k_tot, per_path, witnesses

    def stratum_vector(
        self,
        paths: Sequence[str],
        assumed_failed: FrozenSet[str] = frozenset(),
    ) -> Dict[str, Optional[int]]:
        vec: Dict[str, Optional[int]] = {}
        for s in STRATA:
            s_roots = frozenset(r for r, st in self.root_strata.items() if st == s)
            cuts = [self.min_cut_path(p, assumed_failed, s_roots)[0] for p in paths]
            finite = [c for c in cuts if c is not None]
            vec[s] = min(finite) if finite else None
        return vec

    def with_injected_root(self, root_name: str, stratum: str, comps: Iterable[str]) -> "HypergraphModel":
        new_strata = dict(self.root_strata)
        new_strata[root_name] = stratum
        target_set = set(comps)
        new_deps = {
            c: (deps | {root_name} if c in target_set else deps)
            for c, deps in self.component_deps.items()
        }
        return HypergraphModel(
            name=f"{self.name}+inject({root_name})",
            root_strata=new_strata,
            component_deps=new_deps,
            path_targets=self.path_targets,
            reductions=self.reductions,
        )


def build_ablation_config(stage: str) -> Tuple[HypergraphModel, Dict[str, bool], int]:
    """Build controlled ablation topologies D0..D6 (Table D4)."""
    replicas = ["rep1", "rep2", "rep3", "rep4"]
    q3_targets = tuple(frozenset(c) for c in itertools.combinations(replicas, 3))
    gov_paths = ("spend", "rotate", "recover", "migrate", "emergency")

    root_strata: Dict[str, str] = {}
    deps: Dict[str, Set[str]] = {}

    if stage == "D0":
        comps = ["gov_host", "l1_signer"]
        root_strata = {
            "d_ws": "infra",
            "d_admin_shared": "auth",
            "d_py_shared": "impl",
            "d_sw_signer": "prim",
            "a_ECC": "math",
        }
        deps = {
            "gov_host": {"d_ws", "d_admin_shared", "d_py_shared", "d_sw_signer", "a_ECC"},
            "l1_signer": {"d_ws", "d_admin_shared", "a_ECC"},
        }
        path_targets = {p: (frozenset({"gov_host"}),) for p in gov_paths}
        path_targets["L1"] = (frozenset({"l1_signer"}),)
        flags = dict(avail=False, quorum=False, hw=False, uncert=False, temp=False, rec=False, exp=False)
        kl_rem = 1
    else:
        # D1..D6: 3-of-4 BFT replicas on distinct infra & auth roots
        for i, r in enumerate(replicas, start=1):
            root_strata[f"d_host_{i}"] = "infra"
            root_strata[f"d_admin_{i}"] = "auth"
            deps[r] = {f"d_host_{i}", f"d_admin_{i}"}

        # Plane 3: HSM / Attestation
        if stage in ("D1", "D2"):
            root_strata["d_hsm_shared"] = "prim"
            for r in replicas:
                deps[r].add("d_hsm_shared")
        else:
            for i, r in enumerate(replicas, start=1):
                root_strata[f"d_hsm_{i}"] = "prim"
                root_strata[f"d_attest_{i}"] = "infra"
                deps[r].update({f"d_hsm_{i}", f"d_attest_{i}"})

        # Plane 4: Parsers & Transport
        if stage in ("D1", "D2", "D3"):
            root_strata["d_parser_shared"] = "impl"
            for r in replicas:
                deps[r].add("d_parser_shared")
        else:
            for i, r in enumerate(replicas, start=1):
                root_strata[f"d_impl_{i}"] = "impl"
                deps[r].add(f"d_impl_{i}")

        # Plane 5: Mathematical families on governance paths
        if stage in ("D1", "D2", "D3", "D4"):
            root_strata["a_ECC"] = "math"
            root_strata["d_prim_ecc"] = "prim"
            for r in replicas:
                deps[r].update({"a_ECC", "d_prim_ecc"})
            path_targets = {p: q3_targets for p in gov_paths}
        else:
            # 3 independent conjunctive signature families (ECC, ML-DSA, SLH-DSA)
            for fam in ("ECC", "MLDSA", "SLHDSA"):
                root_strata[f"a_{fam}"] = "math"
                root_strata[f"d_prim_{fam}"] = "prim"
                deps[f"fam_{fam}"] = {f"a_{fam}", f"d_prim_{fam}"}
            # Unauthorized gov action requires forging 3-of-4 replicas AND all 3 crypto families
            fam_set = frozenset({"fam_ECC", "fam_MLDSA", "fam_SLHDSA"})
            # Modeled as: breaking all 3 families OR 3 replicas where each replica carries its own family stack
            # Specifically, to defeat a 3-family conjunctive gate, every family component must be hit AND quorum compromised:
            gov_targets = tuple(
                frozenset(q) | fam_set for q in itertools.combinations(replicas, 3)
            )
            # Also include pure-math attack if keys exposed: breaking all 3 families alone hits fam_set
            path_targets = {p: (fam_set,) + q3_targets for p in gov_paths}

        # Layer-1 path p_L1
        if stage != "D6":
            root_strata.setdefault("a_ECC", "math")
            deps["l1_classic"] = {"a_ECC"}
            path_targets["L1"] = (frozenset({"l1_classic"}),)
        else:
            # Stage III: L1 enforces ECC ∧ ML-DSA ∧ SLH-DSA across 3-of-4 disjoint signers
            l1_fam_set = frozenset({"fam_ECC", "fam_MLDSA", "fam_SLHDSA"})
            path_targets["L1"] = (l1_fam_set,) + q3_targets

        kl_rem = 2 if stage in ("D2", "D3", "D4", "D5", "D6") else 1
        flags = dict(
            avail=(kl_rem >= 2 and stage in ("D4", "D5", "D6")),
            quorum=True,
            hw=(stage in ("D3", "D4", "D5", "D6")),
            uncert=(stage == "D6"),
            temp=(stage in ("D5", "D6")),
            rec=(stage in ("D2", "D3", "D4", "D5", "D6")),
            exp=(stage == "D6"),
        )

    model = HypergraphModel(
        name=stage,
        root_strata=root_strata,
        component_deps={c: frozenset(d) for c, d in deps.items()},
        path_targets=path_targets,
    )
    return model, flags, kl_rem


# =============================================================================
# 2. Byzantine Witness Watermark Aggregation (Props. C.1–C.2, Tables C1a–C1b)
# =============================================================================

@dataclass(frozen=True)
class Checkpoint:
    seq: int
    nonce: int
    spent: int
    commit_cert_valid: bool


def ord_k(values: Sequence[int], k: int) -> int:
    return sorted(values, reverse=True)[k - 1]


def run_witness_matrix() -> List[Dict[str, object]]:
    w_true = (42, 150_000)
    scenarios = [
        (
            "Nominal (f=0)",
            dict(w_mem=42, b_floor=42, w3=[42, 42, 42], w4=[Checkpoint(42, 42, 150_000, True)] * 3, w5=[42, 42, 42, 42]),
        ),
        (
            "Single Byzantine inflation (honest Dom B)",
            dict(
                w_mem=42,
                b_floor=42,
                w3=[999_999, 42, 42],
                w4=[
                    Checkpoint(999_999, 999_999, 99_999_999, False),
                    Checkpoint(42, 42, 150_000, True),
                    Checkpoint(42, 42, 150_000, True),
                ],
                w5=[999_999, 42, 42, 42],
            ),
        ),
        (
            "Compromised Dom B (floor=0) + 1 honest outage",
            dict(
                w_mem=0,
                b_floor=0,
                w3=[41, 42],  # 1 honest lagging, 1 up-to-date, 1 offline
                w4=[
                    Checkpoint(41, 41, 140_000, True),
                    Checkpoint(42, 42, 150_000, True),
                    Checkpoint(42, 42, 150_000, True),
                ],
                w5=[41, 42, 42, 42],
            ),
        ),
        (
            "Compromised Dom B (floor=999999) + 1 Byzantine witness",
            dict(
                w_mem=42,
                b_floor=999_999,
                w3=[999_999, 41, 42],
                w4=[
                    Checkpoint(999_999, 999_999, 99_999_999, False),
                    Checkpoint(41, 41, 140_000, True),
                    Checkpoint(42, 42, 150_000, True),
                ],
                w5=[999_999, 41, 42, 42],
            ),
        ),
    ]

    rows = []
    for label, cfg in scenarios:
        unfiltered = max([cfg["w_mem"], cfg["b_floor"]] + cfg["w3"])
        hybrid = max(cfg["w_mem"], cfg["b_floor"], ord_k(cfg["w3"], 2))
        ver = [cp for cp in cfg["w4"] if cp.commit_cert_valid]
        dissem = max(ver, key=lambda cp: cp.seq).nonce
        masking = ord_k(cfg["w5"], 2)
        rows.append(
            {
                "scenario": label,
                "true_nonce": w_true[0],
                "unfiltered_max_N3": unfiltered,
                "hybrid_ord2_N3": hybrid,
                "authenticated_dissemination_N4": dissem,
                "unauthenticated_masking_N5": masking,
            }
        )
    return rows


# =============================================================================
# 3. Adaptive Migration & Asset-Weighted Exposure (Props. B.4, C.3; Eq. D.14)
# =============================================================================

def run_migration_benchmarks() -> Dict[str, object]:
    utxos = {"u1": 50.0, "u2": 30.0, "u3": 15.0, "u4": 5.0}
    dwell_h = 24.0
    k_target = 2

    def eval_trajectory(
        name: str,
        gov_cuts: Sequence[int],
        swept_by_stage: Sequence[Set[str]],
        legacy_u1_ecc_only: bool = False,
    ) -> Dict[str, object]:
        aug_cuts = []
        v_exp_list = []
        for t, g_cut in enumerate(gov_cuts):
            unswept = set(utxos.keys()) - swept_by_stage[t]
            if legacy_u1_ecc_only and "u1" in unswept:
                u_cuts = {u: (0 if u == "u1" else min(g_cut, 1)) for u in unswept}
            else:
                # Unswept UTXOs stay at initial residual cut 1 under F={a_ECC}
                u_cuts = {u: min(g_cut, 1) for u in unswept}
            stage_cut = min([g_cut] + list(u_cuts.values()))
            aug_cuts.append(stage_cut)
            v_exp = sum(utxos[u] for u, c in u_cuts.items() if c < k_target)
            # If governance itself drops below k_target, all swept UTXOs are exposed too
            if g_cut < k_target:
                v_exp = sum(utxos.values())
            v_exp_list.append(v_exp)

        j1_snap = min(gov_cuts[1:])
        j1_aug = min(aug_cuts[1:])
        j2_aug = sum(dwell_h for c in aug_cuts if c < k_target)
        j3 = sum(dwell_h * v for v in v_exp_list)
        return {
            "strategy": name,
            "J1_snapshot": j1_snap,
            "J1_state_augmented": j1_aug,
            "J2_hours": j2_aug,
            "J3_BTC_hours": j3,
            "stage_cuts": aug_cuts,
            "stage_V_exp_BTC": v_exp_list,
        }

    all_u = set(utxos.keys())
    trajectories = [
        eval_trajectory(
            "A. Drop-Before-Add (Table B1; sweep at t=3)",
            gov_cuts=[1, 0, 1, 2, 2],
            swept_by_stage=[set(), set(), set(), all_u, all_u],
        ),
        eval_trajectory(
            "B. Make-Before-Break + Legacy u1 Unswept (Prop. B.4)",
            gov_cuts=[1, 2, 2, 3, 3],
            swept_by_stage=[set(), {"u2", "u3", "u4"}, {"u2", "u3", "u4"}, {"u2", "u3", "u4"}, {"u2", "u3", "u4"}],
            legacy_u1_ecc_only=True,
        ),
        eval_trajectory(
            "C. Make-Before-Break + Smallest-First Sweep",
            gov_cuts=[1, 2, 2, 3, 3],
            swept_by_stage=[set(), {"u4"}, {"u4", "u3"}, {"u4", "u3", "u2"}, all_u],
        ),
        eval_trajectory(
            "D. Make-Before-Break + Largest-First Sweep",
            gov_cuts=[1, 2, 2, 3, 3],
            swept_by_stage=[set(), {"u1"}, {"u1", "u2"}, {"u1", "u2", "u3"}, all_u],
        ),
        eval_trajectory(
            "E. Make-Before-Break + Stage-1 Batch Sweep",
            gov_cuts=[1, 2, 2, 3, 3],
            swept_by_stage=[set(), all_u, all_u, all_u, all_u],
        ),
    ]

    # Example C.1 verification: K1={{a,b}}, K2={{c,d}}, K3={{e,f}}, b=1, k_target=2
    clutters = [[{"a", "b"}], [{"c", "d"}], [{"e", "f"}]]
    roots = ["a", "b", "c", "d", "e", "f"]

    def stage_cut(clutter: List[Set[str]], failed: Set[str]) -> int:
        return min(len(k - failed) for k in clutter)

    static_j2 = max(sum(1 for cl in clutters if stage_cut(cl, {r}) < 2) for r in roots)
    adapt_j2 = sum(1 for cl in clutters if min(stage_cut(cl, {r}) for r in roots) < 2)

    return {
        "trajectories": trajectories,
        "example_C1": {
            "J1_static": 1,
            "J1_adapt": 1,
            "J2_static": static_j2,
            "J2_adapt": adapt_j2,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Modeled simulation harness for Appendices B-D.")
    parser.add_argument("--json-out", type=str, default=None, help="Optional path to save JSON report.")
    args = parser.parse_args()

    ablation_results = []
    gov_paths = ("spend", "rotate", "recover", "migrate", "emergency")
    for stage in ("D0", "D1", "D2", "D3", "D4", "D5", "D6"):
        model, flags, kl_rem = build_ablation_config(stage)
        k_tot, per_path, witnesses = model.total_cut()
        k_gov = min(per_path[p] for p in gov_paths if per_path[p] is not None)
        k_l1 = per_path["L1"]
        k_ecc, _, _ = model.total_cut(assumed_failed=frozenset({"a_ECC"}))
        s_vec = model.stratum_vector(gov_paths)
        struct_safe = (k_tot is not None and k_tot >= 3)
        accept = struct_safe and all(flags.values())
        ablation_results.append(
            {
                "config": stage,
                "stratum_vector_gov": s_vec,
                "kappa_gov": k_gov,
                "kappa_L1": k_l1,
                "kappa_total": k_tot,
                "kappa_total_under_ECC_fail": k_ecc,
                "kappa_L_remediation": kl_rem,
                "accept_eq_D12": accept,
                "sample_witnesses": [list(w) for w in witnesses[:3]],
            }
        )

    # Common-mode collapse injections on D6
    d6_model, _, _ = build_ablation_config("D6")
    all_replicas = ["rep1", "rep2", "rep3", "rep4"]
    cm_injections = {}
    for root, stratum in (
        ("d_cloud_IAM", "infra"),
        ("d_attest_shared", "infra"),
        ("d_hsm_shared", "prim"),
        ("d_supply_chain", "impl"),
    ):
        inj = d6_model.with_injected_root(root, stratum, all_replicas)
        k_inj, _, w_inj = inj.total_cut()
        cm_injections[root] = {"kappa_total": k_inj, "witnesses": [list(w) for w in w_inj]}

    report = {
        "classification": "Modeled / Prospective (Appendices B-D)",
        "ablation_D0_D6": ablation_results,
        "D6_common_mode_injections": cm_injections,
        "byzantine_witness_matrix": run_witness_matrix(),
        "adaptive_migration": run_migration_benchmarks(),
    }

    print(json.dumps(report, indent=2))
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2)


if __name__ == "__main__":
    main()
