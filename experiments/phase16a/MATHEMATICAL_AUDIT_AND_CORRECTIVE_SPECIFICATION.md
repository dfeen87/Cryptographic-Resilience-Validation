# Phase 16A — Mathematical audit and corrective specification

**Beyond Cryptographic Failure — Mathematical Foundations of Distributed Quantum-Threat Containment**  
**Research author** Don Michael Feeney Jr. · Member of Information Physics Institute  
**Audited revision** [97a158f6971201116d1cc84428f3f89fedf6e75e](https://github.com/dfeen87/Cryptographic-Resilience-Validation/tree/97a158f6971201116d1cc84428f3f89fedf6e75e) · [draft PR 32](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/32) · 13 December 2026  
**Scope** Phases 10H–15B. Normative corrections for SOL. The source manuscript used for section references is *Beyond Cryptographic Failure - Phase 14 Qualification Revision.docx*, SHA-256 `862c7f047fabd26c1c60498814ff21cceaff344050985ebb8b0b35b14f41722d`. This record supersedes conflicting interpretations, preserves historical evidence, and makes no change to the manuscript or executable baseline.

## Part I — Executive scientific assessment

**Disposition — major revision before submission of the combined claims.** The core conditional reductions survive scrutiny. The strongest results specify what an adversary can achieve on one history, the cost of retiring authority under stated availability rules, and the penalty from uncertainty about capture. All require an explicit model of which credentials remain accepted. None establishes the independence of real domains, a time to quantum compromise, or an operational security guarantee. A paper on the corrected mathematical results is defensible without full mechanization if every formal and empirical claim is narrowed to its actual evidence.

| Question | Audit decision |
|---|---|
| Can the solver restrict lane choice? | Yes for homogeneous fixed duration and the stated nested capture windows. The claimed simultaneous componentwise minimum is false. The replacement uses a circular order or a two-lane exchange. It preserves every feasible batch-size word, including its cost when that cost depends only on the word. |
| Is the continuous bound necessary? | Yes. A minimum of centered cumulative starts on a period gives even an integer-witness bound. An independent safety inequality supplies the missing link for overlap. No periodicity assumption on the input schedule is required. |
| Are the two Regime 3 families minimal? | Yes for a clean start, unit mobile rate, $a=b=1$, all integer $d\ge1$, minimizing $n$ over all integer $q$. The witnesses do not establish uniqueness of $q$. Regime 4 minima through $d=3$ follow below, including **72 lanes, threshold 43** for three-step overlap. |
| Is 13g exact? | Yes in the deterministic, globally budgeted binary game. The written proof needs an admissible costly play. The Lean lower-bound conclusion omits this premise, and the Phase 15B file fails compilation. |
| Which complexity claims survive? | Supplied-schedule safety is strongly coNP-complete. The unequal-size two-step zero-cost problem is coNP-complete for **compact binary multiplicities**. It is polynomial with explicit lanes. Equal sizes permit a simpler two-step cap optimization. General budgeted synthesis has a separate quantifier structure. |
| What changes the scientific record? | Phase 15B's large-price implementation can return false infeasibility. The manuscript's local age update mixes conventions. The 15A Independent Set proof miscomputes the initial cut. The claimed 164-count reconciliation lacks a source trace. The six-site example needs a lane-level intersection argument. |
| What is newly proved here? | See III.2 for a sharp nonadaptive Shannon identity, III.4–6 for maintenance, III.7 for admissible forcing, III.8 for encoding-sensitive complexity. These are deductions for independent review, with no assertion of publication priority or new kernel verification. |

### Reading the evidence

A **proof** below means a mathematical argument within the specified model. **Checked** refers to an explicitly rerun operation. **Reported** preserves a prior assertion without certifying its execution here. **Open** means the stated inference lacks sufficient support. A counterexample to an extension leaves a theorem with its hypotheses intact. The theorem register distinguishes model truth, source correspondence, formal scope, and empirical coverage.

## Part II — Theorem qualification matrix

The keys H, I, J, K refer to [10H](../phase10h/MATHEMATICS.md) and [10I–K](../phase10k/MATHEMATICS.md). T1–T8 follow [Phase 11](../phase11/MATHEMATICS.md) and its [information model](../phase11/INFORMATION.md). Lettered propositions and 13-series labels follow manuscript §§3.9–3.18. A–H in the evidence column are campaigns, not independent replications. When attached to a declaration or formal scope, K, Q, A and B denote the Lean sources in phases 10K, 11, 15A and 15B respectively. **The 15B declarations are candidates only.** References in brackets are indexed in V. Obligation numbers map to VI.

| Result and indispensable scope | Deductive qualification | Source evidence and formal scope | Attribution and remaining work |
|---|---|---|---|
| 10H-1 and H1, monotone root clauses, total map, unrestricted extra roots | Exact all-prior equivalence. Images may collide. Testing reachable states alone is weaker. | 10H `correspondence.py` vs `oracle.py`, K does not prove root extraction | Direct monotonicity [5–7]. 12 |
| 10H-2, extremal equality corollary and H2 | Conservative under path simulation, aligned assets, clocks and thresholds. Equality is coordinatewise. All-initial constant traces suffice for H2. | 10H switching controls, 10K `dynamics.py`. No full refinement | Direct extremization. 12 |
| I1 conservation and sharp attribution range, I2 two clocks | Exact on a fixed branch with conserved nonnegative tags, fresh identities and shared prefix state. Zero starting stock or include opening balances. | `ledger.py`, K `stockStep` and `suffixChange` only | Accounting identities and application. 12 |
| I3 transport defect | Exact finite-cut unmatched mass for divisible units or unit tags. History correction can be loose. | `transfer.py` and 10K reference, no transport mechanization | Ordered matching [1]. 12 |
| J1 admissibility and joint additional cost, J2 inverse recurrence | Exact with persistent-only discrepancy explanations in history queries, complete paths independent of persistent choices and monotone requirements | `dynamics.py`, `obligations.py`, K `combineGenerators` is set algebra | Diagnosis [5], integration. 12 |
| K1 factor, binary exception, composition | Exact finite nonnegative fractional cover by LP duality. Finite factors compose. | `transfer.py`, K dot-product lemmas and certificate bounds, no LP existence theorem | Fractional covering [8]. 12 |
| K2 obstruction criterion and price | Exact for binary supports and all candidate demands. Singleton obstruction gives infinity. | K `windowCriterion` covers the logical implication given forbidden-set characterization | Hypergraph coloring [8]. 12 |
| K3 fractional windows, K4 product, K5 budget gap | Sharp for the specified support families. Product is attainable, not compulsory. | 10K `example.py`, `extensions.py` and cover arithmetic in K | [5,8], application. 12 |
| T1, P12-10 and minimal-circuit pruning | Exact for exogenous slots, idling, one acquisition per token, earliest deadlines, standing suppliers and nonconsuming probes | `containment.py`, campaign A. Q `deficitCover` assumes the feasibility criterion | Hall and transversal circuits [1–3], diagnosis [5]. 10,12 |
| T2, Cor. 2a, prior-sensitive root map | Exact with nonempty admitted histories and nonnegative aligned weights. Feasibility transfer is needed for the converse. | `exposure`, `contained`, Q `universalCut` and `knownRoute` give logical fragments | [5–8]. 12 |
| Public evolution limit | Equal transcript law under complete simulation. Does not rule out fresh uncopyable inputs. | Q `publicUpdate` is deterministic congruence only | Conditional simulation [13–15,23]. 12 |
| T3 simultaneous placement and quorum window | Exact for one maximizing persistent incidence valid across versions, unrestricted mobile targets, separate omissions | `design.py` and 11 scenarios. Q `quorumWindow` is arithmetic | Threshold application [9–11]. 11,12 |
| T4 reuse floor and weighted optimum | Exact for free assignments, unit loads, fixed nonnegative weights and reusable effective versions | `renewal.py`, Q `visitBalance`, `reuseFloor`, `finiteReuse` do not optimize weights | Counting and scheduling [16–18]. 12 |
| T5 interval test, unit and weighted solvers, causal recurrence | Exact for irreversible reset, exogenous left-closed danger and observation tree with perfect recall | `renewal.py`, Q `suffixBarrier` and `elapsed` are partial | Interval piercing and games [17,18,33]. 06,12 |
| L8a, T8 and unit corollary | Exact nested windows, free initialization, any permanent lanes, no downtime, additive fixed prices, $N>0$ | `selective.py`, G. No formal matching/partition equivalence | Hall deficiency [1–2], selective application. 08 |
| T6 and terminal deficiency | Exact classical uniform affine fibers with value-independent eligibility, fixed public rows and one declared answer | `information.py` binary exhaustive, A–C. No probabilistic Lean proof | [1,19–22]. 10 |
| T7, dual interpretation, coloop criterion | Sharp over all subsets on one contracted ground set. Restricted route family need not attain it. | `dual.py`, B. Q `projectionBound` assumes increment inequalities | Matroid duality and intersection [2–4]. 10 |
| Prop. A, regimes 1–4 | Exact for independent selection of outage/security sets, full mobile targeting, same-stage nominal quorums | D. A `propA_regime4_exact` checks integer arithmetic, not attainability | [9–11]. 11 |
| Props. B, E, active service and honest intersection | Exact residual substitution under arbitrary individual lanes and instantaneous renewal | G fixtures and selective oracle. No general formal theorem | T8 plus threshold arithmetic. 08,11 |
| §3.11 target-zero decision, uniform computation, structured safety | NP-complete for binary linear target-zero. Uniform error polynomial with suitable oracles. Structured boundary depends on the compromised set. | B, G. Exhaustive 11 implementation is not the polynomial algorithm | [3,4,24]. 08,10 |
| Prop. C, truncation, U1a flag criterion | Exact for common-deadline linear certainty, or for deterministic multideadline certainty using one consistent assignment. Truncation includes equality. | A. Q does not formalize closure or timed flags | [1–4,20–22]. 10 |
| Prop. D, adaptive binary submissions | Upper bound under shadow legality. Equality needs one attaining plan executable before the required guesses. | C and 15A expectimax, no Lean probability theorem | [19–22], restricted extension. 10 |
| L13a, T13b, Cor. 13c | Exact restriction, quotient optimization and sandwich. FPT jointly in explicit field order and quotient dimension with efficient oracles. | B and 15A `theorem_13b_quotient_solver`. No full formalization | [2–4,20–22]. 10 |
| T13d Shannon and MAP boundary | Stated bound valid. Sharp replacement below uses an independent-set maximum and may cost more. | H, numerical Shannon vs rational MAP. No Lean entropy proof | [3,19–22,25,34,35]. 10 |
| T13e monotone quorums | Both non-cover conditions exact for the stated universal product of families. Site membership and lane intersection require separate checks. | D, 166 proper nonempty monotone families on four lanes. No distributed protocol formalization | [9–11]. 11 |
| T13f, quadratic conditions, greedy extension | Correct for homogeneous $d=1$ with corrected age indexing. Maximal width guarantees feasibility, not minimum spend. | E, A suffix algebra, B conditional recurrence, finite SMT | [1,13–18]. 02–04 |
| 15A/B multistep state, general bounds and minima | Repaired in III.4–6. Width choice remains a search. Startup is a separate constraint. | `multistep_exact.py`, 15B ledger. A conditional startup arithmetic, B cap and family fragments | Scheduling application and candidate strengthening. 02–05 |
| T13g and 15A/B strengthening | Exact for admissible deterministic binary histories with global error budgets. No randomized expected-cost claim. | F, 15A belief DP, 15B policy traversal. A/B expensive branch lacks a reachability conclusion | [14–18]. 01,06 |
| T13h | NP-complete with explicit overlapping incidence, fixed $b=1,N=3$, safety only | G, 15A `verify_thm13h_vc_instance`. No formal reduction | Vertex cover [26]. 08 |
| T13i, synchronized cap and decoupling | Exact common-boundary class and $b=m-1$ specialization. The source manuscript already uses $q=6$. | G, 15B `common.py`. B only special cap arithmetic | [1,26]. 07–09 |
| T13j | Weak NP-completeness at two bins for binary loads, strong for variable bin count with suitable encoding. Fixed-bin DP is pseudo-polynomial. | G, 15A brute force and DP. No formal reduction | [26–27]. 08 |
| 15A/B asynchronous results | Safety hardness valid after correcting $j=0$. Two-step hardness depends on encoding. Positive gap exact for $M\ge1$. | 15B five graphs, 200 DP checks, five price points. A/B selected arithmetic only | [26–28]. 07–09 |

## Part III — Corrected statements and proofs

### III.1. From root assertions to joint exposures

**Transfer and conservation.** In a finite disjunction of conjunctive root causes $c$, the unrestricted additional cost at prior $F$ is $\min_c |c\setminus F|$. Each winning augmentation must supply the missing members of some clause, and that difference suffices. For a total map $p$, residual dominance at every prior is equivalent to each concrete clause $c$ containing, after mapping, an abstract clause $a\subseteq p[c]$. Necessity uses $F=c$. Sufficiency uses $a\setminus p[F]\subseteq p[c\setminus F]$. An empty cause is free, an absent cause impossible. Restricted residual actions need an additional witness-preservation condition.

If the map also sends every full path to a path, matching values and nonnegative dwell give smaller or equal minimum post-initial cut and larger or equal cumulative below-threshold duration and exposure in the comparison model. Extremize separately. Equality of a coordinate holds exactly when a concrete optimum and its image both attain the abstract value, by squeezing the image between the two extrema. If every state is initial and has self-loops, every stage-state pair extends to a constant trace. Thus switching alone cannot affect the stagewise minimum, although it can change the sums.

Induct on the unique ancestry of a branch. Subtract the spent inputs, add outputs, and apply each conserved gross/tag transfer equation. Live value plus cumulative fees and exits equals opening value plus inflows, separately for each coordinate. With gross bin $c$, total gross $C$, total tag $T$, allocating all possible tag first outside or inside the bin gives exactly $[\max(0,T-C+c),\min(c,T)]$ in integer units. Greedy filling of the other bins realizes each point. Siblings cannot be summed. Restore a common prefix before replay. Only realized additive contributions can be subtracted on reversal. For old/new suffixes and prefix triples $(5,0,5),(0,5,0)$, the maxima change from 5 to 10 while subtracting and adding separate suffix maxima gives 5.

For unaligned tagged units sorted by finite cut, a demand at cut $r$ can use supply of cut at most $r$. At each cut add supply first. Greedy matching leaves cumulative unmatched mass equal to the larger of the previous shortfall and $A_D(r)-A_M(r)$. This proves the sharp maximum positive prefix deficit, attained at threshold $r+1$ for a maximizing cut. Sum with nonnegative dwell along one assigned comparison history per demand history, then maximize. This does not identify lineage or independently bound governance.

**Persistent history algebra.** In J1 only persistent failures explain the discrepancies. A separate prior-authorized query may credit the prior itself. For a fixed clause, pay its missing members once and then the transversal number of scopes still disjoint from prior and clause. At threshold $\tau>0$, fewer than $\tau$ missing elements is equivalent to hitting all $\tau$-subsets of the remaining clause. Upward-closed predicate families compose by union of generators for disjunction and pairwise set union for conjunction, deleting strict supersets. Initialize with discrepancy transversals, propagate along incoming edges, intersect with stage requirements, and retain the world and complete continuation. Induction gives all feasible persistent supersets at each node. A path that dies later is inadmissible. If additional failures can disable a transition or invalidate earlier evidence this pruning argument fails.

**T1–T2 and 2a.** Fix one world and one route per requested probe. Contract grants and take each token's earliest deadline. Expand time capacities into unit slots. Acquiring each unsupplied token once gives a matching, and a matching gives a complete history by idling. Hall's condition fails precisely when an inclusion-minimal deficient subset survives unsupplied. Hitting its supplier union removes at least one member. Conversely a missed union leaves that entire circuit. Add all discrepancy scopes to the same hitting problem, minimize over common choices, and take infinity if none. For a circuit $U$, deleting any token gives $|U|-1\le C(U-i)\le C(U)<|U|$. Integer equality rules out a private positive slot. Iterative removal of tokens with such a slot cannot delete a circuit. Under total capture truncation $B_m$, retain old circuits of size **at most** $B_m+1$ and add formerly independent sets of size exactly $B_m+1$, by minimal dependence.

After checking $\rho(\varnothing)\le b$, universal containment fails exactly when an affordable singleton exists. For common nonnegative weights, maximum exposure equals $\max_{\rho(S)\le b}\sum_{j\in S}w_j$ because a realizing history may only add nonnegative terms. Conversely each full enabled set is feasible. The all-budget exposure order plus preservation of feasibility implies cost order by taking the concrete minimum budget and weights one on the requested set and zero outside. The reverse follows by feasible-set inclusion. This statement is about opportunities. A transfer that consumes an input requires a transition model. Public evolution from a reproducible state gives equal transcript laws by induction using the same conditional distribution of fresh coins at each step. Any additional receiver-side distinction invalidates that premise.

**K1–K5.** For each demand row $x$ and finite nonnegative model rows $y_i$, minimize $\sum_i\lambda_i$ subject to $\lambda\ge0,\sum_i\lambda_i y_i\ge x$. The dual maximizes $p\cdot x$ over $p\ge0,p\cdot y_i\le1$. A missing positive coordinate gives infinity. Otherwise finite LP duality and price normalization give the exact uniform factor after maximizing over $x$. Composing covers multiplies their masses. For binary rows a nonzero demand covered with mass at most one must be contained in each positive-weight covering row. Thus minimal infeasible requests characterize transfer. A window family detects every possible violating demand iff it contains every obstruction whole in some window. A missed obstruction itself passes every restricted test. On an obstruction of size $s>1$ uniform prices require $s/(s-1)$ and its single deletions at weight $1/(s-1)$ attain it. Singletons give infinity. Feasible subsets of a demand are independent sets of the obstruction hypergraph, giving the fractional coloring interpretation.

Sum locally valid inequalities using any fractional window cover. For all $k$-subsets the minimum mass is $n/k$ by counting incidences and uniform weights. All binary supports against subsets of one window attain this bound with identical projections. A grid of $a$ rows and $b$ columns, compared successively to one row and one cell, attains factors $a,b,ab$ by uniform prices and the respective covers. If a single-domain fractional cover has cost $f$ on a nonempty universe, expanding unions of at most $b\ge1$ sets gives the lower bound $\max(1,f/b)$. Sampling $b$ sets independently from normalized cover weights and scaling by $[1-(1-1/f)^b]^{-1}$ gives the upper bound. For views indexed by $r$-subsets of $m$ domains, choosing $b$ misses exactly $\binom{m-b}{r}$ views. Symmetry and uniform prices give the reciprocal covered fraction. Covering all requires $m-r+1$. At $m=4s,r=2s,b=s$ the missed fraction is at most $2^{-s}$ while $s+1$ additional domains are needed. Approximate price agreement does not imply approximate root count.

### III.2. Information, acquisition and verification

**T6, C and U1a.** Work over a specified finite field of size $\ell$ with uniform source, classical observations, fixed world, and a fixed admissible persistent set. Contract all public and supplied rows first. Assume feasible capture sets are exactly the independent sets of $M$, including realizability, or replace that phrase by the actual hereditary family for the single-attempt minimization. For target $S$ define

$$
d_R(S)=\min_{I\in\mathcal I(M)}[r(S\cup I)-r(I)].
$$

Fix the strategy's random coins. Every source vector consistent with a capture transcript follows the same choices by induction, so a reachable leaf is a uniform affine fiber. Its projection on requested rows has dimension $r(S\cup I)-r(I)$ and equal-size preimages. Even if a route is chosen at the leaf, success is bounded by $\ell^{-d_*}$ for the minimum over routes. A realizing schedule for one minimizer and one feasible answer attains this. Minimize over persistent choices only after redoing contraction for each. Certain success is equivalent to closure. With a free **information** matroid this reduces to independence of unsupplied requests in the capture matroid. Distinguish no route, no admissible world and empty route.

At several deadlines certainty requires one assignment of observations to slots with nested acquired prefixes spanning every cumulative requirement when due. Necessity follows by taking a realizing transcript, since any missing span leaves at least two possible answers on that prefix. Sufficiency follows by executing that assignment. Independent tests at separate deadlines can reuse incompatible slots. With a uniform independent token per row the residual exponent is $d_0(S)=|S|-m(S)$, equivalently maximum Hall deficiency, by adding that many universal slots and then deleting them from a full matching.

**D, bounded verification.** With static admissible routes, binary exact accept/reject only, no extra leakage, and exogenous eligibility, at most $K$ classical submissions succeed with probability at most $\min(1,K\ell^{-d_*})$. Equality requires only **one** attaining capture plan allowing $\min(K,\ell^{d_*})$ distinct consistent guesses in sequence for its minimizing route, a sufficient condition weaker than requiring every minimizer to fit. For $K=0$ the probability is zero. Force every response in a shadow strategy to reject, stopping on an illegal counterfactual request. Each real first success has an identical shadow prefix to its submission. The shadow conditions only on linear observations, so the probability of correctness at each submission, summed over its disjoint reachable leaves, is at most $\ell^{-d_*}$. Union bound and average over coins. The stipulated distinct guesses exhaust the required fraction of an equiprobable answer fiber. A real reject posterior need not be affine.

**T7 and localized optimization.** Let $h(U)$ be maximum common independent cardinality. Taking a basis of matchable $I$ gives $r(I)\le h(S\cup I)$. Nullity of $M$ is monotone. Thus the independent-token overstatement for a fixed $I$ is at most $\Delta(S\cup I)$ where

$$
\Delta(U)=|U|-m(U)-r(U)+h(U).
$$

Adjoining an element raises this expression weakly. If both ranks rise it extends every common independent set, otherwise the cardinality term suffices. At the full request the gap equals $\Delta(E)$. Matching a maximum subset of $S$ proves the gap nonnegative. Extending a common maximizer to two bases gives minimum union size $m(E)+r(E)-h(E)$ because the intersection can never be larger. Its complement is a largest simultaneous rank-preserving deletion, equivalently common independence in the duals. Zero gap means every element is a coloop in at least one matroid. Edmonds' partition certificate is $m(U)+r(E\setminus U)=h(E)$. Optimize on a common ground set. Minimizing over alternative routes may destroy sharpness.

Restrict first to $S\cup\operatorname{supp}(M)$ and then to the union $E^*$ of information components meeting $S$. Discarded components contribute equally to the two ranks and deletion preserves feasibility. This proves 13a including $\Delta(E^*)\le\Delta(E)$. Set $k=r(E^*)-r(S)$ and project modulo the target span by $\pi$. For $W$ a subspace of the quotient, let $E(W)=\{e\in E^*:\pi(e)\in W\}$. Then

$$
d_R(S)=r(S)+\min_{W\le\mathbb F_\ell^k}[\dim W-h(E(W))].
$$

A common maximizer supported on $E(W)$ projects into $W$, proving the upper inequality. Replace an optimal capture by an information basis and choose its projected span. Its dimension is $r(S\cup I)-r(S)$ and the basis remains capture independent. This gives the reverse inequality. In fact the same proof works for any finite matroid $R$ by enumerating flats of $(R|E^*)/S$ with their contraction ranks, pulling each flat back and including $S$. This abstract version alone gives no field-parameter tractability. For represented rows enumerate reduced-echelon subspaces, at most $4(k+1)\ell^{\lfloor k^2/4\rfloor}$ by the Gaussian product formula. The denominator product is bounded below by $(1-1/2)(1-1/4)(1-\sum_{i\ge3}2^{-i})>1/4$. One intersection per subspace gives FPT in $(\ell,k)$ under efficient representations.

For $U_0=E^*\cap\operatorname{cl}_R(S)$,

$$
\max(0,r(S)-h(E^*),d_0(S)-\Delta(E^*))\le d_R(S)\le r(S)-h(U_0)\le d_0(S).
$$

Use rank monotonicity and T7 for the lower bounds and $W=0$ for the upper. A basis of a maximum matchable subset of $S$ has size at most $h(U_0)$, leaving at most $d_0(S)$ other rows to raise rank. For comparison, one uncapturable binary row $y$ and capturable syndrome columns with one slot group of capacity $w$ have zero residual iff $y$ is the sum of at most $w$ columns. This is binary syndrome decoding [24]. A matched set and elimination certify membership in NP. A finite-factor approximation preserving zero would decide this problem. No conclusion follows about positive-only instances.

**13d, sharp nonadaptive replacement.** Let $f(U)=H(X_U\mid P)$ for finite discrete variables, $f(\{e\})\le L$, $m$ the capture matroid rank. Captures are chosen as a fixed set independently of realized values, including the value of $P$. Define $g(A)=\max_{I\subseteq A,\ I\in\mathcal I(M)} f(I)$ and $d_H(S)=\min_I[f(S\cup I)-f(I)]$. Then

$$
0\le L(|S|-m(S))-d_H(S)\le
\underbrace{L(|E|-m(E))-f(E)+g(E)}_{\text{exact maximum, attained at }S=E}
\le \Delta_p.
$$

A maximum independent subset of $S$ leaves at most $L$ bits per remaining variable. For each feasible $I$, putting $A=S\cup I$ bounds the corresponding gap by $\Psi(A)=L(|A|-m(A))-f(A)+g(A)$. Adjoin $e$. If $m$ stays fixed, the additional $L$ covers the marginal of $f$ and $g$ cannot fall. If $m$ rises, $e$ extends a maximizer for $g(A)$, so diminishing returns gives $g(A+e)-g(A)\ge f(A+e)-f(A)$. Hence $\Psi$ is monotone. At $E$ the expression is exact by definition. For any split $U\subseteq E$, subadditivity gives $f(I)\le Lm(U)+f(E\setminus U)$. Minimizing yields $g(E)\le h_p(E)$, the manuscript's split minimum. This proves the original bound and the improvement. The proof works for any normalized monotone submodular $f$ with that marginal cap. Exact $g$ may be expensive. Independent fair bits indexed by elements of a coverage universe, with each credential revealing all bits of one set, give coverage cardinality as entropy, and a uniform capture matroid gives maximum coverage. Keep the split minimum as a separately computable relaxation with an exact value oracle [25].

For classical side information $Y$, $p_{\rm guess}(X|Y)=\sum_y\max_x P(x,y)$ and averaged conditional min-entropy is $-\log_2 p_{\rm guess}$. Ordinary Shannon entropy does not give that exponent. In the equal mixture of identical and independent fair triples with two captures, $g(E)=3-\tfrac34\log_2 3$, $f(E)=4-\tfrac58\log_2 5$ and $h_p(E)=2$. The exact maximum gap is about 0.26248 bits versus the relaxed 0.45121 bits. No quantum-memory or adaptive nonlinear assertion follows.

### III.3. Placement, service, prices and irreversible renewal

**T3–T5.** Let $G$ be maximum permanent coverage. A single maximizing persistent set works at all stages under version-invariant incidence. At each visit, capture previously unknown lanes of that effective version outside the set until capacity or lanes run out. Induction gives simultaneous counts $\min(n,G+L(t))$, where $L(t)$ sums all loads on that version to date. For peak $P$ and attainable separate omissions $A$, feasibility is $G+P<q\le n-A$. Under unit loads and $D$ freely assignable versions let $r=\max(0,q-G-1)$. At least $(N-Dr)_+$ positions are exposed, all after the first $r$. Assign one version to the first $r$ and those cheapest exposed positions, then distribute the remainder in groups of at most $r$. This attains the lower bound, with all exposed for $r=0$ and none for $N\le r$. Publicly derivable successors are not new versions.

For irreversible global resets the last start must exceed the latest dangerous suffix start $s_t$ because earlier starts are dangerous too. This is equivalent to stabbing each $[s_t+1,t]$. An empty interval precludes safety. The right endpoints of successive unhit intervals give an optimum for unit cost since those forcing intervals are disjoint. For weighted boundaries allow an edge between starts exactly when no interval lies strictly in the gap, charge the destination and use free sentinels 0 and $N$. Every missed interval would lie in such a gap. A shortest path therefore solves the fixed-plan problem. With exogenous public signals, discard currently unsafe actions across the entire belief set, minimize current cost plus maximum continuation over child beliefs, and maximize over initial signals. Induction on the prefix tree justifies this recursion. Action-dependent observations require a different update.

**Prop. A, 13e and the site issue.** Let $H$ be maximum union of persistent and outage footprints over admissible pairs. The four integer upper bounds on $q$ are respectively $n-A,n-H,n-H-P,n-H-P$. The first three require $q>G+P$, the last $2q>n+G+P$. Peak mobile capacity can be spent outside an attaining union up to saturation. Different worst histories suffice for separate universal tests. Substituting the largest allowed $q$ gives strict feasibility inequalities with left sides $G+P+A,G+H+P,G+H+2P,G+2H+3P$, each less than $n$. These use nominal same-stage quorums of the full universe.

For nonempty compromise and unavailability families $\mathcal F,\mathcal U$ and upward-closed accepted sets, availability forces acceptance of every $V\setminus U$. Their upward closure is the least available policy. Its safety is exactly $F\cup U\ne V$ for all pairs. Its honest intersection is exactly $F\cup U_1\cup U_2\ne V$ for all triples, including $U_1=U_2$. Larger policies cannot repair failures. With a common family the latter is the familiar three-set non-cover condition. These tests compare all combinations by definition. A reachable-pairs-only property needs its own quantifiers.

For sites $(4,1,1,1)$ with one compromised site and one more unavailable, require two sites and **zero** extra mobile captures. With $(100,1,1,1,1,1)$, requiring merely one lane from each of four represented sites does **not** ensure honest lane intersection. Two quorums may use different members of the large site and share only a compromised singleton. Repair by requiring four **complete** sites (or one fixed representative per site with whole-site outages only). Each pair then shares at least two complete sites, and four complete sites remain available. This preserves the separation from symmetric lane thresholds at $P=0$ without relying on site identity as a vote.

**L8a, T8, Props. B and E.** For last installation $s_i(t)$ and nested windows ending at $t$, Hall deficiency for a nonempty subset is maximized, at its earliest installation, by including every row installed at least that late. Include the empty subset. With $C(j,t)=\sum_{u=j}^t c_u$ this gives

$$
m_t=\min_{0\le j\le t+1}(\#\{i:s_i(t)<j\}+C(j,t)).
$$

If $m_t\le k-1<n$, the empty-suffix term $n$ cannot witness it. Some $j\le t$ thus has $C(j,t)<k$ and at least $n-k+1+C(j,t)$ distinct installations since $j$. For $j>0$ they cost at least the corresponding cheapest prefix of sorted lane prices. Recurse on $[0,j-1]$ to charge disjoint segments. Conversely renew that cheapest prefix at each paid segment start. Loads on any partial segment are no larger than its total, so the same cutoff witnesses safety throughout. The segment starting at zero is free. This proves the partition DP, infeasibility for $k\le0$ or no partition, and $O(N^2+n\log n)$ arithmetic with prefix sums and backpointers. For positive unit rate and price, $r=k-1>0$, $L=(N-r)_+$, the optimum $L+(n-r)\lceil L/r\rceil$ follows by maximizing the free prefix and filling subsequent length-$r$ segments.

Permanent, then outage lanes can be chosen outside a maximizing mobile matching up to saturation. Thus $k=q-b$ for safety, $k_B=\min(q-b,n-q-b-a+1)$ for active service, and $k_Q=\min(2q-n-b,n-q-b-a+1)$ with nominal intersection. In the last regime $k_Q\ge\gamma$ iff an integer $q$ lies between $(n+b+\gamma)/2$ and $n-b-a-\gamma+1$. Existence is equivalent to $n\ge3b+2a+3\gamma-2$. Set $\gamma=c_{\max}+1$ for feasibility. For unit loads with $N\ge k$ and a paid renewal, $k=2$ forces all lanes, while $k\ge3$ permits single-step segments avoiding one arbitrarily expensive lane. With positive other prices this is an unbounded ratio for the stated price family. The same substitution yields $n\ge2b+a+5$ for $k_B\ge3$ and $n\ge3b+2a+7$ for $k_Q\ge3$.

### III.4. Homogeneous maintenance — the exact state and selection theorem

**Model M.** Time is integer. Positive $n,d$, $1\le q\le n$, nonnegative $a,b$, one mobile slot each step, freely selectable persistent and outage lanes, no label-dependent restrictions. A lane started at $t$ is offline at $t,\ldots,t+d-1$ and returns before choice $t+d$ with a fresh nonreturning credential. During that interval its predecessor is either revoked immediately or valid and capturable throughout. Only online lanes can start. Initial clean state has no pipeline and all installations at 0. A pre-warmed state requires a specified, consistent prior history including past capture opportunities. Use

$$
R_3=q-b-1,\qquad R_4=2q-n-b-1,\qquad S=n-q-b-a,\qquad
W_t=\sum_{i=t-d+1}^t w_i,
$$

with negative-index starts zero at clean startup. $w_t$ counts starts, $W_t$ counts all offline including new starts. Use the selected $R$. The feasible stage conditions are

$$
W_t+m_{\rm out}(t)\le S,\qquad
\begin{cases}
m_{\rm out}(t)\le R &\text{immediate revocation},\\
m_{\rm all}(t)\le R &\text{overlap}.
\end{cases}
$$

Here out excludes **all** offline lanes. The maxima are obtained by a mobile matching and then freely adding distinct permanent and outage lanes outside the relevant occupied sets. Under immediate revocation the valid count caps the compromised count, but availability implies at least $q$ valid lanes, and $2q-n\le q$. Thus saturation cannot rescue a failed safety test. Regime 4 still tests nominal pairs, not pairs restricted to the remaining online universe. Availability gives $S<n$ and at least one outside lane, so $m_{\rm out}\ge1$.

**M1. Age formula and cap.** If age is $L=t-s+1$, let $D_A(j)=\#\{i\in A:L_i>j\}$. Nested windows give

$$
m(A)=\min_{j\ge0}(j+D_A(j)).
$$

This is L8a indexed by suffix length. Equivalently if $s_k=\#\{L_i\ge k\}$, use $k-1+s_k$ for $k\ge1$. For a threshold $B\ge0$ only $j\le B$ matters. Clipping at $K=1+\max(0,R,S)$ preserves every stage test, including $B=S-W_t$ after rejecting negative residuals. Clipping preserves order and commutes with increment followed by clipping. It preserves threshold truth, not arbitrary large exact ranks. For varying bounds use one cap above **all future** queried thresholds or retain exact ages.

**M2. Completeness for prescribed batch sizes.** For every feasible finite or infinite sequence of starts by count, there is an oldest-online-first realization from the same clean start. This holds for both semantics, arbitrary positive homogeneous duration and both regimes. It does not require fixed future thresholds for the uncapped comparison.

*Proof by circular order.* Keep lanes in a fixed circle. Take the next $w_t$ in sequence, moving the cursor past them. Because $W_t\le n$, the new block cannot intersect the preceding $d-1$ blocks, whose lanes are the currently unavailable ones. The initial order may break ties arbitrarily. Later, earlier starts complete earlier, so this is an oldest-online-first order with consistent ties. For a suffix of $j\le t$ installation times define

$$
B_t(j)=\sum_{i=t-d-j+1}^{t-d}w_i.
$$

These starts are precisely the completion opportunities in that suffix. The most recent consecutive $B_t(j)$ visits in the circular sequence cover $\min(n,B_t(j))$ distinct lanes with installations in that suffix. Excluding the next $W_t$ in maintenance leaves exactly $\min(n-W_t,B_t(j))$ such outside lanes, since the two blocks are consecutive. No schedule with those counts can cover more distinct lanes in either set. Consequently

$$
D_{\rm all}(j)=[n-B_t(j)]_+,\qquad
D_{\rm out}(j)=[n-W_t-B_t(j)]_+
$$

are simultaneous minima, with the first used only for overlap. At $j\ge t+1$ initialization is included and both tails vanish. M1 proves every stage inequality. Equal ages may be permuted without changing the multisets. The proof constructs one schedule for the whole word, not different choices for different cutoffs. ∎

*Exchange for specified initial ages and pipeline.* If an online younger lane $y$ is selected while older $x$ is left, select $x$ instead and swap their future lane names in all decisions. Until the first batch returns, the substituted online credential is younger whenever still outside. If the other lane enters maintenance earlier than that return, both are then offline. Under overlap the two old credentials have the same combined multiset until the first return, including that second entry. At the first return the fresh lane corresponds exactly to its counterpart, and the remaining old credential, if present, is younger. Subsequent corresponding resets install equal ages. Other lanes and offline counts agree. Thus no outside or all-lane threshold worsens. Repeat within a batch and fix successive times, taking the prefixwise limit for an infinite word. This argument requires that future decisions and costs be invariant under such renaming and that the two initial credentials' age windows be nested. It does not require younger ages in the newly offline slot.

**M3. State, pruning, and termination.** Store the sorted online ages before choice plus $d-1$ slots indexed by remaining downtime $1,\ldots,d-1$. Store counts for revoked slots and sorted old ages for overlap slots. Enforce total population $n$. Remove the first $w$ descending online ages. Test the stage as above, increment retained ages with clipping, return slot 1 at age one, shift later slots, append the selected incremented ages or count. At $d=1$ return the selected lanes at age one immediately for the next decision. Labels carry no further information under M. Pooling slots with different return times loses the number available next step. Pooling old ages across slots can lose which old credentials retire first.

At equal slot counts, compare sorted online ages and, for overlap, each corresponding slot componentwise. A younger state allows every width of the older state by M1. For the **same width** the prefix and suffix of a younger list are each no older than their corresponding pieces, and shift, clip, return and sort preserve the order. This is a forward simulation of the canonical transitions, distinct from the false comparison between two selections from one state. At fixed state increasing width by one deletes at most one matching edge from a maximum matching, so $W_t+m_{\rm out}$ cannot decrease. A break on failed availability is sound. Failure of revocation safety at a small width requires continuing the scan.

Induct on depth. Every feasible path has a canonical path by M2. At each layer a retained representative can follow the next width with a no-older successor. Deleting dominated successors preserves such representatives by transitivity. An actually empty complete layer excludes survival to that depth. Conversely an executed nonempty word from an ancestor to a no-older successor of the same shape can be repeated indefinitely by simulation. The direction is **end no older than start**. A width cycle can rotate physical labels. Exact equality of labels is unnecessary.

There are finitely many capped states, say $F$. A path of $F$ transitions repeats a state. With a real ancestor chain for each retained state, an unrestricted search therefore detects a loop or empties a layer by that depth. Equivalently use reachable cyclic strongly connected components on the exact graph. The argument requires stationary transitions, or a finite phase included in the state. A budget stop, missing parent, failed independent replay, memory error, or unclosed finite simulation is **unknown**. A negative bound proved analytically is a separate reason from frontier exhaustion.

**M4. Unit duration and maximal width.** At $d=1$ use $s_k=\#\{L_i\ge k\}$. The successor is $s'_1=n$ and $s'_{k+1}=(s_k-w)_+$ for $k\ge1$. If $s\le z$, every legal width at $z$ is legal at $s$, and the maximal legal width at $s$ is at least that width. Its successor is no older. Starting with the same ages, induction against any surviving competitor establishes existence at each stage even for exogenous time-varying bounds. It also proves staleness dominance. It says nothing about minimum expenditure.

For a stationary infinite schedule let $W$ be the largest width occurring infinitely often. Eventually widths are at most $W$, and $1\le W\le S-1$ since otherwise service eventually fails. At a late occurrence of $W$, if $m(A)\le r<|A|$, M1 gives $1\le j\le r$ with $Wj\ge |A|-r+j$, hence $Wr\ge |A|$. Apply to all lanes for overlap safety and to outside lanes for service and revocation. This yields the exact 13f tests

$$
W\min(R,S-W+1)\ge n\quad\text{(overlap)},\qquad
W[1+\min(R,S-W)]\ge n\quad\text{(revocation)}.
$$

Conversely take $p$ equal to the corresponding factor multiplying $W$. Partition into $p$ cyclic groups of size at most $W$. Outside ages are at most $p-1$ and valid overlap ages at most $p$, also at startup. These bounds prove sufficiency. Eliminating $q$ gives $W+2p\le n-2b-a+\epsilon$ in Regime 3 and $2W+3p\le n-3b-2a+1+\epsilon$ in Regime 4, where $\epsilon=1$ for revocation and zero for overlap. Positive right sides squared must be at least $8n$ or $24n$ respectively by AM–GM. Rounding still matters.

### III.5. General maintenance bounds

**M5. Clean-start thresholds.** For enough decisions to include $d-1$, revocation requires $R\ge d$ when $S<n$. For infinite clean-start overlap with $R<n,S<n$, necessarily $R\ge2d$. In the second statement it suffices to test through $t=R$ if $R<2d$.

*Proof.* At $t=d-1$ there are no returns yet. All outside lanes have age $d$, hence rank $\min(n-W_{d-1},d)$. Saturation would give availability cost $n>S$. Thus $W_{d-1}\le S-d$ and revocation needs $R\ge d$. Overlap also needs $R\ge d$ since $R<n$ and the all-lane rank before returns is $\min(n,d)$ (or use stage $R$ when $R<d$).

Suppose $d\le R<2d$. Put $T=R-d+1\in[1,d]$, $h=n-S>0$ and $w[i,j)=\sum_{i\le u<j}w_u$. At $t=R$, only starts in $[0,T)$ have returned. A Hall witness of length $j\le R$ for all lanes requires at least $n-R+j$ completed installations in that suffix. If $j\ge T$, this exceeds $S-d$, an impossibility. Thus for some $v=T-j\ge1$,

$$
w[v,T)\ge n-(d-1+v).
$$

Take the smallest such $v$. At time $d+v-1\le R$ all starts in $[v,T)$ are offline. Service gives outside rank at most $S-w[v,T)\le d+v-1-h$. A witnessing suffix of length $l$ thus excludes initialization and must contain at least $h+l$ outside installations, all from $[\max(0,v-l),v)$. If $l\ge v$, adding the two disjoint counts gives $w[0,T)\ge n-d+1+h>S-d$. Otherwise $w[v-l,T)\ge n-(d-1+v-l)+h$, contradicting minimality because $l\ge1$. ∎

The proof is deliberately by contradiction. The candidate 15A premise bounding starts through $R-d$ by the offline count at $u+d$ need only be derived in the branch $R<2d$. For larger $R$ the interval can include future starts.

**M6. Centered cumulative starts.** Assume an infinite schedule in M, with $S<n$ and $0\le R<n$. This argument applies also to a consistent pre-warmed schedule. There is a periodic feasible tail in the finite canonical system by M1–M3. It need not be the original tail. Let $\lambda$ be the mean starts per step of such a period and $h=n-S$. Then $\lambda>1$ and for some integer $1\le l\le R$,

$$
h\le(\lambda-1)l,\qquad d\lambda+l\le S,\qquad
n\le \begin{cases}(d+R)\lambda&\text{revocation},\\ R\lambda&\text{overlap}.\end{cases} \tag{16.1}
$$

In particular the proposed relaxation holds, even with an integer maximum,

$$
n\le\max_{r\in\mathbb Z,\ 1\le r\le R}\left(1+\frac rd\right)(S-r)
\le\max_{r\in\mathbb R,\ 1\le r\le R}\left(1+\frac rd\right)(S-r). \tag{16.2}
$$

*Proof.* In a sufficiently late repetition, choose an index $u$ minimizing the periodic centered cumulative sum $F(u)=\sum_{i\le u}(w_i-\lambda)$, with arbitrary fixed origin in the periodic tail. Telescoping gives at most $\lambda j$ starts in every preceding length-$j$ block **ending at** $u$, and at least $\lambda j$ in every following length-$j$ block **starting at** $u+1$. Only bounded block lengths are needed. For $t=u+d$, $W_t\ge d\lambda$. Take an outside Hall witness $l$ for $m_{\rm out}\le\min(R,S-W_t)$, valid also under overlap by restriction. The witness cannot have length zero because $S<n$. At least

$$
(n-W_t)-(S-W_t)+l=h+l
$$

outside credentials must have installed in those $l$ steps. Their starts end at $u$, so $h+l\le\lambda l$. Also $l\le S-W_t$. This proves the first two inequalities and $\lambda>1$. They imply $n=S+h\le S+(\lambda-1)l\le(1+l/d)(S-l)$.

For overlap use all-lane safety at $u+d$. Its witness $j\le R$ needs $n-R+j\le\lambda j$, whence $n\le R\lambda$. For revocation instead use outside safety **at $u$**. Its starts in the last $d$ steps and the starts in the preceding $j$ steps form one length-$(d+j)$ block ending at $u$. Thus $n-R+j\le(d+j)\lambda$ and $n\le(d+R)\lambda$. All witnesses exclude initialization because $u$ is late. This proof uses actual distinct-installation counts bounded above by starts, so repeated renewals do not create fictitious capacity. ∎

For the periodic real-valued LP in 15B the same first argument works directly. At $t=u+d$ use its chosen $k\le r$, $W_t\le S-r$ and total starts over $d+k$ at least $n-r+k$. The preceding $k$ contribute at least $h+k$. No integrality of widths or bounded period is needed for this LP statement. The proof for nonperiodic physical schedules uses finite-state recurrence, not a limit over those LPs.

**Useful consequence.** Write $p=n/\lambda$ and $x=p-d$. From $h\le(\lambda-1)(S-d\lambda)$ one gets $n\le\lambda(S+d-d\lambda)$ and hence $p\le S+d-d\lambda$. Also $d\lambda<S<n$, so $x>0$. Therefore

$$
S\ge x+\frac{dn}{d+x},\qquad
x\le R\ \text{(revocation)},\qquad d+x\le R\ \text{(overlap)}. \tag{16.3}
$$

Here $x$ is real, not a presumed cycle length. Equation (16.2) is only necessary. Substituting $R$ for its maximizing argument is invalid.

### III.6. Exact clean-start committee minima

**M7. Regime 3.** For every integer $d\ge1$, unit rate and $a=b=1$, the following pairs minimize $n$ over all thresholds and all infinite clean-start schedules.

| Semantics | $(n,q)$ | $R$ | $S$ | Repeated block of $d$ start counts |
|---|---|---|---|---|
| Immediate revocation | $(4d+8,d+2)$ | $d$ | $3d+4$ | $(2d+4,0,\ldots,0)$ |
| Overlap | $(6d+8,2d+2)$ | $2d$ | $4d+4$ | $(3d+4,0,\ldots,0)$ |

*Construction.* Split the lanes into equal halves. Alternate the halves every $d$ steps. Exactly half are offline, each outside age is at most $d$, and all overlap ages are at most $2d$, including startup. This proves the stage bounds. The 15B overlap block $(2d+5,1,\ldots,1)$ also works. Every $d$ consecutive widths in its periodic extension sum to $n/2$, so the circular order covers all lanes in any $2d$ consecutive steps of starts. For $t\ge 2d-1$ this bounds outside ages by $d$ and for $t\ge 3d-1$ all ages by $2d$. For the intervening **clean-start** stages this coverage argument alone would be insufficient. In fact the distributed block needs a separate startup check, given just below.

*Startup of the distributed block.* For $d\le t\le2d-2$ let $j=t-d+1$. The first $j$ completions supply $2d+4+j$ distinct installations. The outside set has $3d+4$ lanes, so the Hall term is $(d-j)+j=d$. For $2d\le t\le3d-2$ use $j=t-d+1$ recent installation times. The first $j$ completions cover $(3d+4)+(2d+4)+(j-d)$ lanes, giving $n-[4d+8+j]+j=2d$. Earlier stages have the respective age bounds by initialization. This verifies the actual source family. The simpler alternating-halves witness avoids this extra argument.

*Lower bound.* Here $S=n-R-4$. By (16.3),

$$
n\ge\frac{(d+x)(R+4+x)}{x}. \tag{16.4}
$$

For revocation $R\ge\max(d,x)$. For $0<x\le d$ the resulting lower function is $2d+4+x+d(d+4)/x$, decreasing up to $d$, where it equals $4d+8$. For $x\ge d$ it is $2d+4+2x+4d/x$, nondecreasing there for $d\ge2$. At $d=1$ its unconstrained minimum $6+4\sqrt2>11$ suffices by integrality.

For overlap $R\ge\max(2d,d+x)$. Up to $d$ the bound is $3d+4+x+d(2d+4)/x$, decreasing to $6d+8$. Above $d$ it is $3d+4+2x+d(d+4)/x$, nondecreasing there for $d\ge4$. For $d=1,2,3$ the unrestricted minima $3d+4+2\sqrt{2d(d+4)}$ exceed $13,19,25$ respectively. Rounding proves the result. ∎

**M8. Regime 4.** Under the same assumptions $S=(n-R-6)/2$. Equation (16.3) implies $x>d$ and

$$
n\ge\frac{(d+x)(R+6+2x)}{x-d}.
$$

Substitute $R\ge x$ or $R\ge d+x$, expand at $y=x-d>0$ and minimize $3y+c/y$. The respective necessary bounds are

$$
n\ge9d+6+2\sqrt{18d(d+2)},\qquad
n\ge10d+6+2\sqrt{6d(4d+6)}. \tag{16.5}
$$

| $d$ | Semantics | Rounded bound | Exact $(n,q)$ | $R,S$ | Prefix then repeating block |
|---|---|---:|---|---|---|
| 1 | Revocation | 30 | $(30,18)$ | $4,10$ | empty then $(6)$ |
| 1 | Overlap | 32 | $(32,19)$ | $4,11$ | empty then $(8)$ |
| 2 | Revocation | 48 | $(48,28)$ | $6,18$ | $(9,7,8,6)$ then $(7,5)$ |
| 2 | Overlap | 52 | $(52,31)$ | $8,19$ | $(10,7,9,6)$ then $(8,5)$ |
| 3 | Revocation | 66 | $(67,39)$ | $9,26$ | $(11,6,6,9,6,5)$ then $(8,5,4)$ |
| 3 | Overlap | 72 | $(72,43)$ | $12,27$ | $(12,6,6,10,6,5)$ then $(9,5,4)$ |

*Verification of witnesses.* The first two follow from M4. For the last four use M2, put $p=4d$, and inspect the first $3d$ rolling offline totals. They are respectively

- $9,16,15,14,13,12$,
- $10,17,16,15,14,13$,
- $11,17,23,21,21,20,19,18,17$,
- $12,18,24,22,22,21,20,19,18$.

They satisfy $W_t+\min(t+1,3d)\le S$ and then stay at the last value. The first $3d+1$ widths sum to $49,53,68,72$ respectively, at least $n$. Thereafter every later prefix still covers $n$ starts and every full $4d$-block covers at least $n$, since early widths dominate the aligned repeating widths and four repeated blocks sum to $48,52,68,72$. Thus from $t=3d$ every outside installation is among the last $3d$ steps by M2. For overlap from $t=4d$ all installations are among the last $4d$ steps by the same argument applied to completions ending at $t-d$. Before those times initialization gives the required age bounds. This is a direct infinite proof. Targeted replay of these four prefix/period pairs with the existing Kuhn checker closed at steps 14, 14, 21 and 24 respectively.

*Excluding 66 in three-step revocation.* At $n=66$, $R=2q-68$ is even. If $R\le6$, $x\le6$ and the bound with $R=x$ decreases up to $x=6$, where it is 72. If $R\ge10$, for $3<x\le10$ use $R=10$. The resulting expression $2y+34+132/y$ decreases through $y=7$ and there equals $468/7>66$. For $x\ge10$ the bound with $R=x$ increases from that same value. Only $R=8,q=38,S=26$ remains. At time 2 at most 23 starts have occurred. At time 5 the next three starts total at most 25 by service, leaving at least 18 untouched initial lanes. Their age six forces outside rank six, so that second block totals at most 20. At time 8 any outside Hall witness has length $1\le l\le8$ and requires $40+l$ installations from steps 0 through 5. At most 43 exist, hence $l\le3$. But the last three of those steps supplied at most 20. Contradiction. This closes the one-lane rounding gap. ∎

**Startup is not a steady-state test.** For $n=30,d=2,R=3,S=15$ revocation, five groups of six on a pre-existing rotation give 12 offline and outside ages $1,2,3$ in groups of six. From clean start the first two widths sum to at most 13. At $t=3$ a witness of length at most three needs at least $15+l$ recent completions, impossible. Three decisions are possible by waiting, so extinction occurs at depth four. Even M5 is startup-specific. With $n=6,d=2,S=5$ and three rotating groups of two, a warmed system has $W=4,m_{\rm out}=1,m_{\rm all}=3$, permitting $R=1$ revocation or $R=3$ overlap as abstract thresholds. These last numbers illustrate the separate threshold model, not a claim of realizability by $a=b=1$. For $d\ge4$ (16.5) alone is not an exact Regime 4 synthesis theorem.

### III.7. Theorem 13g — exact minimax value on reachable histories

Use $N$ decisions indexed $0,\ldots,N-1$, $k\ge2$ and nonnegative integer budgets. A deterministic policy chooses a reset from the preceding signals, never at zero. A reset clears only the current epoch count. Next $x_t\in\{0,1\}$ is added, breach is tested immediately, then $y_t\in\{0,1\}$ is observed. Require $\sum x_t\le A$, $\sum x_t(1-y_t)\le\mu$, $\sum(1-x_t)y_t\le\phi$. Minimize, over policies safe on every admissible play, the maximum number of paid resets **on such plays**. A reset after the final signal has no value and is not counted.

For $N\ge1$ put $C=\lfloor(N-1)/(k-1)\rfloor$. The value is

$$
\operatorname{OPT}=
\begin{cases}
0 & A<k,\\
C & A\ge k,\ \mu\ge k-1,\\
\min(C,J) & A\ge k,\ 0\le\mu\le k-2,
\end{cases}
\quad
r=k-1-\mu,\quad J=1+\left\lfloor\frac{A+\phi-k}{r}\right\rfloor
$$

where $r,J$ are used only on the third branch.

*Upper bound.* Never reset when $A<k$. Static resets at positive multiples of $k-1$ below $N$ cost $C$ and limit every epoch to at most $k-1$ decisions. In the third branch, let $P$ count alerts in completed epochs and $Z$ alerts in the current epoch. Before each noninitial decision reset iff $Z\ge r$ and $P\le A+\phi-k$. On reset set $(P,Z)\gets(P+Z,0)$, then process the current signal. If a first breach could occur without a reset now, earlier epochs used at most $A-k$ captures, hence $P\le A-k+\phi$. Within this epoch at least $k-1-\mu$ alerts already occurred. A reset was therefore required before this capture. Each reset consumes at least $r$ new alerts and the $j$th requires $(j-1)r\le A+\phi-k$. At most $J$ are paid. Choose the cheaper policy in advance.

*Lower bound for the third branch.* Set $T=\min(C,J)$. Zero is immediate. Otherwise $T(k-1)\le N-1$. Begin at decision 0. In each round generate the first $r$ signals as ones followed by zeros, stopping at the **first** scheduled reset before the next decision, or after $k-1$ signals if no reset is scheduled. A reset decision starts the next round, so its capture belongs to the new epoch. This rule handles every premature reset. At the start of round $j+1$, $j<T$, elapsed decisions are at most $j(k-1)$, and the previous signal prefix has $M\le jr\le (J-1)r\le A+\phi-k$ alerts.

There is one consistent actual play. Assign the first $\phi$ alerts globally to false positives, all later alerts to detected captures, all zeros to idles. At any generated prefix there are at most $Tr\le A+\phi-k+r\le A+\phi-1$ alerts. Thus every prefix is reachable with no misses and at most $A$ captures. Earlier rounds have at most $r\le k-1$ captures each.

If no reset is scheduled even after the $k-1$st signal of a round, retain the actual earlier rounds. In this round instead make every one of its $r$ alerts a detected capture and every one of its $\mu$ zeros a missed capture. At the next decision make one detected capture. This decision exists because at most $T(k-1)\le N-1$ signals have been emitted. The observations **before** that decision coincide, hence all decisions coincide. False positives cost at most $\phi$, misses exactly $\mu$, and captures total $(M-\phi)_++k\le A$. Breach follows. This counterfactual need not agree on hidden actions within the current round. It is a second admissible play used to test universal safety.

A safe policy must therefore schedule every one of the $T$ resets on the actual play. After the last forcing signal execute an idle decision to charge the pending reset, then pad to length $N$ by true negatives. The play is reachable and costs at least $T$. This proves equality. ∎

*Edges.* With $\mu\ge k-1$ use the all-idle, all-zero play. A reset-free block of $k$ decisions could instead contain $k-1$ misses and a final detected capture, contradicting safety when $A\ge k$. Thus at least $\lceil N/(k-1)\rceil-1=C$ resets are paid. For $A\ge N$ and $A\ge k$, the all-capture, all-detected play forces the same length bound, consistent with the formula. For $N<k$ the cost is zero. For $k=2,\mu=0$, $r=1$ and $J=A+\phi-1$ when $A\ge2$. At $N=0$ define zero separately. At $k=1$, any positive available capture budget and nonempty horizon make safety impossible. A charged reset at time zero or after the horizon is outside this model.

The exact crossover is $C\ge J\iff N\ge(k-1)J+1$. Equality to the static cost holds for $C\le J$, equivalently $N\le(k-1)(J+1)$, and strict savings start at $(k-1)(J+1)+1$. Do not confuse the two boundaries. Resetting forever on every $r$th alert without the prior test can overpay. For $k=A=4,\mu=1,\phi=0,N=5$, four detected captures force that rule to pay twice although $J=1$.

**Formal consequence.** In reverse chronological Boolean lists an observation list $h$ has *some* admissible realization iff $\operatorname{countTrue}(h)\le A+\phi$, ignoring the breach test as in `Reachable`. Necessity counts detections and false alarms. Sufficiency is the false-positives-first construction above, independent of the policy because resets do not affect global budgets. For a safe policy all its prefixes are safe. This lemma or the direct induction in VI.06 closes the formal gap. In particular, an existence claim about an arbitrary costly observation string cannot simply be relabeled as this result.

### III.8. Complexity and architectural synthesis

**Conventions.** Lanes have fresh nonreturning credentials, arbitrary simultaneous instantaneous renewal before the current slot, free initialization, fixed nonnegative additive prices, and no service constraint. Domains partition the lanes unless 13h is invoked. Time steps and domain records are explicitly listed. Arithmetic data are binary integers, or nonnegative rationals with polynomial bit encodings for costs. Distinguish an explicit list of $n$ lanes from a compact domain record with binary size and multiplicity-price pairs. Assume $0\le b<m$, $1\le q\le n$. The principal open regime has $1\le b\le m-2$. A compromised superset can only increase possible control, so testing size exactly $b$ suffices.

For $B$ of size $b$, let $D_B=\sum_{i\in B}s_i$ and $z_i(j,t)$ count current lanes in domain $i$ installed at or after $j$. By L8a, including saturation,

$$
V_B(t)=\min\left(n,\min_{0\le j\le t}\left[n-\sum_{i\notin B}z_i(j,t)+C(j,t)\right]\right). \tag{16.6}
$$

Safety is $\forall t\,\forall B\,\exists j$ with $\sum_{i\notin B}z_i(j,t)\ge n-q+1+C(j,t)$. Synchronization here means a **common Hall boundary**, $\forall t\,\exists j\,\forall B$. Physically issuing several renewals at one time does not impose the latter quantifiers.

**T13h, overlapping incidence.** For a simple graph with at least three vertices and an edge, take one lane per vertex plus a lane $u$. Each edge root controls the complement of its endpoints and $u$. Set $q=n,b=1,N=3$, unit loads and costs. The empty persistent set is safe since $n\ge4$, and times 0,1 are safe for each root. At time 2 a root's three outside lanes must have either three renewals on distinct lanes since time 1 or two at time 2, by (16.6) on that complement. The union $X$ of paid lanes therefore meets each triple in at least two. A cover plus $u$ renewed at 2 suffices. Conversely if $u\in X$, remove it to obtain a cover. Otherwise both endpoints of every edge belong to $X$ and deleting one endpoint leaves a cover. Optimum is $\operatorname{VC}(G)+1$. A schedule and scans over single roots are polynomial certificates. This proves NP-completeness with threshold $K+1$ from vertex cover threshold $K$. The result concerns overlapping incidence only.

**T13i, common boundary.** For required outside count $K$, truncate any feasible vector of domain renewal counts at its $(b+1)$st largest count $\tau$. The remaining sum is at least $K+b\tau$ since the bottom $m-b$ sum to at least $K$. Trim to equality. Conversely a selection of that size under cap $\tau$ loses at most $b\tau$. Pool the cheapest $\min(s_i,\tau)$ per domain and take the cheapest $K+b\tau$, minimizing over feasible caps. With explicit lanes, precompute the table for $K\le n$ by sorting pools and cumulative costs in $O(n^2\log n)$ operations. Recursive disjoint segment charging as in T8 gives $O(N^2)$ further operations. For $b=m-1$ the unrestricted outside problems decouple with local $k_i=s_i-(n-q)$. For two domains of size three, prices $(1,1,100),(10,10,10)$, five unit decisions and $q=6$, the free prefix is two. Domain optima are $3\cdot2=6$ and $30+20=50$. Common singletons cost $3(2+20)=66$ and any two-step paid block costs at least 132. At $q=4$ even initialization fails.

The manuscript's horizon-dependent example also survives with a quantitative price condition. Take two domains of size $L>r\ge2$, $b=1,q=L+r+1,N=2r$ and unit loads. The first has $L-r+1$ free lanes and $r-1$ lanes each priced above $r(L-r+1)$, the second has unit prices. The free prefix is at most $r$. In each isolated domain a paid length $u$ requires $L-r+u$ lanes. Domain one uses free singletons, domain two optimally pays $L$ once by the unit corollary. A common partition cannot profitably buy an expensive lane and therefore uses at least $r$ paid singletons costing $r(L-r+1)$ in total, attained after a full free prefix. The ratio approaches $r$ with $L$ for each fixed $r$. This two-domain limit and A4 have different quantifiers.

**T13j.** For $r=q-G-1\ge0$ and strictly positive weights, zero exposure means each of $D$ reusable versions receives total load at most $r$. Nonnegative loads make final totals sufficient. Two versions and total $2r$ give PARTITION. Variable $D$ and $3D$ items of total $Dr$ strictly between $r/4$ and $r/2$ force triples, giving strong NP-hardness via 3-PARTITION. A version assignment is a polynomial certificate. Encode $r$ directly or use compact $q=n=r+1,G=0$ for the binary two-bin claim. Explicit expansion of exponentially many lanes would not be a polynomial reduction. With bounded 3-PARTITION numbers expansion is polynomial. For each version store cumulative load capped at $r+1$. Charge the current weight iff the new component equals $r+1$, including a zero load on an already exposed version. Minimize per successor. T3 justifies simultaneous exposure. The $O(ND(r+2)^D)$ arithmetic bound is pseudo-polynomial for fixed $D$ and polynomial when $n$ is explicit and $r<n$.

**A1. Supplied-schedule verification is strongly coNP-complete.** The complement certificate is $t,B$. Evaluate every term of (16.6) in polynomial time. Reduce Independent Set to unsafety for equal domains. Use simple graphs with $m$ vertices, at least one edge and $2\le b\le m-2$. The restriction loses no hardness. For target at least two add two adjacent universal vertices, which cannot belong to such an independent set. Handle trivial invalid targets directly. Set $N=|E|+1$, enumerate edges $e_0,\ldots,e_{N-2}$, put $s_i=4N$, $h=m-b$, and choose

$$
c_0=4h+1,\quad c_1=\cdots=c_{N-2}=4h,\quad c_{N-1}=2,\qquad q=4mN-4h+3 .
$$

At the final step require $z_i(0,N-1)=4N$, $z_i(N,N-1)=0$ and for $1\le j<N$ set $z_i(j,N-1)=4(N-j)-\mathbf1_{i\in e_{j-1}}$. Assign disjoint lane groups of size $z_i(j,N-1)-z_i(j+1,N-1)$ to last installation $j$, leaving group zero unchanged. Differences are nonnegative, interior ones are 3–5 and the final one 3 or 4. They telescope to the domain size. Every earlier query must use its own actual installation history. The assignment uses at most one paid renewal per lane. Its $j=0$ term is at most $D_B+\sum_{i<N-1}c_i=q-2$. At the final step that term is **exactly $q$**, correcting 15A §4.3. For $1\le j<N$ the term is

$$
4mN-4h+2+|e_{j-1}\setminus B|=q-1+|e_{j-1}\setminus B|.
$$

The extra saturation term is $n\ge q$. Thus the minimum reaches $q$ iff no edge is inside $B$. This proves equivalence, realizability, and strong hardness since every integer and the explicit schedule length are polynomial in the graph size. The reduction also preserves $b$, so **unsafety** is W[1]-hard parameterized by $b$ [28]. Enumerating $B$ gives XP, polynomial for each fixed $b$. An FPT verification algorithm would imply FPT = W[1]. This inference does not establish parameterized hardness of optimization.

**A2. Unequal domains, two decisions, zero cost.** With nonnegative prices and no downtime, renewing every free lane at time 1 weakly improves every cutoff. Hence existence at zero cost is just safety of that maximal free action. Membership in coNP follows from a violating $B,t$. In compact binary encoding it is coNP-complete.

Reduce equal-cardinality PARTITION on $2b$ nonnegative integers $a_i$ of total $2M$, $b\ge2$. This source is NP-hard by padding an ordinary even-total PARTITION list with the same number of zeros, then adding one to all entries if positivity is desired. Odd totals can be mapped to a fixed no-instance. Put $L=2M+1$, $s_i=2L+a_i$, $f_i=L-a_i$ free lanes and $s_i-f_i$ unit-price lanes. Choose

$$
c_0=bL+2M,\qquad c_1=M+1,\qquad q=3bL+4M+1.
$$

All counts are valid and $n-q=bL-2M-1\ge0$. Write $z=\sum_{i\in B}a_i$. At time 0 the unsaturated count is $3bL+2M+z\le q-1$. At time 1 the two cutoff counts before saturation are $q+z-M$ and $q+M-z$ because $\sum_{i\notin B} f_i=bL-2M+z$. Both reach $q$ iff $z=M$. Thus zero-cost feasibility is the complement of the source problem. This is a binary-multiplicity reduction with arbitrary loads, not a strong or explicit-lane hardness proof.

For explicit lanes compute attainable triples $(|B|,D_B,\sum_{i\in B} f_i)$ by include/skip DP over domains. Test each size-$b$ pair against both times, using total free lanes minus the last component. Time $O(m(b+1)(n+1)^2)$ and two-layer storage suffice. This is polynomial in an explicit lane list and pseudo-polynomial in compact sizes. More generally a supplied explicit schedule at fixed $N$ can be checked by accumulating the selected domains' vectors of cutoff counts at each $t$ in at most $(b+1)(n+1)^{t+1}$ states per layer. This reconciles A1 and A2.

**A3. Equal domains, two decisions.** With $s_i=s$, all $j=0$ terms have the same $D_B=bs$. Reject if $bs+c_0\ge q$, return zero if $bs+c_0+c_1<q$. Otherwise every $B$ needs cutoff 1 and $K=n-q+1+c_1$ renewals outside it. Reject if $K>(m-b)s$, else apply T13i directly. This proves equality of unrestricted and common-boundary optima here with $O(n^2\log n)$ arithmetic on explicit prices. The 15B DP equivalently guesses cap $x$, chooses $b$ distinguished domains at $x$, and fills remaining counts at most $x$ to sum at least $K$. The cap argument proves completeness including ties. Its loops use $O(m(b+1)(s+1)^2(K+1))$ operations, within $O(n^4)$ for the stated explicit nonempty regime. Its finite sentinel is incorrect for unrestricted prices.

**A4. Positive synchrony penalty.** Let $m=3,b=1,N=3,q=n=6$, loads $(1,1,1)$, domains $(2,1,3)$ and fixed prices $((1,1),(1),(M,M,M))$ with $M\ge1$. Until the last step cutoff zero works. At the last step only compromise of the three-lane domain fails cutoff zero. Cutoff 1 then requires three outside renewals and cutoff 2 requires two. Renew two cheap lanes outside the large domain at time 2. That proves both attainability and the lower bound of two. For a common boundary, cutoff 2 requires two outside every single domain, hence at least two cheap-or-other lanes outside the large domain and at least three lanes in all. Without any expensive lane, excluding the two-lane domain leaves at most one. Thus cost is at least $M+2$, attained by one lane per domain at time 2. Cutoff 1 is stricter. The ratio $(M+2)/2$ diverges exactly along $M\to\infty$ in this normalized family. With common cheap price $c>0$ and $M\ge c$ it is $1+M/(2c)$ and diverges iff $M/c\to\infty$. The earlier zero-price example has no finite multiplicative bound. Division by zero is undefined.

**Quantifiers.** An explicitly encoded polynomial-size plan can be guessed, followed by universal verification over $B,t$ and a deterministic cutoff scan, giving a $\Sigma_2^P$ upper bound on general budgeted existence. Zero-cost monotonicity is a special collapse. For explicit lanes, positive-budget synthesis at two unequal-size decisions is in NP by the fixed-horizon DP. No matching general synthesis hardness classification follows from A1.

## Part IV — Counterexamples, limitations and evidence audit

### IV.1. Counterexample register

Keep the original [15A catalog](../phase15a/COUNTEREXAMPLES.json), [15B catalog](../phase15b/COUNTEREXAMPLES.json) and both Phase 14 JSON payloads unchanged. Only call an example minimal relative to a stated order and a proof or exhaustive search. The following small witnesses isolate different failed implications.

| ID | Invalid inference | Witness and consequence |
|---|---|---|
| X01 | Oldest-first minimizes both components of the successor | With two online ages $(2,1)$, width 1, overlap $d=2$, removing the oldest gives online $(2)$, offline $(3)$ next step. Removing the younger gives $(3),(2)$. Incomparable. Two lanes, two age levels and one nonempty residual slot are minimal for this conflict. This is a state-order counterexample, not a failure of M2. |
| X02 | Capping at the decision threshold is enough | Two ages $(2,2)$ have rank 2. Capping at $B=1$ gives rank 1. With one lane no positive threshold separates the cases. Use $B+1$. |
| X03 | Maximal legal width works for longer downtime | $(n,q,d,a,b)=(16,4,2,1,1)$ revocation. Width 9 is legal at zero but $9+w+\min(7-w,2)\ge11>S=10$ next step. $(8,0)$ repeats. At $(20,5,3)$ width 11 passes a one-step lookahead but fails at the third decision. |
| X04 | Feasibility dominance minimizes cost | Unit prices, three decisions, $n=12,q=4,a=b=d=1$ revocation. $(5,4,4)$ costs 13, $(4,4,4)$ costs 12. At decision 2, a cutoff two needs 12 starts in the three decisions. A cutoff one would need 11 starts in the last two, impossible with width at most five. |
| X05 | Evaluate the necessary maximum only at $R$ | Abstract $d=2,n=8,R=3,S=6$, revocation $(4,0)$ repeated gives rank at most two. The endpoint expression is 7.5, whereas $r=2$ gives eight. |
| X06 | Warm implies clean, or a bounded halt proves infeasibility | See III.6 for the 30-lane separation. At $(67,39,3)$ in Regime 4 the reported search path closes at 26, so a 25-step timeout has no negative force. The different explicit witness in III.6 closes sooner. |
| X07 | The full observation tree is an adversarial play space | For $A=\phi=0$ only all-zero observations occur. A policy resetting after a one can pay on the full tree and never pay in play. Even on the main branch take $k=A=2,\phi=\mu=0,N=5$. Three consecutive ones are impossible. |
| X08 | Drop $\phi$ from the prior alert cap | $N=7,k=4,A=5,\mu=\phi=1$. Capture bits $011111$, signals $111110$ through the first six decisions. The mutant pays before decision 2, then refuses the needed next reset and breaches. The correct rule uses $A+\phi-k$. |
| X09 | Synchrony means only simultaneous actions | A4 renews both cheap lanes at one decision yet uses different Hall witnesses for different $B$. Zero-price variant $((0,0),(0),(M,M,M))$ has costs $0,M$ for $M>0$. |
| X10 | A finite sentinel cannot affect the optimizer | Three singleton domains, each priced $10^{18}$, $b=1,q=3,c_0=c_1=1$. Need two outside every one, so all three renew. Exact price $3\cdot10^{18}$. The 15B function returned `None` in this audit. |
| X11 | The final linear span ensures all deadlines | $z_1\oplus z_2$ due at 0 and $z_1$ at 1, observations $z_1$ only at 0 and $z_2$ only at 1. Terminal span succeeds while the first deadline fails. |
| X12 | Truncate circuits with a strict endpoint or intersect any time budgets | A loop at $B_m=0$ is already a size-one circuit. Caps one on $\{0,1\}$ and $\{1,2\}$ with singleton windows leave $\{1\}$ and $\{0,2\}$ feasible but augmentation fails. The strict truncation mutation reportedly failed 1,006 of 5,000 trials. |
| X13 | Any feedback and timing preserve D | In the archived late-capture example optimal success is $3/4$ versus 1 with the minimizing capture available first. For the five-world partial-mask example preserve weights and windows `[[0],[0],[],[]]` in a companion record. Interleaved mask, capture-first mask and binary results are $1,4/5,3/5$. The raw record omits the windows. |
| X14 | Shannon or marginal min-entropy solves adaptive MAP | Uniform on $\{000,001,010,100\}$ gives pair min-entropies 1 and 1, triple 2 and shared singleton $\log_2(4/3)>0$. Submodularity fails. A visible uniform selector of $m$ strings permits adaptive certainty versus $1/m+(1-1/m)2^{-L}$ for a fixed observed string. |
| X15 | Site-level intersection automatically supplies a lane | Large-site lanes $a\ne b$ and five singletons $c,d,e,f,g$. Quorums $\{a,c,d,e\}$ and $\{b,c,f,g\}$ share just $c$. Compromise its site. Use the corrected policy in III.3. |
| X16 | Singleton costs add or maximizing histories can be combined | Two required tokens, two separate suppliers, one shared slot. Singleton costs zero, joint cost one. Repeated discrepancies on the same root cost one. With weights 5 and 6, budget zero yields 6, not 11. |
| X17 | Extra labels, authentication or a passing overlay prove independence | Returned sequence $(0,1,0,2)$ with $G=1,q=3$ and unit captures reuses authority. A common build root can collapse all lanes. A separate accepted route can remain enabled after an external epoch expires. These are model boundaries, not new protocol discoveries. |
| X18 | A total load deficit determines weighted loss | Two versions, capacity three each, loads $(2,2,2)$ and positive weights. Total load equals total capacity yet some version must overflow. A later zero load on that same version leaves the exposure in effect. |

### IV.2. Formal verification at the pinned revision

I compiled the tracked sources with **Lean 4.19.0**, release commit `6caaee842e94`, and examined the existing dependency audits against fresh logs. I ran **Z3 4.16.0** directly on both tracked SMT files. These checks are separate from the historical CI narrative. This document is the only new tracked artifact.

| Source | Observed result and exact limitation |
|---|---|
| [Transfer.lean](../../verification/phase10k/Transfer.lean) | Compiler and dependency audit passed for 11 declarations. Dot product monotonicity, linearity, scaling, sum interchange, primal and dual inequalities, one stock update, one suffix identity, logical obstruction and generator statements. Neither LP strong duality nor ledger/path extraction is derived. |
| [Containment.lean](../../verification/phase11/Containment.lean) | Compiler and dependency audit passed for 11 declarations. `deficitCover` imports Hall as a hypothesis. `universalCut` assumes `bridge` and has no nonemptiness precondition. It is compatible with vacuous safety if used without the separate input guard. `projectionBound` assumes rank-growth and common-extension inequalities. No affine posterior theorem, weighted optimization, schedule construction or implementation refinement follows. |
| [QualificationProofs.lean](../../verification/phase15a/QualificationProofs.lean) | Compiler and audit passed for 27 declarations. The greedy recurrence assumes canonical updates and supplied legal/maximal sequences. `reactive_forcing_lower_bound` lines 609–644 returns a reachable threat or a reset count on a list lacking a reachability conjunct. `multistep_overlap_min_R` assumes `hall_R`, `hstep_dm1` and `hstep_on`. No derivation from trajectories is supplied. The independent-set and regime arithmetic are conditional. |
| [Phase15BProofs.lean](../../verification/phase15b/Phase15BProofs.lean) | **Build failed.** 71 compiler error diagnostics including cascades, 14 printed dependency lines containing `sorryAx`. The audit rejected `legalBatchDec_eq_true_iff`. This is error recovery in a failed build, not evidence that the author wrote a placeholder. The file cannot be cited as a passed verification suite. |

**Failure localization.** At 284–285 the Boolean and propositional conjunctions have opposite association. At 526–546 there are arithmetic rewriting and tactic problems, including `conv_lhs`. `staticPi` is referenced at 548 and 1215 but has no definition. At 659 the division monotonicity name is unavailable. At 686 and 723 tactics fail. At 715 and 758–861 the epoch arithmetic and branch invariants are not discharged. At 1250, 1262 and 1274 simplification makes no progress. Repair dependencies before interpreting downstream failures.

**Semantic audit independent of compilation.** The cap lemma states an equivalence on a supplied counting function, not a proof of the slot graph or the pipeline. The list removal theorem needs descending order. `greedy_dominates_horizon_tv` assumes legal and maximal sequences at every time, stronger than existence of a finite competing prefix, and both use canonical next states. It cannot by itself prove that a greedy run never gets stuck. `unit_cost_nonoptimal_d1` compares integers only. `multistep_r3_*_family_valid` assumes precisely the needed matching bounds. `positive_price_sync_lb` bounds one cap expression only. `indep_set_realizable_step_refresh` checks a difference inequality, not an entire time-indexed realization. `partition_n2_gadget_exact` omits encoding, initial safety and the reduction.

For the game, `Reachable` lines 473–490 implements the four admissible signal/capture possibilities. The newest signal is at list head. `totalResets` ignores the final post-signal decision correctly. `runRoundAux_ok_trace` preserves reachability but `simRounds_spec` lines 1095–1098 drops it on success. Lines 1174–1177, 1197–1199 and 1209–1211 then allow a costly arbitrary list. The supplied winning-branch terms should support a strengthened statement by retaining the invariant. The declaration titled “all horizons” also assumes $k\le A$ and $\mu\le k-2$. The never-reset lemma is separate, and there is no complete silent-threat lower bound there. A uniform upper bound over all histories is sufficient. The same quantifier enlargement on a lower-bound witness is unsafe.

**SMT audit.** The [15A file](../../verification/phase15a/phase15a_obligations.smt2) produced, in source order, `unsat unsat sat unsat unsat unsat unsat sat unsat unsat unsat sat unsat`. A1 is finite, A2a/b and E2 handle specific arithmetic/period steps, B1 fixes $k=4,\mu=1$, B2 encodes responses on a particular forcing path, C1a/b check integer thresholds. D1 leaves action variables disconnected from bucket counts, uses a final bucket in an earlier test and conjoins two sufficient cutoffs. D2 checks the cheap pool obstruction. E1a/b are specialized and E3 encodes a five-decision oldest-first truncation whose unrestricted interpretation needs M2. These outcomes do not establish a complete executable-to-formula correspondence.

The [15B file](../../verification/phase15b/phase15b_obligations.smt2) produced `unsat unsat unsat sat unsat unsat`. M1 checks exclusion of large cutoffs, M2 a specific lookahead arithmetic contradiction, R1 a local guard, R2 a satisfiable mutated guard, MS1 revocation arithmetic given a rank bound, AS1 a nonlinear integer cap bound after logic reset. No universal cycle proof, quantified game, or complexity reduction was checked. The 24 generated real-arithmetic checks in `verify_phase15b.py` are separate reported instances at six parameter triples and periods 4–7. A satisfiable mutation needs a reachable trace, supplied for R2 in X08.

### IV.3. Computational evidence and provenance

Both local Phase 14 byte streams were hashed in this audit. They are `PHASE14_COMPUTATIONAL_QUALIFICATION_RESULTS.json` and `PHASE14_RAW_RECORDS.json`. The master record's `experiment_configuration.reconciled_per_campaign_counts` equals the raw record's `reconciled_campaign_counts`. The following entries describe reported historical runs.

| Campaign | Executed units | Comparisons | Interpretation |
|---|---:|---:|---|
| A | 15,312 | 19,824 | Extra 4,512 equals 512 + 4,000. This suggests a possible second per-instance check. Adding all 4,676 circuit identities instead produces 19,988, 164 too many. Neither explanation is verified from source here. |
| B | 47,768 | 47,768 | 4,096 graph/matrix pairs each queried eight ways, plus 15,000 randomized cases. |
| C | 10,000 | 11,602 | Repeated attempt limits and additional feedback queries. 3,800 listed base configurations before repetition. |
| D | 32,280 | 56,280 | Regime and family evaluations repeat inputs. 20,280 listed base units before repeats. |
| E | 13,436 | 13,436 | Threshold scans, fixtures and parameter grid. Earlier truncation defect retained separately. |
| F | 2,725 | 2,950 | 1,512 baseline, 1,200 extended, 13 curve points and 225 additional policy checks. Original-source replay outstanding. |
| G | 3,764 | 3,964 | Includes 200 extra decoupled comparisons. |
| H | 4,003 | 43,835 | $2021\cdot7+1979\cdot15=43,832$ subset evaluations and three fixtures. |
| **Total** | **129,288** | **199,659** | **199,659 reported final agreements, 0 final discrepancies, 24,715 infeasible instances.** |

- Master SHA-256 `97a361f2187bc96e2003ea057cb82a8586790a3e2be73d1118cbd3f001af8ef3`.
- Raw SHA-256 `cc2e7212c47e640eab8faae77a83967d9a528dc8b0dee8c2998e5fe5189d4a3f`.
- The author's later research record reports **196,709** locally replayed original-source comparisons for A–E, G and H. The subtraction $199659-2950=196709$ checks the claimed scope only. The inspected manuscript §7.3 describes an earlier **61,235** E/G/H replay with a substitute helper. The 15A report describes missing original sources in its environment. These statements have different provenance. No complete seven-campaign source/log bundle was established at this revision. Do not add the counts or silently backdate the later replay.
- The initial E run reported 9,204 comparisons, 9,145 agreements and 59 apparent discrepancies. An edge to a state excluded by the cap survived backward peeling. Preserve the $n=29,q=18$ Regime 4 overlap, cap 400 example. The 15A reconstruction is diagnostic evidence, not recovery of all 59 original traces.
- [Phase 11 evidence](../phase11/EVIDENCE.md) reports 512 access relations, 96 heterogeneous systems, 17 matched scenarios, 280 placement/threshold pairs, 360 additional signal structures, 4,096 graph/matrix pairs and other finite controls. The 10K/11 matching and transfer examples and the disconnected Regtest record were inspected, not freshly executed as campaigns. A local admission result, receipt predicate and settlement rule are separate observations.
- The [15A report](../phase15a/AUDIT_REPORT.md) gives 11,880 game checks across two suites and a corrected 1,000 D family evaluations, namely 500 family pairs times two predicates. The search space of proper nonempty four-lane monotone families has 166 members, excluding both constants. Short-circuit search need not visit all 166 each time. The 15A 25-step routine can return `None` both for exhaustion and for timeout. Its 80-step replay alone cannot establish an infinite schedule.
- The [15B ledger](../phase15b/RESULTS.json) reports zero unresolved entries on its listed grids. The scan at lines 321–348 calls the separate inductive verifier only for the **first** survivor per specification. It does not independently replay every surviving pair. The 46 greedy comparisons are successful inner steps from 300 generated trials with early exits, not 300 successful full trajectories. The reactive grid compares selected policies and a 15A belief DP. Some branches return a formula directly. It is not enumeration of all policy trees or original Campaign F.
- Repeated requests, deterministic grids, correlated cases and reused helpers prohibit interpreting the aggregate as IID Bernoulli trials. Do not infer a pooled Clopper–Pearson error rate, real-system failure probability, or theorem confidence. Distinguish exact integer, rational and finite-field operations from floating logarithms. Preserve the reported $10^{-11}$-bit tolerance for Phase 14 H separately from individual 15A test tolerances.

### IV.4. What Phase 16A actually reran

At the audited checkout, the four Phase 11 digest checks and all 18 entries in the Phase 15A checksum list passed. I reran the 15B greedy function (46 inner checks), the reactive function (4,140 grid cases including 172 intermediate cases, plus 10 selected cases), and the asynchronous function (200 equal-size comparisons, five graph fixtures and $M=1,10,100,1000,10000$). Outputs matched the reported summaries. The separate large-price X10 case failed. All 11 stored minimum witnesses closed under `verify_schedule_inductive_invariant`, including the 26-step closure for the stored $(67,39)$ path. The four new multistep Regime 4 checks are in III.6. The disputed $(66,38)$ revocation case exhausted its frontier at depth nine. I did not rerun the full all-pairs search, all original campaign generators, the historical hosted workflows, or Regtest. These are targeted replays using repository code. A shared helper or shared mathematical specification can allow the same error in multiple calculations.

## Part V — Contribution and attribution matrix

This is a targeted comparison of primary papers, publisher records, standards and technical texts. Searches included transversal circuits and diagnosis, matroid intersection and contraction, equivocation and relative rank leakage, quorum non-cover conditions, proactive recovery, maximum-age-first scheduling, key reset under partial feedback, games of imperfect information, hybrid signatures and cryptographic agility. The comparison uses the objects, quantifiers, objectives and information available at decision time. It is not an exhaustive priority search. A match of technique alone does not establish identical results, and absence of a matching title supplies no evidence of priority.

| Contribution | Closest established result and material difference | Recommended classification |
|---|---|---|
| H–J structural transfer and persistence | Minimal root cuts, conflict hitting, monotone simulation and conservation are standard [5–7]. Joint attribution must retain one explanatory set and one complete history. | Established mathematics, direct consequence, methodological integration |
| K1–K5 | Fractional covering and independent-set colorings [8] already supply the optimization. The mapping from incompatible exposure histories to universal test order and sharp operational examples is specific. | Direct consequence, candidate novel application and architectural finding |
| T1–T2 | Hall [1], Brualdi–Mason [2] and Reiter's conflict theorem [5] supply the central steps. Earliest-deadline contraction converts time conflicts to supplier obligations in the very same transversal as report explanations. | Methodological integration. Do not claim a new matching theorem. |
| T3, A, E, 13e | Malkhi–Reiter's dissemination criterion and canonical complements [9–11] directly anticipate the common-family case. Splitting compromise and service families changes quantifiers but uses the same elementary proof. | Established quorum theory, direct consequence and applied synthesis |
| T4–T5 | Interval hitting [33], shortest paths and information-set recursion [18] are established. The effective-version cheap-tail placement and the fixed/causal/foresight cost fixture are narrower. | Candidate application and computational finding. T4 is a short exchange/counting result. |
| T6–T7 | Conditional rank and information hiding [19–22], plus matroid intersection, dual bases and common deletions [3,4,35]. A maximum over all requested subsets tying estimate error to one dual intersection number is the distinctive question. | Established ingredients, candidate strengthening of the authorization audit |
| L8a, T8, B and 13i | Hall deficiency explains the suffix. Charging disjoint segments and optimizing which lanes renew under prices is additional structure. Proactive share refresh [12–15,31] gives different guarantees. | Potentially original partition theorem and application, pending comparison with other maintenance and replacement problems |
| C, D, U1a | Affine conditioning and guessing [19–22] are established. The compatible-deadline flag and all-reject execution specify exactly where interleaving remains tractable. | Direct consequence and methodological integration. Avoid a general adaptive verification claim. |
| 13a–c | Component restriction [4] and matroid intersection [3] are standard. Network leakage [20–22] relates rows to conditional rank. Here an independent capture constraint is optimized over fibers of the projected target span. | Candidate mathematical generalization in its specific optimization form. Flat reformulation shows how elementary the mechanism is. |
| 13d | Polymatroid split minimum [35] and submodular minimization [25] are standard. The sharp maximum replaces the relaxation by matroid-constrained submodular maximization [34]. | Mathematical strengthening in III.2, priority unresolved. No new min-entropy law. |
| 13f, M1–M8 | Maximum-age-first coupling appears in Bedewy et al., Prop. 3.2 [16]. Their service and age objectives differ from parallel fixed downtime and two matching constraints. Proactive/ reactive replica recovery [14,15] motivates the window, but does not supply this integer frontier. | Strong candidate original theorem family in the specified model. Emphasize fixed-width selection, centered-start bound, clean-start minima and the startup separation. |
| 13g | Learning-based update timing [17] optimizes a different criterion. Observation-based winning strategies [18] are standard. Here hard cumulative miss/false-positive budgets and one-step capture yield an explicit finite-horizon minimax value. | Candidate original special-case theorem. No competitive-ratio claim against a clairvoyant optimum [32]. |
| 13h, 13j and A1–A4 | Classical covering, partition and parameterized hardness [26–28]. The realizable suffix encoding, representation boundary and explicit positive gap are the substantive specializations. | Direct reductions, candidate application/strengthening and architectural separation. General synthesis classification remains open. |
| Enforcement boundary and migration | Hybrid signature combiners and non-separability [23], terminology [30] and migration practice [29] concern primitives, protocol composition and transition. This framework grants specified predicate failure and asks about remaining accepted routes. | Integration and scoped experimental observation. No new PQ primitive, independent custody proof or discovery about consensus. |

**Publication emphasis.** The most defensible lead is the distinction between retiring a credential and removing a lane from honest service. It produces a testable change in exact committee size. Pair that result with the admissible-history minimax theorem or the joint-history information audit in a separate focused exposition. Treat the finite examples as reproducible ways to distinguish models. Do not present numbers of declarations or trials as measures of originality or security.

### References and citation targets

Use these stable locators in the manuscript bibliography after reconciling its existing numeric entries. Numbers below are local to this audit. Primary results take precedence over lecture summaries. The 2026 preprint is identified as such.

1. Hall, P. (1935). [On Representatives of Subsets](https://doi.org/10.1112/jlms/s1-10.37.26). *Journal of the London Mathematical Society* s1-10(1), 26–30.
2. Brualdi, R. A., and Mason, J. H. (1972). [Transversal matroids and Hall's theorem](https://doi.org/10.2140/pjm.1972.41.601). *Pacific Journal of Mathematics* 41(3), 601–613.
3. Edmonds, J. (1979). [Matroid Intersection](https://doi.org/10.1016/S0167-5060(08)70817-3). *Annals of Discrete Mathematics* 4, 39–49. For the exact partition convention see also M. X. Goemans, [Lecture Notes on Matroid Intersection](https://math.mit.edu/~goemans/18433S09/matroid-intersect-notes.pdf), MIT 18.433 (2009), Theorem 5.1.
4. Oxley, J. (2011). [Matroid Theory](https://doi.org/10.1093/acprof:oso/9780198566946.001.0001), 2nd ed. Oxford University Press. Use for bases, duals, connected components, restriction, contraction and flats.
5. Reiter, R. (1987). [A theory of diagnosis from first principles](https://doi.org/10.1016/0004-3702(87)90062-2). *Artificial Intelligence* 32(1), 57–95, Theorem 4.4. Cite the minimal-hitting-set characterization separately from any particular enumeration algorithm.
6. Vesely, W. E., Goldberg, F. F., Roberts, N. H., and Haasl, D. F. (1981). [Fault Tree Handbook](https://www.nrc.gov/regulations-legislation/nureg-series-publications/publications-prepared-by-nrc-staff/sr0492). US Nuclear Regulatory Commission, NUREG-0492.
7. Mauw, S., and Oostdijk, M. (2006). [Foundations of Attack Trees](https://doi.org/10.1007/11734727_17). *ICISC 2005*, LNCS 3935, 186–198. Springer.
8. Scheinerman, E. R., and Ullman, D. H. (1997). [Fractional Graph Theory — A Rational Approach to the Theory of Graphs](https://www.ams.jhu.edu/ers/books/fractional-graph-theory-a-rational-approach-to-the-theory-of-graphs/). Wiley.
9. Malkhi, D., and Reiter, M. (1998). [Byzantine quorum systems](https://users.ece.cmu.edu/~reiter/papers/1998/DC.pdf). *Distributed Computing* 11, 203–213, §5. Use dissemination consistency, not masking consistency.
10. Malkhi, D., Reiter, M. K., and Wool, A. (2000). [The Load and Availability of Byzantine Quorum Systems](https://doi.org/10.1137/S0097539797325235). *SIAM Journal on Computing* 29(6), 1889–1906.
11. Alpos, O., Cachin, C., Tackmann, B., and Zanolini, L. (2024). [Asymmetric distributed trust](https://doi.org/10.1007/s00446-024-00469-1). *Distributed Computing* 37, 247–277. Distinguish per-process trust assumptions from two global families.
12. Ostrovsky, R., and Yung, M. (1991). [How to withstand mobile virus attacks](https://doi.org/10.1145/112600.112605). *PODC*, 51–59.
13. Herzberg, A., Jarecki, S., Krawczyk, H., and Yung, M. (1995). [Proactive Secret Sharing Or: How to Cope With Perpetual Leakage](https://doi.org/10.1007/3-540-44750-4_27). *CRYPTO '95*, LNCS 963, 339–352.
14. Castro, M., and Liskov, B. (2000). [Proactive Recovery in a Byzantine-Fault-Tolerant System](https://www.usenix.org/legacy/events/osdi2000/castro/castro_html/). *OSDI 2000*. USENIX.
15. Sousa, P., Bessani, A. N., Correia, M., Neves, N. F., and Verissimo, P. (2007). [Resilient Intrusion Tolerance through Proactive and Reactive Recovery](https://doi.org/10.1109/PRDC.2007.59). *PRDC 2007*. IEEE.
16. Bedewy, A. M., Sun, Y., Kompella, S., and Shroff, N. B. (2019). [Age-optimal Sampling and Transmission Scheduling in Multi-Source Systems](https://doi.org/10.1145/3323679.3326510). *MobiHoc*, 121–130.
17. Zheng, Z., Shroff, N. B., and Mohapatra, P. (2017). [When to Reset Your Keys: Optimal Timing of Security Updates via Learning](https://doi.org/10.1609/aaai.v31i1.11033). *AAAI* 31(1), 3679–3685.
18. Chatterjee, K., Doyen, L., Henzinger, T. A., and Raskin, J.-F. (2007). [Algorithms for Omega-Regular Games with Imperfect Information](https://lmcs.episciences.org/1094). *Logical Methods in Computer Science* 3(3), article 4.
19. König, R., Renner, R., and Schaffner, C. (2009). [The Operational Meaning of Min- and Max-Entropy](https://doi.org/10.1109/TIT.2009.2025545). *IEEE Transactions on Information Theory* 55(9), 4337–4347.
20. El Rouayheb, S., Soljanin, E., and Sprintson, A. (2012). [Secure Network Coding for Wiretap Networks of Type II](https://doi.org/10.1109/TIT.2011.2173631). *IEEE Transactions on Information Theory* 58(3), 1361–1371.
21. Freij-Hollanti, R., and Kuznetsova, O. (2021). [Information hiding using matroid theory](https://doi.org/10.1016/j.aam.2021.102205). *Advances in Applied Mathematics* 131, 102205.
22. Byrne, E., Dinesen, J. V., Freij-Hollanti, R., and Hollanti, C. (2026). [A $q$-Polymatroid Framework for Information Leakage in Secure Linear Network Coding](https://arxiv.org/abs/2601.07567). arXiv:2601.07567, preprint.
23. Bindel, N., Herath, U., McKague, M., and Stebila, D. (2017). [Transitioning to a Quantum-Resistant Public Key Infrastructure](https://doi.org/10.1007/978-3-319-59879-6_22). *PQCrypto 2017*. Springer.
24. Berlekamp, E. R., McEliece, R. J., and van Tilborg, H. C. A. (1978). [On the inherent intractability of certain coding problems](https://doi.org/10.1109/TIT.1978.1055873). *IEEE Transactions on Information Theory* 24(3), 384–386.
25. Iwata, S., Fleischer, L., and Fujishige, S. (2001). [A combinatorial strongly polynomial algorithm for minimizing submodular functions](https://doi.org/10.1145/502090.502096). *Journal of the ACM* 48(4), 761–777.
26. Karp, R. M. (1972). [Reducibility Among Combinatorial Problems](https://doi.org/10.1007/978-1-4684-2001-2_9). In *Complexity of Computer Computations*, 85–103. Plenum. Use CLIQUE with graph complementation for Independent Set.
27. Garey, M. R., and Johnson, D. S. (1978). [“Strong” NP-Completeness Results — Motivation, Examples, and Implications](https://doi.org/10.1145/322077.322090). *Journal of the ACM* 25(3), 499–508. See also [Complexity Results for Multiprocessor Scheduling under Resource Constraints](https://doi.org/10.1137/0204035), *SIAM Journal on Computing* 4(4), 1975.
28. Downey, R. G., and Fellows, M. R. (1995). [Fixed-parameter tractability and completeness II: On completeness for W[1]](https://doi.org/10.1016/0304-3975(94)00097-3). *Theoretical Computer Science* 141, 109–131.
29. Barker, E., et al. (2026). [Considerations for Achieving Crypto Agility: Strategies and Practices](https://doi.org/10.6028/NIST.CSWP.39-upd1). NIST CSWP 39, Update 1.
30. Driscoll, F., Parsons, M., and Hale, B. (2025). [Terminology for Post-Quantum Traditional Hybrid Schemes](https://www.rfc-editor.org/rfc/rfc9794.html). RFC 9794, Informational.
31. Zhou, L., Schneider, F. B., and van Renesse, R. (2005). [APSS: Proactive secret sharing in asynchronous systems](https://doi.org/10.1145/1085126.1085127). *ACM Transactions on Information and System Security* 8(3), 259–286.
32. Sleator, D. D., and Tarjan, R. E. (1985). [Amortized Efficiency of List Update and Paging Rules](https://www.cs.cmu.edu/~sleator/papers/Amortized-Efficiency.htm). *Communications of the ACM* 28(2), 202–208.
33. Kaiser, T. (1997). [Transversals of d-Intervals](https://doi.org/10.1007/PL00009315). *Discrete & Computational Geometry* 18, 195–203. Background on the multicomponent extension. The T5 unit-interval proof here is elementary.
34. Călinescu, G., Chekuri, C., Pál, M., and Vondrák, J. (2011). [Maximizing a Monotone Submodular Function Subject to a Matroid Constraint](https://doi.org/10.1137/080733991). *SIAM Journal on Computing* 40(6), 1740–1766.
35. Edmonds, J. (1970). Submodular functions, matroids, and certain polyhedra. In *Combinatorial Structures and Their Applications*, 69–87. Gordon and Breach. [Reprint collection](https://link.springer.com/book/10.1007/3-540-36478-1), Springer, 2003.

## Part VI — SOL implementation requirements

### Execution contract

P0 means a false or unsupported correctness, feasibility or verification claim. P1 means a substantive qualification or reproduction gap. P2 is an optional extension unless claimed. Use new versioned files, for example `experiments/phase16b/` (E16) and `verification/phase16b/` (V16). Paths below name affected baseline behavior for traceability. Preserve frozen files, checksums, failed cases and logs. Do not regenerate historical result files in place. Record the parent SHA, implementation SHA, command, versions, inputs, seeds, exit codes, output hashes and checker versions for each run. Keep script execution and proof-checking status separate. Each entry requires a test, a negative control, and a recorded verdict with a replayable witness or reason.

### 16A-01 · P0 critical · Restore a trustworthy formal build

**Affected** `verification/phase15b/{Phase15BProofs.lean,audit.py}`, `experiments/phase15b/test_mutations.py`, CI Lean job. **Reason** IV.2. Failed elaboration poisons downstream declarations even when an axiom report is printed.

- Build a corrected V16 successor with explicit imports and pinned Lean 4.19.0. Define `staticPi k h` to decide positive history length divisible by $k-1$ under $k\ge2$. Normalize conjunctions using associativity. Prove quotient/remainder recurrence by uniqueness of $L=mq+r$ and $r<m$, splitting carry/no carry before rewriting. Avoid unscoped rewrites replacing $L$ inside $L-1$. Use supported core tactics or explicitly pin any added library. Treat each `dsimp` no-progress failure independently.
- For the reactive upper bound use an invariant with prior plus current observed alerts equal to the history count, reset count times $r$ bounded by prior alerts, and, for a positive reset count $c$, $(c-1)r\le A+\phi-k$. Split the reset Boolean before increment. Maintain $Z\ge u-\mathrm{fn}$ and $P+Z\le a+\mathrm{fp}$ for reachable plays, or the stronger accounting in 06. Do not ask a linear tactic to infer variable-product distributivity.
- Run compiler first with strict exit handling and a fresh log, then audit exact declaration names, counts, duplicates, omissions, import policy and actual transitive axiom outputs. Allow only `propext`, `Classical.choice`, `Quot.sound` under the current policy. Reject empty registers, proof escapes, unknown axioms and stale or incomplete logs. Test missing static policy, a broken lemma, injected axiom, missing print, repeated output and failed compiler with a stale good log. The existing mutation targets the **15A** audit and does not qualify 15B.
- **Accept** only a clean zero-exit build plus a separate passing dependency audit, including a claim-to-declaration index with full types and residual assumptions. Archive both streams. A compiler pass without 02–06 does not establish model correspondence.

### 16A-02 · P0 critical · Replace the invalid selection order

**Affected** `experiments/phase15b/multistep_exact.py`, especially `solve_multistep_exact` docstring and both width loops, `verification/phase15b/Phase15BProofs.lean` lines 13–215. **Reason** M1–M2 and X01–02.

- Keep the width scan for M. Use separate pre-choice, after-selection and next-pre-choice states. Specify strict-tail or inclusive-tail indexing once. Sort before dropping lanes. Reject invalid $n,q,d$, unknown regimes, negative counts or budgets, noninteger widths, inconsistent populations and overlarge selections. A mathematically impossible parameter pair with valid types differs from an invalid request. A negative or fractional width must never enter Python slicing.
- Add an independent tiny labeled transition enumerator with actual lane IDs, installation times and return deadlines. Enumerate all online subsets through short horizons for $n\le5,d=1,2,3$, both semantics, including zero starts, equal ages, just-returned lanes and X01. Group by the whole width word and compare feasible words to the canonical solver. Test threshold zero, empty outside before rejection, $B=1$ with X02, and ages above the cap. If eligibility is not nested or a lane has its own deadline, reject this solver mode or enumerate the actual subsets.
- **Formal** derive matching deficiency from interval windows or explicitly import a matching theorem. Prove strict-tail conversion, clip/advance commutation, sliding-block distinctness for a circular schedule and both M2 suffix counts. Show canonical feasibility follows from arbitrary-word feasibility. Supply an exchange lemma for supported warm inputs.
- **Accept** exact feasible-word equality, distinctness invariants and a replay of X01 showing opposite slot directions. Retain machine-readable per-step ranks, sorted snapshots and a mapping to labeled lanes. No claim of slotwise minimization remains.

### 16A-03 · P0 critical · Separate infeasibility, survival and unknown

**Affected** `experiments/phase15a/verify_conjectures.py:exact_d_step_arbitrary_pareto`, `experiments/phase15b/multistep_exact.py`, `verify_phase15b.py:run_multistep_strengthened_audit`, `test_phase15b.py`. **Reason** M3 and X06.

- Retain explicit distinct statuses for invalid input, theorem exclusion, proved empty layer, certified infinite repetition and unknown. Only the latter two proof-bearing positive/negative outcomes and justified exclusions can settle a valid pair. When limits stop expansion, preserve remaining frontier size and exact stop reason. An apparent loop from an unexpanded state is insufficient.
- Check shape equality before dominance. Store an actual parent and width for each surviving representative. Serialize prefix, nonempty period, cap, both loop states, shape and each stage's offline count and two applicable ranks. Recompute with an independent matcher using labeled lanes. Check the final boundary after the last simulated decision too. Replace correctness-critical `assert` with explicit checks that survive optimized execution. Failure to close by `max_cycle_unroll` returns unknown. Reversed dominance, shuffled slots, an empty period or negative width must fail validation.
- For negative certificates export reachable layers or a verifiable inductive exclusion. A checker regenerates every legal successor and requires a retained no-older representative of matching shape, ending with no successors. An independent exact graph checker using strongly connected components suffices for small instances. In the minima aggregator require a checked witness and a proved negative or analytic bound for **every** smaller $n$ and every $1\le q\le n$. Unknown below the minimum blocks the claim. Claim smallest $q$ only after excluding smaller ties. Do not label analytic exclusions as empty BFS layers.
- **Formal** prove same-width simulation, preservation of layer coverage, induction on repeated words and finite-state termination without resource limits. Demonstrate $d=1$ return of the current width. The local heuristic in `test_alternative_pipeline_policies` drops the renewed population at $d=1$ if called there. Either restrict it to $d\ge2$ or implement that return.
- **Accept** replay the historical ghost-edge case, force a zero-step and frontier-size cutoff, compare pruned and unpruned answers on a small grid, certify all witnesses claimed as replayed, and archive one row per pair including exclusions, unknowns and loop direction.

### 16A-04 · P0 major · Prove startup and general bounds independently of scans

**Affected** `verification/phase15a/QualificationProofs.lean:multistep_*`, `verification/phase15b/Phase15BProofs.lean:multistep_r3_*`, `experiments/phase15b/{THEOREM_STATUS.json,verify_phase15b.py}`. **Reason** M4–M7.

- Encode M5 with $R<2d$ inside the contradiction branch, derive Hall witnesses and installation counts from actual schedules, and use the decreasing positive index $v$. The theorem must not assume the schedule already realizes its own desired rank bounds. Distinguish clean, supplied warm and arbitrary periodic initializations in input and output.
- Implement a pure necessary-bound checker using integer products $dn\le(d+r)(S-r)$ for **some** $1\le r\le R$. A passing bound is inconclusive. For $d=1$ compare with M4's exact product. For the centered-period proof use period $P$, total starts $L$ and integer potential $P\sum w_i-Lt$ on prefix boundaries, avoiding floating arithmetic. First derive a reachable periodic extension or state explicitly that only periodic inputs are proved.
- **Formal** prove M5, then (16.1) by telescoping, (16.2), (16.3), and M7 including integer rounding for $d=1,2,3$. For the two-group witness derive coverage, offline size and age bounds from lane transitions. For distributed overlap use both startup intervals in III.6. For variable bounds require cap stability and prove existence of a maximal legal step by carrying a viable comparison prefix, not by assuming an infinite greedy run.
- **Accept** archive symbolic proof outputs, exact arithmetic substitutions for $d=1,\ldots,5$ and representative large $d$, plus X03–06. Feed the pre-warmed 30-lane pipeline explicitly rather than recording an unchecked string. Include counts proving no claim was made from an LP timeout or floating-point rounding.

### 16A-05 · P1 major · Certify Regime 4 without relying on complete enumeration

**Affected** `experiments/phase15b/RESULTS.json:multistep_strengthening`, `verify_phase15b.py:specs` and successor proof registry. **Reason** M8.

- Implement (16.5) as an integer inequality after testing the sign of the isolated radical term. Verify each block in the M8 table by prefix sums and independent labeled matching. Check the exceptional $n=66$ cases by the parity partition and the time-8 argument. Record that $q=38$ empties at depth nine. Add $(72,43,d=3)$ overlap with prefix `[12,6,6,10,6,5]` and cycle `[9,5,4]`. No all-$d$ Regime 4 exactness claim.
- **Formal** derive (16.5) from (16.3) by completing a square, prove the small-integer exclusions and the prefix plus sliding-block sufficiency criterion. Include a mutation that decreases a whole repeated block's coverage below $n$ over four blocks. Reject that coverage certificate even if a different proof might exist.
- **Accept** a proof-backed table with columns for start type, analytic lower bound, additional exclusions, explicit widths, matching checks and inductive closure. Values must be $30/32,48/52,67/72$ in revocation/overlap order.

### 16A-06 · P0 critical · Make the minimax witness reachable

**Affected** `verification/phase15a/QualificationProofs.lean:simRounds_spec` and `reactive_forcing_lower_bound`, `verification/phase15b/Phase15BProofs.lean` lines 445–1235, `experiments/phase15a/verify_campaigns_e_h.py:exact_reactive_minimax`, `experiments/phase15b/verify_phase15b.py:verify_constructive_reactive_policies_tree`. **Reason** III.7.

The following Lean specification uses the piecewise optimum $v$ and reverse signal histories as in the source.

```lean
def Play (pi : CausalPolicy) (N A mu phi : Nat) (h : List Bool) : Prop :=
  h.length = N ∧ ∃ u a fn fp, Reachable pi A mu phi h u a fn fp

def AttainsValue (N k A mu phi v : Nat) : Prop :=
  (∃ pi, PolicySafe pi N k A mu phi ∧
    ∀ h, Play pi N A mu phi h → totalResets pi h ≤ v) ∧
  (∀ pi, PolicySafe pi N k A mu phi →
    ∃ h, Play pi N A mu phi h ∧ v ≤ totalResets pi h)
```

- In the successful `simRounds_spec` branch retain the existential reachability tuple with counts $a=(M-\phi)_+$, $\mathrm{fn}=0$, $\mathrm{fp}=\min(M,\phi)$. Propagate it from `runRoundAux_ok_trace` even on early reset. In the failure branch keep the history with no scheduled reset, $u=k-1$ and $a+1\le A$, then append one detected capture. For success charge the pending reset by `step_false_keep`. Prove extension to length $N$ by idling and reset-count monotonicity, including $T=0$. Alternatively prove the iff count lemma in III.7 and retain the requisite count invariant through success.
- For the reactive upper proof track $(a_{\rm prior},a_{\rm cur},\mathrm{fn}_{\rm prior},\mathrm{fn}_{\rm cur},\mathrm{fp}_{\rm prior},\mathrm{fp}_{\rm cur})$ as ghost counters split at actual resets. Prove $u=a_{\rm cur}$, $P=a_{\rm prior}-\mathrm{fn}_{\rm prior}+\mathrm{fp}_{\rm prior}$ and the analogous identity for $Z$. Retain global budget sums. Derive the guard contradiction before the potential $k$th capture. Prove the silent all-zero lower bound and the $A<k$ case separately, then compose. No natural-number subtraction before branching on $A\ge k$ or division before $r>0$.
- Implement a chronological trace exporter with action, capture, observation, cumulative budgets and epoch count. Compare forward simulation with reverse-list reset counts. Independently solve short games by unpruned belief recursion, enumerating actions then nonempty observation children. The existing dominance prune is justified only because more epoch captures and no more spent global resources can simulate every continuation, including after reset. Record that invariant.
- **Accept** the proposition above, exact full-length costly plays for safe fixture policies and admissible breach plays for unsafe mutants. Test $N=1,2,k-1,k$, $A=k-1,k,N$, $\mu=0,k-2,k-1$, $\phi=0$ and large, both crossover boundaries and neighbors, premature resets, X07–08 and $(N,k,A,\phi)=(100,4,6,0)$ with values $1,2,3,33$ for $\mu=0,1,2,3$. A mutation using a costly unreachable list must fail.

### 16A-07 · P0 major · Correct supplied-schedule verification

**Affected** `experiments/phase15a/AUDIT_REPORT.md` §4.3, `verify_conjectures.py:run_async_disjoint_audit`, `experiments/phase15b/verify_phase15b.py` lines 491–530, both arithmetic gadget files. **Reason** A1.

- Construct actual lane groups by telescoping differences. Update last-installation timestamps at each decision, recompute $z_i(j,t)$ from that prefix, and compare with direct matching outside $B$. The baseline uses the final suffix vector at earlier times. The $j=0$ bound makes its graph verdict survive, but does not make its intermediate values true. Validate domain sizes, at-most versus exact budget and certificate length. Separate the supplied-plan API from plan synthesis.
- **Formal** prove the nested cutoff with saturation, realization of all groups, $q-2$ prefix bound, $j=0$ equality at the final step, one inequality per edge and equivalence of a violating $B$ and an independent set. Include the polynomial size and parameter-preserving argument in the claim record.
- **Accept** C4 and K4 at $b=2$, C5 at $b=2,3$, the existing six-vertex fixture, a one-edge graph with isolates, and order permutations. A mutated $j=0$ value below $q$ or an earlier-time future bucket must be detected. Export every cutoff total and a violating set or independently checked exhaustive verdict on small cases.

### 16A-08 · P0 major · State the encoding and remove false infeasibility

**Affected** `experiments/phase15b/verify_phase15b.py:n2_equal_domain_poly_dp`, `common.py:thm13i_sync_dp`, `THEOREM_STATUS.json`, `experiments/phase15a/verify_campaigns_e_h.py:thm13j_reuse_dp`. **Reason** III.8 and X10.

- Provide separate input schemas for explicit prices and binary multiplicity runs. For $N=2$ use the maximal free action for zero-cost existence, the reachable triple DP for explicit unequal sizes, and cap minimization for equal sizes. Replace `10**18` with absence of a feasible entry or a proven strict bound. Use exact integers, reject negative prices, and return an attaining lane set with cost. Never expand binary multiplicities in the compact reduction. In T13j name $D$ and encoded $r$ and test zero-weight versus zero-exposure implications.
- **Formal** prove zero-cost monotonicity, both A2 cutoff identities including $t=0$, DP reachability and saturation, and both directions of the common-cap argument. Distinguish an oracle-operation count from bit complexity.
- **Accept** X10, prices exactly at and above the old sentinel, $c_0=0,c_1=0$, initially unsafe, free prefix covering both steps, capacity one short, tied domain counts, $b=0,m-1$, and partitions $(1,2,3,4)$ versus $(2,2,3,5)$. Compare explicit direct schedules, capped DP and small expanded compact inputs. Archive a large binary case without expansion and a table separating verification, zero cost and positive-budget synthesis.

### 16A-09 · P1 major · Verify the price separation at the right quantifiers

**Affected** `experiments/phase15b/common.py:exact_async_small`, `verify_phase15b.py:run_async_strengthened_audit`, both SMT files and `positive_price_sync_lb`. **Reason** A4 and X09.

- Implement separate witness matrices $j(t,B)$ and $j(t)$, compute actual paid event lists and prices including repeated renewals. Tie SMT last-installation buckets to lane actions at or before each step. Encode an OR over legal cutoffs, then quantify compromise sets with the appropriate order. Enumerate the six-lane example independently of the cap code.
- **Formal** prove the two-lane asynchronous lower and upper bounds, both paid cutoff cases for the common-boundary lower bound, and attainment by one lane per domain at time 2. Derive divergence for variable price contrast and exclude zero denominator from numeric ratios.
- **Accept** $M=1,2,10,10^4$ with exact costs $(2,M+2)$, zero-price variant, common scaling, the $56/66$ two-domain case and $q=4$ failure. Emit rational ratios and separate flags for zero denominator.

### 16A-10 · P1 major · Separate linear certainty, guessing and entropy

**Affected** `experiments/phase11/{information.py,dual.py}`, `experiments/phase15a/{common.py,verify_campaigns_a_d.py,verify_campaigns_e_h.py}` and manuscript §§3.7, 3.11–3.14. **Reason** III.2.

- Preserve explicit field representation, public rows, contracted suppliers, acquisition windows, shared assignment, routes, deadlines, feedback alphabet, attempt timing and budget. The existing integer modulo-$p$ tests cover prime fields. Do not simulate extension fields by arithmetic modulo a composite integer. Validate prime inputs or supply a true extension-field implementation. Check M/R independence of each returned set as well as its equal-size rank partition. Keep separate flags for a fixed request and the uniform maximum.
- Add direct small-source enumeration of fibers and shadow guesses, independently computed RREF projections, and checks that localization commutes with target indexing. Test loops, parallel rows, coloops, empty target, zero quotient dimension, all slots absent, $K=0,1,\ell^{d_*}$, dependent off-route observations, non-realizable intersecting caps, X11–14 and all stored U1a cases. Restore missing windows as a sidecar with provenance. Do not modify the raw JSON.
- For 13d compute the split bound, exact $g$ by enumeration on tiny matroids and maximum over all requests. Use exact rational probabilities for MAP and a stated absolute tolerance for logarithms, recording residuals. Test the mixture triple, a deterministic source, a uniform independent source and a public selector. Confirm no adaptive-selector result is labeled nonadaptive.
- **Formal** target T7 increment plus basis-union equality, projection in both directions including an independent witness, and monotonicity of $\Psi$. Separate the combinatorial ranks from the affine-law proof and the shadow-transcript coupling. **Accept** per-instance certificates and exact agreement on legal finite cases, expected failures outside hypotheses, and explicit unmechanized steps. Formalizing the optional abstract-flat strengthening is P2.

### 16A-11 · P1 major · Validate the actual quorum universe

**Affected** `experiments/phase11/design.py`, `experiments/phase15a/verify_campaigns_a_d.py:run_campaign_d` and manuscript §§3.9, 3.15, 7.3. **Reason** III.3, X15.

- Distinguish votes by lane, complete site and designated representative. Enumerate the minimal quorums of each example or reduce by site symmetry. Check every permitted compromise against every pair, including self-pairs. Check availability against each unavailability set, not only against an uncorrelated sum of cardinalities. Use $P=0$ in the site fixtures, then add one extra mobile lane as a negative control on $(4,1,1,1)$.
- **Formal** prove the two canonical upward-closure iff statements and the threshold specialization with independently attainable maxima. Verify honest intersection at lane level for the repaired six-site policy and exhibit X15 under the prior reading.
- **Accept** include actual failing intersections, minimal quorum witnesses, and separate counts for family pairs, predicates evaluated and candidate policies. Never infer delivery, consensus or cross-epoch non-equivocation from set overlap.

### 16A-12 · P1 major · Preserve model-to-model semantics

**Affected** `experiments/phase10h/correspondence.py`, `experiments/phase10k/{ledger.py,dynamics.py,obligations.py,transfer.py}`, `experiments/phase11/{containment.py,design.py,renewal.py,selective.py}` and `verification/phase{10k,11}/`. **Reason** III.1–3.

- Add successor adapters specifying root maps, permitted additional roots, evidence priors, version equivalence, common complete histories, probe alignment, clocks, nonnegative weights, access windows and authority alternatives. Fail closed to inconsistent/unknown on an empty admitted family. Scope $J_1$ to post-initial stages, preserve zero-dwell alarms and score the same live tag once per stage. Preserve distinct branch stock and operational elapsed totals. Require signed or otherwise authenticated inventories only as evidence of what was supplied, never as proof of completeness.
- Validate missing edges, noninjective root maps, zero-weight bad probes, empty clauses and paths, empty discrepancy scopes, dead prefixes, sibling spends, unknown tag splits, X16–18, the 3-versus-2 window example, the $20/19$ family, the $3<4<5$ signal fixture and $16/208,28/214,44/222$ price fixtures. Compare direct complete histories against inverse causes, with no common optimal-history assumption.
- **Formal** add the nonvacuity guard to any assurance wrapper, prove compilation of earliest deadlines to matching and minimal supplier obligations, and separate model simulation from physical coverage. State imported Hall and LP results by name where not mechanized. **Accept** publish concrete route/slot, root and exposure certificates and an explicit list of deployment assumptions. No technical extension to a real authorization service is required.

### 16A-13 · P0 major · Make evidence status a computed property

**Affected** `experiments/phase15a/{AUDIT_REPORT.md,run_phase15a.py,SHA256SUMS.txt}`, `experiments/phase15b/{verify_phase15b.py,common.py,RESULTS.json,THEOREM_STATUS.json,test_mutations.py}`, both SMT harnesses. **Reason** IV.2–4.

- In a successor ledger record statuses separately for proof, compiler, axiom audit, SMT, original-source replay, substituted helper, independent implementation and historical report. Require a source digest and run receipt for original-source status. If absent, retain the reported 196,709 and label independent authentication pending. Record F's 2,950 separately. Preserve both the interim and final master records, the 59 early E discrepancies and the 164 difference. Require source increments or per-query identifiers to reconcile A. The arithmetic assertion at lines 564–569 does not support the categorical text at line 591.
- Compute discrepancy totals from actual results. Do not publish a literal zero on caught errors, skipped inputs or disabled assertions. Validate the complete ordered vector of solver verdicts, logic and command exit. `run_z3_script` currently permits a nonzero exit if stdout contains a satisfiability substring. Reject mixed diagnostic/verdict output, unknown, missing checks, duplicate records, stale logs and partial writes. Use distinct module imports or fresh subprocesses for the two `common.py` modules.
- **Formal** no new mathematical axiom is involved. Supply a claim manifest linking each theorem to the exact type, proof artifact and source hash. A passed compiler may only cover the listed type. Run negative controls including malformed SMT followed by a valid check, absent F source, a tampered digest, duplicate case ID and an unmapped theorem claim.
- **Accept** archive an immutable manifest, raw logs, per-campaign count reconciliation and a comparison of deterministic output fields excluding timestamps and runtimes. A failed or unavailable suite is visibly separate from zero observed disagreements. No pooling across related tests.

### 16A-14 · P1 major · Synchronize the scientific claims

**Affected** successor research summary, theorem registry and manuscript change list in VII. **Reason** the baseline 15A prose, 15B metadata and later manuscript have different dates and scopes.

- Produce a reviewable errata map keyed by manuscript section, source SHA, theorem, replacement text, assumptions, references and evidence class. Do not silently replace a prior scientific record. Separate fresh deductions from historical author claims. Preserve any required author approval for manuscript changes outside this audit.
- **Formal** link every occurrence of “machine-checked” to a passing claim manifest and explicitly mark paper-only steps. Test that an unqualified 15B verification claim, unconditional $N=2$ hardness, $q=4$ positive fixture, 199,659 independent trials or a reported production guarantee is rejected.
- **Accept** all Part II rows map to a proof, a scoped executed result or an open item. A citation audit identifies established inputs and avoids first-in-literature language. Provide the proposed changes separately for review.

## Part VII — Manuscript correction specification

Use the section names and table numbers of the identified Phase 14 Qualification Revision. Older page references have drifted. This is a proposed change list only.

| Location | Required replacement or insertion |
|---|---|
| Abstract, §1 and §2.1 | Describe conditional containment after a stipulated classical failure. Name the finite world, acquisition, service and verifier boundaries. Say “reported comparisons” for the aggregate. Give precise conditions for the two new minimum families if quoted. |
| §§3.1–3.3, equations (1)–(5) | Retain the joint minimum, the prior-sensitive clause map and the nonempty admissibility check. State that H2 needs extendability. Clarify that only standing grants cover future versions, and that probes measure nonconsuming opportunities. Cite [1–8]. |
| §§3.4–3.6, equations (6)–(13) | Separate $G$, $H$ and omission-only service. Distinguish the number of reusable versions $D$ from downtime $d$. Preserve the unit corollary's $k>1$ boundary, fixed prices and free initialization. Credit interval arguments and imperfect-information recursion [17,18,33]. |
| §§3.7–3.8 and §3.11, equations (14)–(18) | Specify common deadlines, contracted public observations and scope of the full-request maximum. Attribute basis extension, dual deletion and Edmonds' min–max formula [1–4,35]. Preserve the target-zero hardness proof [24]. Limit actual helper support to documented fields. |
| §§3.9–3.10 | Keep the four intervals and $k_B$. Make the quantification over attainable compromise/outage unions explicit. Distinguish same-stage availability from protocol progress. |
| §3.12, Props. C–D | Replace “free matroid” by “free information matroid after contraction of the initial observations.” Retain the inclusive $B_m+1$ endpoint. Require one consistent deadline assignment. Replace D's timing premise with the sufficient attaining-plan condition in III.2 and use its shadow proof. |
| §§3.13–3.14 | Preserve localization before projection. Typeset the Gaussian bound as $4\ell^{\lfloor k^2/4\rfloor}$ per dimension. Add the $\Psi(E)$ identity with proof as a separate new corollary, or retain 13d explicitly as a relaxation. State that the exact maximization has a different computational cost. Use [3,4,19–22,25,34,35]. |
| §3.15 and §7.3 campaign D | Declare $P=0$ for site examples. Replace “four distinct sites” in the six-site intersection example by “all lanes of each of at least four distinct sites,” with the proof and counterexample in III.3. Retain the two non-cover tests and cite [9–11]. |
| §3.16, 13f and ensuing proof | Use the two bracketed tests in M4, $W$ for batch size only in the single-step subsection, and the full nominal universe for Regime 4. Add a separately labeled multistep subsection with M1–M8, assumptions and independent startup proof. Do not generalize greedy width or reuse $w_t$ as the entire pipeline. Cite [12–16,31]. |
| §3.17, 13g | Replace the long-horizon equality paragraph and lower proof by III.7, including the prior alert guard, actual admissible play, the different counterfactual allocation, final idle and both crossover boundaries. Retain the $N=100$ example. Specify worst-case cost over admissible plays. Cite [15,17,18,32]. |
| §3.18, 13h–j | Keep overlapping incidence separate from disjoint domains. Define synchronization by the order of quantifiers in (16.6). This revision already says $n=q=6$ for 56 versus 66. Preserve it, and move $q=4$ to a negative control. Add A1–A4, including $j=0$ equality, compact versus explicit input and ratios. In 13j specify how $r$ and $n$ are encoded. Cite [26–28]. |
| §§4–6, Tables 1–2 | Keep the reference contract conditional. Separate surviving mathematical factors, path enforcement, administrative independence, freshness, deployment evidence and operational behavior. State which condition remains unknown. Use [23,29,30]. |
| §§7.1–7.2, Tables 3–5 | Limit simultaneous maxima to the model that supports them. Keep the 280 placement/threshold search tied to its finite catalog and the common-build ablation. Label prices as modeled units. |
| §7.3, Tables 6, 6a and 6b | Use IV.3–4. Distinguish generated instances, repeated subsets, comparison calls, reported agreements and replay status. Preserve the earlier substitute-helper statement as dated history. Add the author-reported seven-campaign scope only with its evidence qualifier. Keep F outstanding. Record the missing partial-mask windows in a versioned supplement. |
| §7.3, Table 6c and “Local pruning audit” | Keep $20,23,52,57$ labeled as the reported restricted two-step balanced constructions. Add a separate arbitrary clean-start column $16,20,48,52$ in the same order. Add the $d=3$ rows $20,26,67,72$ and the Regime 3 all-$d$ theorem. Replace $s'_1=n-w$ by $s'_1=n$ for inclusive positive ages, and “cap at threshold” by “cap at one above the largest queried threshold.” Preserve the 59 failures and diagnosis. |
| §§7.4–7.5, Tables 7–8 | Keep the disconnected test boundary and the original eleven Phase 11 statements. Separate 10K and 15A compiled scopes, 15B failed build and expected SMT verdicts. Never sum these into a count of complete theorems. |
| §§8–9 and §11 | Use Part V for attribution. A suitable conclusion is “Under the stated homogeneous model, credential retirement and honest-service downtime impose different constraints. We derive exact clean-start committee sizes for Regime 3 and an admissible-history minimax value for bounded detector errors. Their applicability requires independent evidence for the modeled authorities and transitions.” Avoid priority or deployment claims. |
| §§10.1–10.6, Tables 9–10 and references | Retain prior pinned commits and checksums. Add a separate snapshot for each later audit with commands and status. Do not attribute 15B results to the earlier workflow. Preserve outstanding DOI, log, source and protocol-evidence items. Integrate primary references from V and deduplicate against existing citations before renumbering. |

## Part VIII — Residual research obligations and release decision

| Outstanding matter | Effect on publication |
|---|---|
| Failed Phase 15B Lean build and incomplete formal model links | **Blocks a claim of machine-checked Phase 15B or end-to-end qualification.** A paper may state the failure and give the corrected paper proofs. Mechanize only the scope claimed. |
| Unsound selection rationale, age convention, site intersection, missing admissible-play quantifier, wrong Independent Set cutoff and unspecified input encoding in older records | **Blocks republication of those claims unchanged.** This document supplies replacements. Incorporation and independent review remain required before claiming the manuscript has been corrected. |
| Large-price sentinel, unvalidated widths, cutoff instrumentation and assertion-dependent checking | **Blocks a claim of unrestricted executable correctness.** Finite examples within validated ranges can be reported as such. |
| Original seven-campaign receipts, original F replay, A counter attribution, C/D provenance, omitted feedback windows, historical E traces, complete hosted replay and documentary DOI checks | **Blocks full reproducibility or independent-replication language.** Report partial evidence with scope. Do not invent missing records or infer a statistical guarantee. |
| Independence, world completeness, adversarial observability, fresh provisioning, actual verifier correspondence, cross-epoch consistency and operational availability | **Blocks deployment assurance.** Label all claims conditional. This audit undertook no production assessment. |
| External priority review, possible equivalent results under other terminology and independent checking of the new deductions | **Blocks definitive novelty or priority assertions.** Cite the closest work and submit the delimited statements for peer scrutiny. |
| Exact Regime 4 formulas for every $d\ge4$, full warm-start characterization, heterogeneous durations, restricted capture windows, arbitrary price-optimal maintenance, adaptive nonlinear leakage, quantum side information and richer detector games | Future research. Neither the clean-start bound nor the nonadaptive Shannon proof settles these variants. |
| General positive-budget asynchronous synthesis, fixed-parameter tractability of synthesis by $b$, approximation under equal domains and richer renewal costs | Future research. Supplied-schedule verification already has the parameterized obstruction in A1. No proof here settles these distinct optimization questions. |

**Decision for SOL.** Treat 01–04, 06–08 and 13 as the first correctness gates. Archive scoped evidence for 05 and 09–12 and reconcile the claim map in 14. A failed gate must retain its own status. This audit closes the principal paper-proof questions in the declared homogeneous model. It does not certify unimplemented corrections, confer publication priority or authorize a merge, manuscript edit or release.

*Design Top-Down. Verify Bottom-Up. Iterate Across.*
