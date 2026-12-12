"""Render a reproducible evidence overview and export its underlying tables."""
import argparse
from collections import Counter
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

from experiments.phase7e_replay import read, records
from experiments.phase7f_package import write


F_COMMAND = "python -m experiments.phase7f_figures --output-dir reports/phase7f"
C_COMMAND = "python -m experiments.phase7c_figures reports/phase7c"
E_COMMAND = "python -m experiments.phase7e_figures reports/phase7e --output-dir reports/phase7e"
OUT = "reports/phase7f/evidence_overview.svg"
SUMMARY = "reports/phase7c/summary.json"
CUTS = "reports/phase7e/cuts.jsonl.gz"
FORMAL = "reports/phase7d/solver_outcomes.jsonl.gz"


def source_map():
    """Paths are relative to the repository root."""
    entries = [
        ("Structural concentration", "reports/phase7c/concentration.svg",
         ["reports/phase7c/structural.jsonl.gz", SUMMARY], C_COMMAND, "whole figure"),
        ("Minimum-cut distribution", OUT, [CUTS], F_COMMAND, "A"),
        ("Architecture and interactions", OUT, ["reports/phase7c/architectures.jsonl.gz", SUMMARY], F_COMMAND, "B"),
        ("Mobile v. static", "reports/phase7c/trajectories.svg",
         ["reports/phase7c/trajectories.jsonl.gz", SUMMARY], C_COMMAND, "whole figure"),
        ("Migration strategy", OUT, ["reports/phase7c/migration.jsonl.gz", SUMMARY], F_COMMAND, "C"),
        ("Scaling and limits", "reports/phase7e/cut_scaling.svg", [CUTS], E_COMMAND, "whole figure"),
        ("Scaling certificate outcomes", "reports/phase7e/cut_bound_status.svg", [CUTS], E_COMMAND, "whole figure"),
        ("Formal evidence", OUT, [FORMAL], F_COMMAND, "D"),
    ]
    return [{"topic": topic, "figure": figure, "datasets": data, "command": command, "panel": panel}
            for topic, figure, data, command, panel in entries]


def datasets():
    summary = read(Path(SUMMARY))
    exact, bounded = Counter(), []
    for row in records(Path(CUTS)):
        certs = row["solvers"].values()
        low = max(c["lo"] for c in certs)
        high = min(c["hi"] for c in certs)
        if low > high:
            raise ValueError("Empty cut interval")
        if low == high:
            exact[low] += 1
        else:
            bounded.append({k: row[k] for k in ("family", "seed", "roots", "failed")} |
                           {"low": low, "high": high})
    architecture = {
        label: summary["factorial"][key] for label, key in (
            ("Classical, all governance planes", "0:total_all"),
            ("Hypothetical, all governance planes", "32:total_all"),
            ("Classical, five-way interaction", "0:interaction_31"),
            ("Hypothetical, five-way interaction", "32:interaction_31"),
        )
    }
    migration = {strategy: {population: summary["migration"][f"{strategy}:{population}"]
                            for population in ("unconditional", "both_complete")}
                 for strategy in ("batch", "density", "dependency", "largest", "offline", "risk", "smallest")}
    formal = {}
    for row in records(Path(FORMAL)):
        formal.setdefault(row["obligation"]["method"], Counter())[row["status"]] += 1
    return {"phase7e_exact_cuts": dict(sorted(exact.items())), "phase7e_bounded_cuts": bounded,
            "phase7c_architecture": architecture, "phase7c_migration": migration, "phase7d_obligations": formal}


def error_bar(axis, vals, yi, color, marker="o"):
    low, high = vals["intervals"]["familywise_95"]
    x, upper = vals["mean"]
    if x != upper:
        raise ValueError("Point means required in this figure")
    axis.errorbar(x, yi, xerr=[[x - low], [high - x]], marker=marker, color=color,
                  elinewidth=1.5, markersize=4, capsize=3, zorder=3)


def render(data, output):
    mpl.rcParams.update({"svg.hashsalt": "phase7f-v1", "svg.fonttype": "none", "font.size": 9,
                         "axes.spines.top": False, "axes.spines.right": False})
    teal, amber, purple = "#007c83", "#a65b00", "#7654a6"
    fig, axes = plt.subplots(2, 2, figsize=(13.0, 8.5), layout="constrained")
    a, b, c, d = axes.flat
    points = data["phase7e_exact_cuts"]
    a.bar(points.keys(), points.values(), color=teal, width=.75)
    a.set(title=f"A. Scaling cut distribution ({sum(points.values())} exact)",
          xlabel="Minimum initiating-root count", ylabel="Cut queries")
    a.set_xticks(range(0, max(max(points), 21) + 1, 3))
    a.text(.98, .97, f"{len(data['phase7e_bounded_cuts'])} interval certificates\nin accompanying table",
           transform=a.transAxes, ha="right", va="top")
    for j, (label, vals) in enumerate(data["phase7c_architecture"].items()):
        error_bar(b, vals, j, teal if j % 2 == 0 else purple)
    b.set_yticks(range(4), data["phase7c_architecture"].keys())
    b.invert_yaxis()
    b.axvline(0, color="#696969", linewidth=.8)
    b.set(title="B. Composite cut effects (32 paired clusters each)", xlabel="Mean change in initiating-root count")
    for j, (label, populations) in enumerate(data["phase7c_migration"].items()):
        for key, offset, color, marker in (("unconditional", -.13, teal, "o"), ("both_complete", .13, amber, "s")):
            error_bar(c, populations[key], j + offset, color, marker=marker)
    c.set_yticks(range(7), [s.capitalize() for s in data["phase7c_migration"]])
    c.invert_yaxis()
    c.axvline(0, color="#696969", linewidth=.8)
    c.set(title="C. Migration exposure relative to Make-Before-Break",
          xlabel="Mean paired change in J₃ / (initial satoshis × horizon)")
    for color, marker, label in ((teal, "o", "All pairs"), (amber, "s", "Both complete")):
        c.plot([], [], marker, color=color, label=label)
    c.legend(frameon=False, loc="best")
    methods = list(data["phase7d_obligations"])
    offsets = [0] * len(methods)
    for status, color, label in (("unsat", teal, "UNSAT"), ("sat", amber, "SAT"), ("pass", purple, "Finite pass")):
        counts = [data["phase7d_obligations"][m].get(status, 0) for m in methods]
        d.barh(methods, counts, left=offsets, color=color, label=label)
        offsets = [n + k for n, k in zip(offsets, counts)]
    d.set_yticks(range(len(methods)), [m.replace("_", " ").capitalize() for m in methods])
    d.invert_yaxis()
    d.set(title="D. Formal outcome counts by obligation design", xlabel="Registered obligations")
    d.legend(frameon=False, loc="lower right")
    for axis in (a, b, c, d):
        axis.set_axisbelow(True)
        axis.grid(axis="y" if axis is a else "x", color="#dddddd", linewidth=.65)
        axis.title.set_fontweight("bold")
    fig.suptitle("Structural, economic and formal evidence  ·  Proposed / Modeled",
                 fontweight="bold", fontsize=15)
    fig.supxlabel("B and C: frozen Phase 7C familywise 95% cluster-bootstrap intervals · populations are shown separately",
                  color="#333333", fontsize=9)
    fig.savefig(output, metadata={"Date": None})
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    out = parser.parse_args().output_dir
    out.mkdir(parents=True, exist_ok=True)
    data = datasets()
    write(out / "evidence_tables.json", data)
    write(out / "figure_sources.json", source_map())
    render(data, out / Path(OUT).name)


if __name__ == "__main__":
    main()
