"""Run the frozen Phase 7B model suite and write compressed JSONL datasets."""
import argparse
import collections
import gzip
import hashlib
import json
import platform
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

from experiments.phase7b_structural import architecture_rows, factorial, graph_rows
from experiments.phase7b_temporal import migration_rows, trajectory_case

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_JSON = ROOT / "experiments/phase7b_protocol.json"
PROTOCOL_SHA256 = "0356c1461cbe2cced8c6dfa4f99bf6c373f65f5cda6235ec6a847ff65f4a979f"
PROTOCOL_COMMIT = "3d41b0dcec55491cbaefc1989a02e53da0e7c8b9"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def datasets(output, name, data):
    path = output / f"phase7b_{name}.jsonl.gz"
    rows = 0
    with path.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as f:
        for row in data:
            f.write((json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode())
            rows += 1
    return {"path": path.name, "count": rows, "sha256": sha256(path)}


def numerics(values):
    if not values:
        return None
    return {"min": min(values), "median": statistics.median(values), "max": max(values),
            "mean": statistics.mean(values)}


def graph_summary(rows):
    groups = collections.defaultdict(list)
    for row in rows:
        groups[row["size"], row["family"]].append(row)
    result = []
    for (size, kind), cases in sorted(groups.items()):
        base = [r["queries"]["0"] for r in cases]
        all_results = [query for r in cases for query in r["queries"].values()]
        result.append({"size": size, "family": kind,
                       "baseline_status": dict(collections.Counter(x["status"] for x in base)),
                       "all_radius_status": dict(collections.Counter(x["status"] for x in all_results)),
                       "baseline_distribution": numerics([x["upper"] for x in base if x["status"] == "optimal"]),
                       "density": numerics([r["density"] for r in cases]),
                       "bounded_reference_agreements": sum("enumeration" in x for x in all_results
                                                            if x["status"] in ("optimal", "infinite")),
                       "wall_ms": numerics([x["wall_ms"] for x in all_results])})
    return result


def bootstrap_pairs(pairs, protocol):
    cluster = collections.defaultdict(list)
    for seed, delta in pairs:
        if delta is not None:
            cluster[seed].append(delta)
    seed_means = [statistics.mean(cluster[seed]) for seed in sorted(cluster)]
    observed = [v for _, v in pairs if v is not None]
    if not observed:
        return {"n": 0, "excluded": len(pairs)}
    rng = random.Random(protocol["bootstrap_seed"])
    k = len(seed_means)
    means = sorted(statistics.mean(rng.choices(seed_means, k=k)) for _ in range(protocol["bootstrap_replicates"]))
    return {"n": len(observed), "seed_clusters": k, "excluded": len(pairs) - len(observed),
            "median_delta": statistics.median(observed), "seed_mean_delta": statistics.mean(seed_means),
            "mean_bootstrap_interval_95": [means[int(p * (len(means) - 1))] for p in (0.025, 0.975)],
            "negative": sum(v < 0 for v in observed), "tie": observed.count(0), "positive": sum(v > 0 for v in observed)}


def temporal_summary(rows, protocol):
    migrated = [r for r in rows if r["status"] == "optimal"]
    models = sorted(migrated[0]["results"]) if migrated else ()
    return {
        name: {
            metric: bootstrap_pairs([(r["seed"], r["results"][name][metric] - r["results"]["static_full"][metric])
                                     for r in migrated], protocol) for metric in ("J1", "J2", "J3")
        } | {"disjoint_J2_J3_optimizer_sets": sum(r["results"][name]["J2_J3_optimizer_overlap"] == 0 for r in migrated),
             "status_counts": dict(collections.Counter(r["status"] for r in rows))}
        for name in models
    }


def migration_summary(rows, protocol):
    p = protocol["migration"]
    metrics = ("J1", "J2", "J3", "completion_time", "fee_units", "resource_units", "remaining_sats")
    def strategy_result(row, strategy):
        return row["exact"]["optimum"] if strategy == "exact_lexicographic" else row["strategies"][strategy]

    def delta(x, y, k):
        if x is None or y is None or x[k] is None or y[k] is None:
            return None
        return x[k] - y[k]

    groups = collections.defaultdict(dict)
    for row in rows:
        groups[row["seed"], row["capacity"]][row["governance"]] = row
    comparisons = {}
    for strategy in p["strategies"]:
        comparisons[strategy] = {
            "relative_to_largest_first": {
                metric: bootstrap_pairs([(r["seed"], delta(strategy_result(r, strategy),
                                                           strategy_result(r, "largest_first"), metric)) for r in rows],
                                        protocol)
                for metric in metrics
            },
            "make_minus_drop": {
                metric: bootstrap_pairs([
                    (seed, delta(strategy_result(pair["make_before_break"], strategy),
                                 strategy_result(pair["drop_before_add"], strategy), metric))
                    for (seed, _), pair in groups.items()
                ], protocol)
                for metric in metrics
            },
            "unfinished_cases": sum(strategy_result(r, strategy) is not None
                                    and strategy_result(r, strategy)["remaining_outputs"] > 0 for r in rows),
        }
    return comparisons


def verify_manifest(output):
    report = json.loads((output / "phase7b_run.json").read_text())
    if report["protocol_sha256"] != PROTOCOL_SHA256:
        raise ValueError("Different protocol version")
    for info in report["datasets"].values():
        path = output / info["path"]
        if sha256(path) != info["sha256"]:
            raise ValueError(f"Dataset digest differs: {path.name}")
        with gzip.open(path, "rt", encoding="utf-8") as f:
            count = sum(isinstance(json.loads(line), dict) for line in f)
        if count != info["count"]:
            raise ValueError(f"Incomplete dataset: {path.name}")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--verify", action="store_true", help="Check archived dataset hashes and row counts without rerunning")
    parser.add_argument("--implementation-commit", help="Record the tested implementation commit")
    args = parser.parse_args()
    out = args.output_dir
    if args.verify:
        report = verify_manifest(out)
        print({name: item["count"] for name, item in report["datasets"].items()})
        return
    if sha256(PROTOCOL_JSON) != PROTOCOL_SHA256:
        raise ValueError("Frozen protocol digest mismatch")
    protocol = json.loads(PROTOCOL_JSON.read_text())
    out.mkdir(exist_ok=True, parents=True)
    start = time.perf_counter()
    arch = architecture_rows(protocol)
    contrasts = factorial(arch, protocol)
    print("Architecture complete", len(arch), flush=True)
    graphs = list(graph_rows(protocol))
    print("Graph benchmarks complete", len(graphs), flush=True)
    trajectories = [trajectory_case(seed, protocol["trajectory"]) for seed in protocol["seeds"]]
    migrations = list(migration_rows(protocol))
    print("Trajectory and migration experiments complete", len(trajectories), len(migrations), flush=True)

    all_data = {"architecture": arch, "plane_contrasts": contrasts, "hypergraphs": graphs,
                "trajectories": trajectories, "migration": migrations}
    sources = list(sorted((ROOT / "experiments").glob("phase7b*.py"))) + [
        ROOT / "test_phase7b.py", ROOT / "verification/phase7b_mathematical_controls.smt2",
        ROOT / "docs/PHASE7B_EXPERIMENTAL_PROTOCOL.md", PROTOCOL_JSON,
        ROOT / "appendix_bcd_validation_engine.py", ROOT / "fixtures/original_js_safety.json",
    ]
    historical = {}
    import appendix_bcd_validation_engine as prior
    for outcome in prior.evaluate_original_js_fixtures().items():
        cid, row = outcome
        historical[cid] = {"provenance": "historical_js_safety_fixture", "kappa_total": row["kappa_total"]}
    prior_planes = {
        cid: {"provenance": "phase7a_hypothetical_d7" if cid == "D7" else "reconstructed_phase7a_plane_model",
              "kappa_total": prior.evaluate_architecture_cuts(spec)["kappa_total"]}
        for cid, spec in prior.build_historical_d0_d6_and_d7().items()
    }
    result = {
        "classification": "Proposed / Modeled", "protocol_version": protocol["version"],
        "protocol_sha256": PROTOCOL_SHA256, "protocol_commit": PROTOCOL_COMMIT,
        "phase7a_baseline": protocol["phase7a_baseline"], "implementation_commit": args.implementation_commit,
        "seeds": protocol["seeds"],
        "environment": {"python": sys.version, "platform": platform.platform(),
                        "node": subprocess.check_output(["node", "-v"], text=True).strip(),
                        "z3": subprocess.check_output(["z3", "--version"], text=True).strip()},
        "elapsed_seconds": round(time.perf_counter() - start, 3),
        "source_sha256": {str(path.relative_to(ROOT)): sha256(path) for path in sources},
        "datasets": {name: datasets(out, name, data) for name, data in all_data.items()},
        "historical_and_reconstructed": {"js_fixtures": historical, "prior_plane_models": prior_planes},
        "graph_summary": graph_summary(graphs), "trajectory_summary": temporal_summary(trajectories, protocol),
        "migration_summary": migration_summary(migrations, protocol),
        "H01_H06": {f"H0{i}": "NOT ESTABLISHED" for i in range(1, 7)},
    }
    (out / "phase7b_run.json").write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    verify_manifest(out)
    print("Dataset hashes, counts, and JSON verified", flush=True)


if __name__ == "__main__":
    main()
