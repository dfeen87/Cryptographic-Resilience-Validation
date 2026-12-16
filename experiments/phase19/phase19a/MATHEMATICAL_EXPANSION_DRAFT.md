# Phase 19A Mathematical Expansion Draft (Conditional Model)

This working draft summarizes the generalized finite-horizon mathematical model evaluated by `phase19_kernel.py` and verified independently by `phase19_diff_verify.py`. All claims are conditional on the declared discrete model.

## 1. Migration Window & Indivisible Scheduling

For each migration claim $i \in \{1,\dots,M\}$ with release slot $r_i \ge 1$, latency bound $\Delta_i$, and finalization cost $c_i^{\mathrm{fin}}$, define the effective migration deadline $d_i^{\mathrm{mig}} = \Delta_i - c_i^{\mathrm{fin}}$. A claim is valid only if $1 \le r_i \le d_i^{\mathrm{mig}} \le H$.

- **Divisible relaxation (Theorem A.9):** Under contiguous slot capacities $\kappa = (\kappa_1,\dots,\kappa_H)$, divisible migration is feasible if and only if for every $1 \le a \le b \le H$, $\sum_{i: a \le r_i,\, d_i^{\mathrm{mig}} \le b} w_i \le \sum_{t=a}^b \kappa_t$, equivalent to bipartite max-flow equaling $\sum_i w_i$.
- **Indivisible MILP:** Binary indicators $x_{i,t} \in \{0,1\}$ for $t \in [r_i, d_i^{\mathrm{mig}}]$ satisfy $\sum_t x_{i,t} \le 1$ and $\sum_{i: r_i \le t \le d_i^{\mathrm{mig}}} w_i x_{i,t} \le \kappa_t$, maximizing $\sum_{i,t} x_{i,t}$ (`maximize_migrated_claim_count`). Complete feasibility (`status == 0` and `opt_completed == M`) is strictly separated from max-cardinality partial completion (`opt_completed < M`).
- **4-step non-blocking skipped-item EDF & `w_max` slack (Theorem A.10 / Eq. A.29):** Ordering valid claims by $(d_i^{\mathrm{mig}}, \pm w_i, i)$ and packing eligible unscheduled items slot-by-slot without blocking guarantees $100\%$ completion when $r_i = 1$ for all $i$ and $\sum_{d_i^{\mathrm{mig}} \le t} w_i \le \sum_{s=1}^t \max(0, \kappa_s - (w_{\max} - 1))$ for all $t \in \{1,\dots,H\}$. Unrestricted Conjecture C.1 (dropping indivisibility or slack conditions) fails via CE1 and CE2.

## 2. Joint Containment, Ownership Minimax, and Partial Distinguishability

- **Worst-case value loss (Theorem A.5):** Given normalized claim values $\bar{v}_i \ge 0$ ($\sum_i \bar{v}_i = 1$) and admissible surviving subset family $\mathcal{B}$, $C_{\mathrm{val}}^{\mathrm{wc}} = 1 - \max_{B \in \mathcal{B}} \sum_{i \in B} \bar{v}_i$.
- **Ownership minimax LP (Theorem A.7):** Over domain supports $\{\mathcal{D}_i\}_{i=1}^N \subseteq 2^{\Omega}$ and refusal fraction $r \in [0, 1]$, fractional transversal $\tau^*$ equals fractional packing $\nu^*$ by LP duality. A randomized fixed-decision policy $\mu_o \in \Delta(\Omega) \cdot (1 - r)$ achieves $V^*(r) = \min_i \mu_o(\mathcal{D}_i) = (1 - r) / \tau^*$ with wrongful recovery $W_i = 1 - r - \mu_o(\mathcal{D}_i)$, whereas strict binary deterministic refusal $r \in \{0,1\}$ with deterministic support choice collapses to $0$ on the triangle overlap $\mathcal{D}_1=\{a,b\}, \mathcal{D}_2=\{b,c\}, \mathcal{D}_3=\{a,c\}$.
- **Partial distinguishability (Proposition A.8):** For conditional observation laws $P_i$, the minimax LP maximizes $v$ subject to $\sum_j P_i(j) z_{i,j} \ge v$ and $\sum_i z_{i,j} \le 1 - r$, strictly tightening the two-party TV upper bound $\frac{1-r}{2}(1 + \mathrm{TV}(P_1, P_2))$ ($2/3 < 7/10$ at $r=0$ for $P_1=(4/5,1/5), P_2=(2/5,3/5)$).

## 3. Inclusion–Exclusion & Tail-Risk Separation

- Across $2,200$ runs evaluating obligations $O_1 \dots O_5$ on the same run ($F_j = \neg O_j$), $|\bigcup_{j=1}^5 F_j| = \sum_{\varnothing \ne S \subseteq \{1..5\}} (-1)^{|S|-1} |\bigcap_{j \in S} F_j|$.
- Under shared-root exposure with frequency $p$, loss severity $s$, and confidence level $\beta$, $\mathrm{CVaR}_\beta = s \min\{1, p/(1-\beta)\}$ (Section A.10), separating tail severity from mean delay-breach probability.
