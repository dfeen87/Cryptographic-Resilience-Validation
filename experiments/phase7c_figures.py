"""Render two figures from the verified, archived analysis summary."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report_dir",type=Path)
    args=parser.parse_args()
    out=args.report_dir
    data=json.loads((out/"summary.json").read_text())
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,
                         "axes.spines.right":False,"svg.hashsalt":"Phase7C1"})
    fig,ax=plt.subplots(figsize=(7.25,4.4),layout="constrained")
    for name,label,color in [("infra_add","Infrastructure addition","#007c83"),
                             ("admin_add","Administration addition","#285da8"),
                             ("admin_replace","Administration replacement","#aa5428")]:
        x=[0,25,50,75,100]
        cells=[data["fall_below_target"][f"{name}:{r}"] for r in x]
        lower=[c["intervals"]["ordinary_95"][0] for c in cells]
        upper=[c["intervals"]["ordinary_95"][1] for c in cells]
        # Plot both endpoints of the identification interval when a cut is bounded.
        ax.fill_between(x,lower,upper,color=color,alpha=.13)
        ax.plot(x,[c["mean"][0] for c in cells],marker="o",color=color,label=label)
        ax.plot(x,[c["mean"][1] for c in cells],color=color,linestyle="--",linewidth=1)
    ax.set(xlabel="Components in common-mode intervention (%)",ylabel="Frequency of residual cut below 2",
           xticks=x,ylim=(-.03,1.03),title="Dependency concentration under a one-root failure budget")
    ax.legend(frameon=False,fontsize=9)
    fig.savefig(out/"concentration.svg",metadata={"Date":None})
    plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(9.1,4.5),layout="constrained")
    for ax,metric,label in zip(axes,("J2","J3"),("Change in hours below target",
                                                "Change in exposed fraction of asset-hours")):
        models=["mobile","persistent","remediation","rate_limited","math_irreversible","mixed"]
        rows=[data["trajectories"][f"{n}:{metric}"] for n in models]
        means=[r["mean"][0] for r in rows]
        bounds=[r["intervals"]["ordinary_95"] for r in rows]
        ax.errorbar(means,range(len(rows)),xerr=[[max(0,m-b[0]) for b,m in zip(bounds,means)],
                     [max(0,b[1]-m) for b,m in zip(bounds,means)]],fmt="o",capsize=3,color="#285da8")
        ax.axvline(0,color="#5a6570",linewidth=.8)
        ax.set(xlabel=label,yticks=range(len(rows)),yticklabels=[n.replace("_"," ") for n in models])
        ax.invert_yaxis()
    fig.suptitle("Adversarial trajectories relative to full static compromise")
    fig.savefig(out/"trajectories.svg",metadata={"Date":None})
    print("Matplotlib",matplotlib.__version__)


if __name__=="__main__":
    main()
