"""Rebuild the registered scaling figures from archived raw rows."""
import argparse
from collections import Counter
from pathlib import Path
from statistics import median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from experiments.phase7e_replay import records


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data",type=Path)
    cli.add_argument("--output-dir",type=Path,required=True)
    p=cli.parse_args()
    p.output_dir.mkdir(parents=True,exist_ok=True)
    rows=records(p.data/"cuts.jsonl.gz")
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,
                         "axes.spines.right":False,"svg.hashsalt":"phase7e1","svg.fonttype":"none"})
    sizes=sorted({x["roots"] for x in rows})
    fig,axes=plt.subplots(1,2,figsize=(9,4.3),layout="constrained")
    for method,label,color in (("enum","Cardinality enumeration","#007982"),("smt","SMT with reverse closure","#a64a29")):
        values=[[x["solvers"][method] for x in rows if x["roots"]==n] for n in sizes]
        timings=[[r["worker_wall_s"]*1000 for r in group if "worker_wall_s" in r] for group in values]
        exact=[sum(r.get("lo")==r.get("hi") and "lo" in r and r["lo"] is not None for r in v)/len(v) for v in values]
        axes[0].plot(sizes,[median(g) for g in timings],marker="o",label=label,color=color)
        axes[0].fill_between(sizes,[min(g) for g in timings],[max(g) for g in timings],alpha=.12,color=color)
        axes[1].plot(sizes,exact,marker="o",label=label,color=color)
    for ax in axes:
        ax.set(xscale="log",xticks=sizes,xlabel="Initiating roots")
        ax.set_xticklabels([str(n) for n in sizes])
    axes[0].set(yscale="log",ylabel="Worker wall time (ms)",title="Median and full observed range")
    axes[1].set(ylabel="Exact cut frequency",ylim=(0,1.04),title="Exactness under the registered limits")
    axes[0].legend(frameon=False,fontsize=8)
    fig.savefig(p.output_dir/"cut_scaling.svg",metadata={"Date":None})
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.5,4.5),layout="constrained")
    families=sorted({r["family"] for r in rows})
    exact=Counter(); interval=Counter()
    for r in rows:
        solvers=[s for s in r["solvers"].values() if s.get("lo") is not None]
        if not solvers:continue
        lo=max(s["lo"] for s in solvers); hi=min(s["hi"] for s in solvers)
        (exact if lo==hi else interval)[r["family"]]+=1
    ax.barh(families,[exact[k] for k in families],label="Exact",color="#226d83")
    ax.barh(families,[interval[k] for k in families],left=[exact[k] for k in families],
            label="Bounded interval",color="#d78452")
    ax.set(xlabel="Baseline and residual queries",title="Cut certification by incidence family")
    ax.legend(frameon=False,loc="lower right")
    fig.savefig(p.output_dir/"cut_bound_status.svg",metadata={"Date":None})


if __name__=="__main__":
    main()
