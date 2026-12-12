# Structural and Temporal Resilience in Cryptographic Migration — Residual Cuts, Asset Exposure, and Conditional Correctness

**Author:** Don Michael Feeney Jr.  
**Manuscript DOI:** [10.5281/zenodo.25134613](https://doi.org/10.5281/zenodo.25134613)  
**Status:** Phase 9 audit revision. Four lemmas, fourteen theorems and eleven conditional principles. Twenty-five selected Lean declarations checked. Independent human peer review and implementation refinement remain open.  
**Computational baseline:** SDK v1.2.0 development source, Phase 8F closure commit d294012ce12edea48a73002c1ad43a965d4c0af3. The published v1.2.0 tag predates Phase 8F.

## Research purpose and proof discipline

The central result is the **Conditional Structural-Temporal Resilience Assessment Theorem (CSTRAT)**, proved in Section 9F under its explicit hypotheses. This document develops a deductive account of the finite declared model, its abstract assessment algorithms, and their exact/bounded outputs. It is not a proof of the security of Bitcoin, post-quantum cryptography, a deployed wallet, or every behavior of the Python package. The [scientific assessment](#scientific-originality-theoretical-significance-and-research-contributions) compares these results with prior work and reports an independent computational replay.

Evidence labels are independent:

- **Defined:** a mathematical definition or stipulated model hypothesis.
- **Registered:** a precise proof obligation, not yet proved in this document.
- **Deductively proved:** a complete written argument under listed hypotheses.
- **Computationally corroborated:** finite experiments, with recorded scope.
- **Machine-checked:** a specific formal statement has a kernel-checked proof, with toolchain, source and admitted axioms disclosed.

A result may have several labels. CI success cannot promote a registered theorem to deductively proved or machine-checked. A proof about an abstract recurrence is not a proof of Python refinement. Preserve counterexamples, changes of hypotheses, and stable identifiers. Do not silently replace a theorem after discovering a counterexample.

## Contents and development plan

| Phase | Section | Status |
|---|---|---|
| 9A | Definitions, axioms, theorem specification and foundational proofs | Defined / three results deductively proved |
| 9B | Structural resilience laws and proofs | Four additional theorems deductively proved |
| 9C | Temporal dynamics and conservation | Four additional results deductively proved |
| 9D | Adversarial optimization laws | Six additional theorems deductively proved; THM-011 hypothesis strengthened |
| 9E | Lean 4 machine-checked verification | 25 registered declarations kernel-checked; scoped coverage |
| 9F | Unified theorem, conditional principles and proof boundary | Written composition reviewed |
| Audit | [Scientific Originality, Theoretical Significance and Research Contributions](#scientific-originality-theoretical-significance-and-research-contributions) | Corrections, derivations, replay and literature comparison |

## 9A — Definitions and hypotheses

### CRV-DEF-001 — Finite typed dependency model

Let R be a nonempty finite set of initiating failure roots and C a finite set of components (possibly empty). Root and component identities are typed, even if their underlying names coincide. The root stratum map is

$$
\sigma:R\to\{\mathrm{math},\mathrm{prim},\mathrm{impl},\mathrm{infra},\mathrm{auth}\}.
$$

Let $I:C\to\mathcal P(R)\setminus\{\varnothing\}$ give the roots upon which each component depends. Let $D\subseteq R_{\mathrm{math}}\times R_{\mathrm{math}}$ be a directed binary reduction relation, with $R_{\mathrm{math}}=\sigma^{-1}(\mathrm{math})$.

The edge $(r,s)\in D$ means a failure of r entails a failure of s under the declared reduction assumption. The model permits cycles. It does not assume that shared dependency is transitive, that different root names imply physical independence, or that reductions are experimentally established cryptanalytic facts.

For $F\subseteq R$, define the reflexive-transitive reachability closure and compromised component set:

$$
\operatorname{cl}_D(F)=\{r\in R:\exists f\in F,\ fD^*r\},
\qquad
B(F)=\{c\in C:I(c)\cap\operatorname{cl}_D(F)\ne\varnothing\}.
$$

A root is charged once as an initiator; its reduction-induced failures are not charged separately. A component is compromised if at least one of its declared dependencies fails. This is an OR-incidence model, not a general component fault predicate. Joint-trigger reductions requiring multiple roots are outside this definition.

### CRV-DEF-002 — Adverse target families and authorization boundaries

A target family $\mathcal T\subseteq\mathcal P(C)\setminus\{\varnothing\}$ is finite; its individual targets are nonempty, but the family itself may be empty. Define

$$
\psi_{\mathcal T}(F)=1
\iff
\exists T\in\mathcal T:\ T\subseteq B(F).
$$

A target is a conjunction of compromised components; the family is a disjunction of targets. There is no requirement that the family be a minimal antichain. Governance and settlement have distinct families $\mathcal T_g,\mathcal T_s$. The modeled event "either boundary is compromised" has family $\mathcal T_g\cup\mathcal T_s$. This union does not describe a conjunction or prove non-bypassability. A comparison of different adverse events requires explicit event semantics.

### CRV-DEF-003 — Residual minimum initiating-root cut

For prior failures $F\subseteq R$ and admissible additional initiating roots $A\subseteq R$, let

$$
\kappa_{\mathcal T}(F;A)=
\min\{|X|:X\subseteq A\setminus F,\ \psi_{\mathcal T}(F\cup X)=1\},
\qquad \min\varnothing=+\infty.
$$

The objective has unit root costs. A finite cut has a feasible witness attaining its cardinality. Already-compromised targets have cut zero, and an empty target family has cut infinity. Infinity means no feasible compromise in this specified query, not perfect security. Unknown coverage is a distinct nonnumeric status, not infinity.

The residual set A for structural queries can be restricted independently of F. In the existing migration SDK, residual cut queries use A=R even when adversarial trajectory initiators are restricted. A failure budget limits the current initiating state, not the additional hypothetical cut query. Neither closure size nor additional-root cardinality is an attack probability.

### CRV-DEF-004 — Hitting-set representation

For any target $T\in\mathcal T$, define $T_F=T\setminus B(F)$ and

$$
H_F(c;A)=\{r\in A\setminus F:c\in B(\{r\})\}.
$$

The proposed dual query minimizes the number of selected roots that intersect every $H_F(c;A)$ for $c\in T_F$, then takes the minimum over T. The minimum over zero constraints is zero; an empty required hit set makes that target unreachable. The correspondence is not assumed: Section 9A.1 proves it using union-preserving reduction closure.

### CRV-DEF-005 — Fixed schedules and value-preserving lineage

Let $N\ge2$ be a finite number of stages indexed by $t=0,\ldots,N-1$, with nonnegative integer dwell times $h_t$ and $\sum_t h_t>0$. Stage zero is included in time/value exposure, but excluded from the minimum transition-stage cut objective.

Let U be a finite set of declared asset identities and $U_0^{\mathrm{init}}\subseteq U$ its initial cohort. Initial assets have no predecessors. All authorization and modeled confirmation indices are integers in $\{0,\ldots,N-1\}$. Every noninitial asset has exactly one distinct predecessor; a predecessor has at most one successor. Each successor has an authorization index a and either a confirmation index q with $a<q<N$, or no confirmation. Initial assets enter at stage zero; confirmed successors enter at q. Authorization requires a live predecessor and cannot precede its entry. An unconfirmed successor cannot itself serve as a predecessor.

Values $v:U\to\mathbb N_0$ are integer satoshis. Every transition preserves its predecessor's value. No splits, merges, fees, additions to the initial cohort, actual chain reorgs or exogenous value changes are modeled.

Let $\ell(u)$ be zero for initial assets, q for confirmed successors, and N otherwise. Let $e(u)$ be its successor's confirmation index if one exists, N otherwise. The live inventory, tracked value, pending value and confirmed flow are:

$$
U_t=\{u:\ell(u)\le t<e(u)\},\qquad V_t=\sum_{u\in U_t}v(u),
$$

$$
P_t=\sum_{\text{successors }w:\ a(w)\le t<\ell(w)}v(w),
\qquad Q_t=\sum_{\text{confirmed successors }w:\ \ell(w)=t}v(w).
$$

Here $\ell(w)=N$ denotes a successor still unconfirmed at the horizon. A successor with a later modeled confirmation is also pending between authorization and confirmation. $Q_t$ is a flow, not additional stock; successive transitions can count the same lineage's value repeatedly. Conservation, acyclicity and $P_t\le V_t$ are proved in 9C, not stipulated consequences.

Every stage has a governance target family $\mathcal G_t$. Every live asset u has a governance family $\mathcal G(u)\subseteq\mathcal G_t$ and settlement family $\mathcal S(u)$. Define:

$$
\mathcal T_{u,t}=\mathcal G(u)\cup\mathcal S(u),\qquad
\mathcal T_t=\mathcal G_t\cup\bigcup_{u\in U_t}\mathcal T_{u,t}.
$$

The graph, incidence, reductions, and schedule are fixed before the adversary acts. The target family may change across stages by declared confirmation or governance changes. This is not adaptive schedule optimization.

### CRV-DEF-006 — Admissible adversarial trajectories

Let $A_{\rm init}\subseteq R$ be the allowed initiating roots and $b\in\mathbb N_0$ a simultaneous failure budget. The finite state set is

$$
\mathcal F=\{F\subseteq A_{\rm init}:|F|\le b\},
$$

or, for an explicitly listed static profile, a declared subset of that set. An empty explicit set is unresolved. Every admitted state can be initial. For each incoming stage $t=1,\ldots,N-1$, define a transition relation $E_t\subseteq\mathcal F^2$.

Write $(F,F')$ for the edge from stage $t-1$ to t. Static: $F'=F$. Persistent: $F\subseteq F'$. Mobile: removal is permitted subject to the declared irreversibility flag and optional acquisition rate. Remediated: $F\setminus F'\subseteq L_t$, where $L_t$ is a declared allowed-removal set of infrastructure/authority roots. This is an assumption, not verified recovery.

For nonstatic profiles, when mathematical irreversibility is selected, $(F\setminus F')\cap R_{\rm math}=\varnothing$. When an acquisition limit $q_{\rm acq}\in\mathbb N_0$ is present, $|F'\setminus F|\le q_{\rm acq}$. Although the SDK documentation describes rates for mobile trajectories, the current implementation applies a supplied rate to any nonstatic mode; the specification follows that behavior. Static mode rejects a rate. All modeled states have self-loops at every transition stage.

$$
\mathscr A=\{(F_0,\ldots,F_{N-1})\in\mathcal F^N:
\forall t\in\{1,\ldots,N-1\},\ (F_{t-1},F_t)\in E_t\}.
$$

States are initiating sets, not closure states; irreversibility here constrains removal of initiating mathematical roots. It is not a claim that every reduction-induced failure persists independently when its initiator is removed. The admissible family is fixed and nonempty for numerical extrema. A trajectory has no probability weight.

### CRV-DEF-007 — Structural-temporal objectives

Fix a finite positive integer target cut $\tau$. For a stage and initiating state define

$$
k_t(F)=\kappa_{\mathcal T_t}(F;R),\qquad
k_{u,t}(F)=\kappa_{\mathcal T_{u,t}}(F;R).
$$

Define stage rewards

$$
d_t(F)=h_t\mathbf1[k_t(F)<\tau],\qquad
w_t(F)=h_t\sum_{u\in U_t}v(u)\mathbf1[k_{u,t}(F)<\tau].
$$

For nonempty $\mathscr A$ the three separate worst-case objectives are

$$
J_1=\min_{\alpha\in\mathscr A}\min_{1\le t<N}k_t(F_t),
$$

$$
J_2=\max_{\alpha\in\mathscr A}\sum_{t=0}^{N-1}d_t(F_t),
\qquad
J_3=\max_{\alpha\in\mathscr A}\sum_{t=0}^{N-1}w_t(F_t).
$$

Units: additional initiating roots, hours, satoshi-hours. J1 may equal positive infinity; J2 and J3 are finite. Separate extrema need not be simultaneously attained by one trajectory. J3 quantifies time-weighted modeled vulnerability, not expected theft, actual spendability or financial loss. Stage-wide governance exposure and output-specific exposure are different predicates; the latter alone contributes to J3.

### CRV-DEF-008 — Structural-temporal recurrence

For each reachable state f at stage zero set $L_0(f)=+\infty$, $H_0(f)=d_0(f)$ and $W_0(f)=w_0(f)$. Let $\operatorname{Pred}_t(f)$ be reachable previous states g satisfying $(g,f)\in E_t$. If this set is empty, omit f from the next reachable layer. Otherwise

$$
L_t(f)=\min_{g\in\operatorname{Pred}_t(f)}\min(L_{t-1}(g),k_t(f)),
$$

$$
H_t(f)=d_t(f)+\max_{g\in\operatorname{Pred}_t(f)}H_{t-1}(g),
\quad
W_t(f)=w_t(f)+\max_{g\in\operatorname{Pred}_t(f)}W_{t-1}(g).
$$

The abstract algorithm returns the minimum of the final L layer and maxima of final H and W layers, with an independently attaining predecessor chain for each objective. Phase 9C proves this by induction on prefixes and shows why one extremal value per reachable state suffices. The argument requires stage-local rewards and a sufficient transition state; hidden path-dependent resources invalidate the recurrence unless included in the state.

### CRV-DEF-009 — Goal-aware and robust strategy sets

Let S be a finite family of fixed schedules with matched root graph, initial asset identities, initial values and initial asset policies, initial stage governance, scope, assumptions, threshold and dwell clock. For ordinary strategy comparison the adversary is also fixed. Replacement policies and confirmation events may differ. Specify one common terminal goal (governance and settlement target families) per initial lineage. Compare the final live representative's normalized target families by exact set equality, not logical equivalence or verified operational authorization.

$$
G(s)=\sum_{u\in U_0^{\rm init}}v(u)\,
\mathbf1[\text{terminal representative of }u\text{ does not match its goal}].
$$

The objective vector is $z(s)=(-J_1,J_2,J_3)$; the goal-aware vector appends G. Negative infinity is permitted in the first coordinate only. On the evaluable subset K of S, define strict dominance by $x\prec y$ iff all coordinates of x are no greater than y and at least one is smaller. Return every identity s in K with no dominator in K; tied identities remain distinct.

For a nonempty finite collection of declared adversarial scenarios $\mathscr Q$, evaluate the same S under each scenario. For strategies evaluable under every scenario, let

$$
R_1(s)=\min_{a\in\mathscr Q}J_1(s,a),\quad
R_2(s)=\max_{a\in\mathscr Q}J_2(s,a),\quad
R_3(s)=\max_{a\in\mathscr Q}J_3(s,a).
$$

Robust frontiers use $(-R_1,R_2,R_3)$ and its goal-aware extension. These are coordinatewise envelopes, not necessarily jointly attainable, nor necessarily the intersection of individual scenario frontiers. No score weighting or probabilities are implied. A strategy with an unknown scenario cannot receive a complete numerical robust envelope.

### CRV-HYP-001 — Scope, completeness and computation hypotheses

All theorem statements below are conditional on the relevant definitions and the following hypotheses:

| ID | Hypothesis |
|---|---|
| H1 | Finite typed model, valid references, nonempty component incidence and nonempty individual targets. Binary declared reductions are fixed; unit initiating-root cost. |
| H2 | Declared target families represent the specified modeled event. Any composite union is a disjunction. No physical independence or non-bypassability is inferred from identifiers. |
| H3 | Valid finite, value-preserving one-to-one lineage and fixed schedule; stage-local policies; nonnegative integer value and dwell. |
| H4 | Finite nonempty admissible trajectory family, Markov transition semantics on the sufficient declared state. For the edge-inclusion characterization, all states initially available and every self-loop present. |
| H5 | Complete declared dependency, route and asset coverage; zero unresolved stage value for exact full-horizon metrics. Completeness is a model declaration, not authenticated truth. |
| H6 | For algorithm correspondence, arithmetic and exact search succeed without resource truncation. Bounded structural queries are treated separately. |
| H7 | Matched comparisons preserve the relevant graph, schedule, initial cohort, clock, threshold and semantics, except for the explicitly identified intervention. |

For declared completion families (Phase 8D), each model is a fixed alternative extension satisfying the catalog and incidence constraints, not a proof that the actual graph belongs to the family. Conditional extrema only quantify over enumerated members. Do not infer full-horizon migration extrema from a structural cut interval alone. Content digest agreement, evidence freshness and conflicts do not establish architectural truth or source authentication.

Unknown dependency/route/asset coverage, nonzero unresolved asset value or empty admissible states block exact migration metrics. A bounded cut has a feasible upper witness and a lower bound certified by completed search layers; not all bounded results are exact. Rejected inputs or resource-limit errors are not numerical assessments. The abstract theorem is not limited by the concrete SDK caps, but any implementation correspondence claim must restrict its domain to successful accepted inputs and the actual algorithm branch. Current SDK exact migration limits include eight roots, 64 failure states and 2,000,000 conservative cut-work units; structural schema allows 24 roots and the larger-search branch caps examined combinations at 2,048. These are implementation limits, not mathematical axioms.

### 9A.1 — Foundational deductive proofs: reduction closure and residual-cut equivalence

**Evidence status.** These are deductive results under DEF-001–004 and H1. Section 9E specifies the relational statements checked in Lean and what remains outside that translation.

#### CRV-LEM-001 — Union-preserving reduction closure and blast radius

**Hypotheses.** Let R, C, I, D be as in DEF-001. Let $D^*$ be reflexive-transitive reachability; no acyclicity assumption is needed.

**Statement.** The closure operator is extensive, monotone and idempotent. For every indexed family $(F_j)_{j\in J}$ of subsets of R, including the empty family,

$$
\operatorname{cl}_D\left(\bigcup_{j\in J}F_j\right)
=\bigcup_{j\in J}\operatorname{cl}_D(F_j),
\qquad
B\left(\bigcup_{j\in J}F_j\right)=\bigcup_{j\in J}B(F_j).
$$

**Proof.** Reflexivity of $D^*$ gives $F\subseteq\operatorname{cl}_D(F)$. If $F\subseteq G$, every reachability witness originating in F also originates in G, proving monotonicity. If $r\in\operatorname{cl}_D(\operatorname{cl}_D(F))$, there are $f\in F$ and $s\in R$ with $fD^*s$ and $sD^*r$. Transitivity yields $fD^*r$, so $r\in\operatorname{cl}_D(F)$. Extensivity gives the reverse inclusion, proving idempotence.

For arbitrary unions, membership of r in the left-hand closure is equivalent to existence of some $f\in\bigcup_jF_j$ with $fD^*r$. Such an f belongs to at least one $F_j$, and conversely any reachability witness from an $F_j$ is a witness from the union. This proves the closure equality, including the empty case, for which no witness exists.

For a component c, membership in the blast radius of the union is equivalent to

$$
I(c)\cap\bigcup_{j\in J}\operatorname{cl}_D(F_j)\ne\varnothing.
$$

This holds iff there exists j with $I(c)\cap\operatorname{cl}_D(F_j)\ne\varnothing$, exactly membership in the union of blast radii. Hence both equalities hold. In particular,

$$
B(F\cup X)=B(F)\cup\bigcup_{r\in X}B(\{r\}).
$$

The proof uses the binary reachability relation and OR-incidence definition; it does not require or imply transitivity of shared dependencies. $\square$

#### CRV-LEM-002 — Residual hitting-set feasibility correspondence

**Hypotheses.** DEF-001–004 and CRV-LEM-001. Fix prior failures $F\subseteq R$, allowed additional roots $A\subseteq R$, a target $T\in\mathcal T$, and candidate initiators $X\subseteq A\setminus F$.

**Statement.**

$$
T\subseteq B(F\cup X)
\iff
\forall c\in T\setminus B(F): X\cap H_F(c;A)\ne\varnothing.
$$

**Proof.** Suppose $T\subseteq B(F\cup X)$. Take any $c\in T\setminus B(F)$. By CRV-LEM-001, c must belong to $B(\{r\})$ for some $r\in X$, since c is not in $B(F)$. Because $X\subseteq A\setminus F$, this r lies in $H_F(c;A)$, and thus the required intersection is nonempty.

Conversely, suppose every required intersection is nonempty. Each c in $T\setminus B(F)$ therefore lies in $B(\{r\})$ for some $r\in X$. CRV-LEM-001 places every such c in $B(F\cup X)$. The remaining components of T lie in $B(F)$ and hence also in $B(F\cup X)$. Together these give $T\subseteq B(F\cup X)$.

When $T\setminus B(F)=\varnothing$, the universal condition is vacuously true, including for $X=\varnothing$. If a required hit set is empty, neither side is satisfiable for any allowed X. $\square$

#### CRV-THM-001 — Residual minimum-cut / minimum hitting-set equivalence

**Hypotheses.** DEF-001–004, H1 and CRV-LEM-002. All initiating roots have unit cardinality cost. The family $\mathcal T$ may be empty.

For each target define the extended hitting-set minimum

$$
m_T(F;A)=\min\left\{
|X|: X\subseteq A\setminus F,\ 
\forall c\in T\setminus B(F),\ X\cap H_F(c;A)\ne\varnothing
\right\}.
$$

The minimum of an empty feasible family is $+\infty$.

**Theorem.**

$$
\boxed{\kappa_{\mathcal T}(F;A)=\min_{T\in\mathcal T}m_T(F;A).}
$$

Moreover, if the cut is finite, an additional-root set of that minimum size is feasible for the original compromise predicate. The minimum witnesses of the two formulations, considered across all alternative targets, coincide.

**Proof.** For each target T let $\mathcal X_T$ be the family of allowed additional-root sets satisfying the residual hitting-set constraints, and let

$$
\mathcal X=\{X\subseteq A\setminus F:\psi_{\mathcal T}(F\cup X)=1\}.
$$

DEF-002 and CRV-LEM-002 give, for every allowed X,

$$
X\in\mathcal X
\iff\exists T\in\mathcal T:\ T\subseteq B(F\cup X)
\iff\exists T\in\mathcal T:\ X\in\mathcal X_T.
$$

Therefore $\mathcal X=\bigcup_{T\in\mathcal T}\mathcal X_T$.

If $\mathcal X$ is empty, every $\mathcal X_T$ is empty (or there are no targets), and both sides of the asserted equality are infinity. Otherwise, finiteness of R implies finiteness of the nonempty feasible family. Choose $X^*\in\mathcal X$ with minimum cardinality k. Some target $T^*$ satisfies $X^*\in\mathcal X_{T^*}$, so $m_{T^*}(F;A)\le k$. Conversely, every member of every $\mathcal X_T$ belongs to $\mathcal X$, and therefore every finite $m_T(F;A)$ is at least k. The minimum over targets is exactly k.

The same feasible-family equality proves the witness assertion: the cardinality-k members of $\mathcal X$ are exactly the cardinality-k members of the union of the hitting-set families. No larger set can be a minimum witness in the original problem. This establishes the theorem. $\square$

**Boundary checks.** If some target is already compromised, its residual constraint family is empty and $X=\varnothing$ attains cut zero. If no target is reachable with the allowed roots, the cut is infinity, not a numerical measurement of physical security. An empty target family is a distinct instance of infinity. Unknown model coverage is not one of these mathematical infinity cases; the theorem is about the specified graph and target family.

**Why the binary/OR hypotheses matter.** As a countermodel outside DEF-001, take roots a, b, z; a single component c depending on z; no prior failures; allowed initiators $\{a,b\}$; target $\{c\}$. Replace binary reduction closure with a joint-trigger rule in which z fails only when both a and b initiate. Neither singleton compromises c, but the pair does. The original minimum is 2 while the singleton-derived hit set is empty and the dual minimum is infinity. Thus the theorem cannot be extended to arbitrary synergistic compromise rules by merely retaining the same singleton hitting-set construction.

**Implementation correspondence.** The definitions correspond to [HypergraphSpec and solve_min_cut_id_mhs](appendix_bcd_validation_engine.py), including residual candidate roots, single-root footprints and disjunctive target handling. The proof establishes mathematical equivalence of the two optimization formulations. The cardinality-layer enumeration, pruning and bounded search are proved separately in 9B; implementation refinement remains outside the proof. The underlying closure and hitting-set principles are established mathematics, not a claim of novel general combinatorial theory.

## 9B — Structural resilience laws and proofs

**Status:** All registered structural obligations LEM-001–002 and THM-001–005 have written deductive proofs (the first three in 9A.1). These concern the defined abstract model and the specified search procedures; selected formal coverage is recorded in 9E, and external mathematical review remains pending.

### CRV-THM-002 — Correctness of exact cardinality-layer search

**Hypotheses.** DEF-001–004, H1, H6 and LEM-001–002 / THM-001. Fix R, C, D, I, F, A and the finite target family. Arithmetic and enumeration are exact and complete.

Define the usable set $U=A\setminus F$, the residual targets $T_F=T\setminus B(F)$, the relevant components $C_*=\bigcup_{T\in\mathcal T}T_F$ and the reduced candidate universe

$$
U_*=\{r\in U:B(\{r\})\cap C_*\ne\varnothing\}.
$$

**Statement.** First return infinity for an empty target family, or zero with empty witness if any target is already compromised. Otherwise enumerate subsets of $U_*$ in increasing cardinality, accepting X precisely when some $T_F\subseteq\bigcup_{r\in X}B(\{r\})$. Return the first successful cardinality k and its accepted witnesses; if all layers fail, return infinity. This procedure returns the exact residual cut. If every candidate of the first successful layer is examined, it returns all minimum witnesses.

**Proof.** The two initial cases follow from DEF-002–003. In the remaining case every residual target is nonempty and no empty candidate succeeds. For any feasible $X\subseteq U$, set $Y=X\cap U_*$. Choose a target T compromised by X. Every $c\in T_F$ belongs to some singleton footprint of a root in X by LEM-002. That root intersects $C_*$ and therefore belongs to Y. Consequently Y still compromises T, with $|Y|\le |X|$. Conversely, every feasible subset of $U_*$ is an allowed subset of U. Thus restricting the search does not change the minimum or turn an infeasible query into a feasible one. In fact, any finite minimum witness X must already be contained in $U_*$, since otherwise Y is a strictly smaller feasible set.

The acceptance test is equivalent to compromise by LEM-001–002. Finiteness guarantees that the cardinality layers partition the finite power set of $U_*$. If the first successful layer is k, no smaller feasible subset exists and every accepted subset in this layer has size k. By the universe reduction, k is also the unrestricted residual minimum. Exhausting the entire successful layer returns every minimum witness, including ties. If no layer succeeds, there is no feasible subset of $U_*$ and hence none of U; the minimum is infinity. This proves correctness and termination of the specified finite exact algorithm. $\square$

**Code correspondence.** The frozen [solve_min_cut_id_mhs](appendix_bcd_validation_engine.py) computes the same usable roots, residual targets, singleton footprints and relevance filter; it returns the entire first successful layer. Its internal None represents positive infinity. This argument establishes the mathematical correctness of the algorithm as specified, not a proof of every Python execution, alternative branch-and-bound solver, parser or runtime dependency. Truncated enumeration cannot invoke the exhaustive-failure conclusion.

### CRV-THM-003 — Structural and residual-cut monotonicity

**Hypotheses.** DEF-001–004, H1, H7 and LEM-001. Compare queries for the same adverse event, with fixed component/root universe and unit costs unless the statement explicitly changes the allowed or prior set. Write $\kappa_{I,D,\mathcal T}(F;A)$ for the cut.

**Statement.** Each of the following changes, considered separately with other parameters fixed, is nonincreasing in residual cut, in the ordered extended naturals:

$$
\begin{aligned}
I(c)\subseteq I'(c)\ \forall c,\quad D\subseteq D'
&\Longrightarrow \kappa_{I',D',\mathcal T}(F;A)\le\kappa_{I,D,\mathcal T}(F;A),\\
A\subseteq A' &\Longrightarrow \kappa_{\mathcal T}(F;A')\le\kappa_{\mathcal T}(F;A),\\
F\subseteq F' &\Longrightarrow \kappa_{\mathcal T}(F';A)\le\kappa_{\mathcal T}(F;A).
\end{aligned}
$$

The first statement includes incidence-only and reduction-only changes.

**Proof.** For the first inequality, every D-path is also a D'-path. For every initiating set Y, $\operatorname{cl}_D(Y)\subseteq\operatorname{cl}_{D'}(Y)$. Incidence inclusion therefore yields $B_{I,D}(Y)\subseteq B_{I',D'}(Y)$. Every originally feasible X remains feasible with the same cardinality, so minimizing over the enlarged feasible family cannot increase the cut. If the old family is empty, the inequality holds because the old cut is infinity.

For the second inequality, $A\setminus F\subseteq A'\setminus F$, so each original candidate and its compromise predicate are preserved. The same minimum argument applies.

For the third inequality, simply invoking inclusion of candidate families would be incorrect, since the admissible additional set may shrink. Instead take any old feasible X and set $Y=X\setminus F'$. Then $Y\subseteq A\setminus F'$ and $F\cup X\subseteq F'\cup Y$. Monotonicity of closure and blast radius (LEM-001) gives $\psi_{\mathcal T}(F'\cup Y)=1$. Also $|Y|\le|X|$. Taking an old minimum witness establishes the inequality when finite; infinity is again immediate. This proves all three statements, including zero and infinity. $\square$

**Equality and strictness.** Added incidence may be redundant or may affect only components outside every target, so strict decrease is not guaranteed. In a simple disjoint-root target $\{c_1,c_2\}$ with $I(c_1)=\{a\}, I(c_2)=\{b\}$, the cut is two at F empty and A=R. Adding a to the second incidence makes the cut one. By contrast, adding an unrelated component dependency leaves the cut unchanged. Phase 8F observed strict governance-cut decreases in 27 of 40 matched pairs; that count corroborates the scoped inequality, not a probability of decrease for deployed architectures.

**Boundary.** The comparison cannot be carried over unchanged when the target changes. For instance, with $I(c_1)=\{a\}, I(c_2)=\{b\}, I(c_3)=\{d\}$, a target $\{c_1\}$ has cut one. With the root universe $R=\{a,b,d,e\}$ held fixed and e initially unused, add e to $I(c_3)$ and replace the adverse target by $\{c_1,c_2\}$: the new cut is two despite added incidence. Identical targets suffice. More generally, preservation of every previously true compromise predicate at each candidate suffices. Nor does this theorem compare availability, costs with changing weights, or actual compromise probability.

### CRV-THM-004 — Disjunctive boundary minimum and settlement invariance

**Hypotheses.** DEF-001–003, H1–H2; the two families use the same F, A and graph. For the invariance clause the comparison preserves the direct settlement target family $\mathcal T_s$ and the compromised component projection on $C_s=\bigcup_{T\in\mathcal T_s}T$ for every relevant initiating set $F\cup X$, $X\subseteq A\setminus F$.

**Statement.**

$$
\kappa_{\mathcal T_g\cup\mathcal T_s}(F;A)
=\min\{\kappa_{\mathcal T_g}(F;A),\kappa_{\mathcal T_s}(F;A)\}.
$$

If $B(F\cup X)\cap C_s=B'(F\cup X)\cap C_s$ for all allowed candidates X and the settlement targets are unchanged, then

$$
\kappa'_{\mathcal T_s}(F;A)=\kappa_{\mathcal T_s}(F;A).
$$

In particular, changing only governance target declarations preserves the settlement cut. Incidence changes confined to components outside $C_s$, with fixed roots, reduction relation and candidate sets, also satisfy the sufficient projection condition.

**Proof.** By DEF-002 the combined predicate is the logical OR of the two separate predicates. Let $\mathcal X_g$ and $\mathcal X_s$ be their feasible additional-root families. The union predicate is satisfied exactly by $\mathcal X_g\cup\mathcal X_s$. The minimum cardinality on a union of finite families is the lesser of their minima: every union member belongs to at least one family, and if either minimum is finite its attaining member belongs to the union. If both families are empty, the union is empty. This proves the first equality with the stated infinity convention.

For invariance, every settlement target is contained in $C_s$. Whether it is a subset of the blast radius depends only on the blast-radius intersection with $C_s$. Under the projection condition each candidate X has exactly the same settlement predicate before and after the change. The feasible additional-root families are therefore identical, and their minima and minimum witnesses coincide, including infeasibility. With fixed reductions, root universe and allowed/prior sets, changing incidence outside $C_s$ does not change any component membership inside $C_s$, proving the stated sufficient special case. $\square$

**Corollary (settlement ceiling).** For the declared disjunctive composite outcome, $\kappa_{\rm composite}\le\kappa_{\rm settlement}$, independently of governance-cut magnitude. A settlement cut of one therefore caps the composite cut at one; it equals one only if the governance cut is at least one. The relationship is not a claim that a stronger governance system is useless: it concerns the modeled adverse disjunction, not prevention of every attack.

**Counterexamples to stronger claims.** With empty prior failures, all roots allowed and no reductions, let two components depend solely on distinct roots and form separate singleton governance and settlement targets. Then both individual cuts are one. Their OR cut is one, whereas requiring both compromises is cut two. The union operation cannot represent that conjunctive adverse event. Also, a change described as governance hardening may alter a shared root or mathematical reduction reaching settlement components. For a settlement target consisting of two components with separate mathematical roots a,b, adding the reduction a to b lowers its cut from two to one. Thus a governance label is not sufficient to guarantee the settlement projection hypothesis.

### CRV-THM-005 — Sound bounded cut and conditional completion-family intervals

**Hypotheses.** DEF-001–004, H1, LEM-001–002 and THM-001–002. A finite fixed graph and query with exact set operations, and a cardinality-layer search whose early return is governed by a nonnegative integer combination budget. For completion-family results, the nonempty explicitly declared family contains individually valid models with sound extended-real cut bounds for the same specified outcome. No assumption of actual architecture membership is made.

**Statement, part A.** The following bounded algorithm returns either an exact zero/infinity result, a finite exact cut, or a finite sound interval $[L,U]$ with an allowed feasible witness of cardinality U. A finite bound is reported as exact when $L=U$; otherwise no exactness is certified.

**Algorithm and proof.** Handle empty target family and already-compromised target as in THM-002. Remove irrelevant roots; write $P_r=B(\{r\})\cap C_*$ for each remaining root. A residual target is reachable precisely when $T_F\subseteq\bigcup_{r\in U_*}P_r$: necessity follows from inclusion of every candidate's footprint in that union, sufficiency by selecting all roots in $U_*$. Hence if none is reachable, infinity is exact.

For each reachable target start with its full residual component set M and an empty chosen set. While M is nonempty, select a root whose footprint has maximum intersection cardinality with M, and remove its covered components. At least one root covers some component of M by reachability. Therefore the greedy procedure removes at least one component on each iteration. It terminates, and previously selected roots cannot be chosen again while M is nonempty, since their intersections with M are now empty. The selected roots are distinct allowed initiators and their union of footprints covers the target. Choosing the shortest of these greedy witnesses yields a feasible witness W with size $u=|W|\ge1$. By THM-001, $\kappa\le u$.

Now enumerate all combinations at cardinalities $1,2,\ldots,u-1$ in order, testing coverage of every reachable target. The irrelevance reduction and rejection of unreachable targets preserve all minimum witnesses. At the beginning of a layer k, every smaller layer has been completely rejected (including zero), so $\kappa\ge k$. This invariant continues to hold during any partial examination of layer k. Three outcomes are possible:

1. If a candidate in layer k succeeds, it gives $\kappa\le k$, so $\kappa=k$ and the candidate is an exact witness.
2. If the combination budget is exhausted before examining a candidate in layer k, the invariant and greedy witness give $k\le\kappa\le u$. Return $[k,u]$ with W. In particular, do not advance the lower bound to k+1 unless the entire layer k is rejected.
3. If every layer below u completes without success, then $\kappa\ge u$. Together with the feasible witness, $\kappa=u$.

These cases are exhaustive and the loop is finite, establishing soundness including an early exit at a layer boundary. The bounded branch is not required to enumerate all tied minimum witnesses. The greedy upper witness alone does not certify optimality. $\square$

**Code correspondence.** [bounded_cut](src/crv/_structure.py) uses exact enumeration for at most eight usable roots and, otherwise, component bit masks, reachable targets, greedy upper witnesses, and cardinality-ordered enumeration with SEARCH_LIMIT=2,048. The bit-mask union operation represents set union on residual components. Its budget check precedes evaluation of a candidate, matching case 2. The theorem does not assert that every accepted larger model yields an exact cut or that the fixed budget is universally sufficient. Unknown/out-of-scope coverage is not a numeric interval. Phase 8F's known-cut scaling controls returned [4,4], [8,8], [6,12], [4,16], [4,20], [3,24] for 4,8,12,16,20,24 roots, respectively.

**Statement, part B (finite completion-family extrema).** For every declared model $m\in\mathcal M$ suppose $l_m\le k_m\le u_m$, where $k_m$ is its true modeled cut. Define $k_-=\min_m k_m$ and $k_+=\max_m k_m$. Then

$$
\boxed{
\min_m l_m\le k_-\le\min_m u_m,\qquad
\max_m l_m\le k_+\le\max_m u_m.
}
$$

Consequently $[\min_m l_m,\max_m u_m]$ encloses all modeled cuts. If both respective endpoint pairs coincide, the two extrema are certified exact. For a finite budget b, $\max_m u_m\le b$ certifies all modeled cuts at most b; $\min_m l_m>b$ certifies all modeled cuts exceed b.

**Proof.** Pointwise order is preserved by minimum and maximum over a common nonempty finite index set. Apply this to $l_m\le k_m\le u_m$. More explicitly, the smallest lower bound is at most each true cut, and the model attaining the smallest upper bound has true cut no greater than that bound, proving the minimum inequalities. The model attaining the largest lower bound has true cut at least that bound, and every true cut is at most the largest upper bound, proving the maximum inequalities. Attainment of the extrema follows from finiteness and nonemptiness even when some values are infinity. Equal endpoints squeeze the respective true extremum to that value. The two budget implications follow by transitivity for every model. $\square$

**Interpretation.** The interval is conditional on the explicitly enumerated family and fixed target semantics. Failure to certify either budget implication is mixed or unresolved, not proof of heterogeneous cuts. For example, two intervals [1,3] at budget two could both conceal the same true cut two or could conceal cuts one and three. These interval bounds alone cannot distinguish those cases. Exact extrema do not establish that every individual cut is exact or that the true deployed architecture belongs to the family. The argument corresponds to [assess_family](src/crv/_dependency_completion.py); deadline or resource failure is a rejection, not a successful bound. Nested-family refinement (THM-013) is a separate later result.

### 9B structural proof audit

| Obligation | Deductive status | Boundary |
|---|---|---|
| CRV-LEM-001–002 | Proved in 9A.1 | Binary reachability and OR-incidence |
| CRV-THM-001 | Proved in 9A.1 | Residual hitting-set equivalence |
| CRV-THM-002 | Proved above | Completed exact cardinality search; no truncation |
| CRV-THM-003 | Proved above | Matched event, fixed query semantics, stated interventions |
| CRV-THM-004 | Proved above | Disjunctive event; fixed settlement projection for invariance |
| CRV-THM-005 | Proved above | Certified search interval; finite nonempty declared model family |

The structural results support the migration proofs in 9C. Section 9E distinguishes the checked proof components from the written algorithm proofs.

## 9C — Temporal dynamics and conservation

**Status:** CRV-LEM-003–004 and CRV-THM-006–007 are deductively proved below. These proofs establish the lineage invariants and the correctness of the abstract finite-state recurrence. They rely on the exact structural cuts proved in 9A.1–9B. They do not establish a full refinement proof of the Python implementation or verified operational settlement.

### CRV-LEM-003 — Acyclic lineage and unique live representation

**Hypotheses.** DEF-005 and H3. Initial assets have no predecessor. Every noninitial asset has one distinct predecessor, every predecessor has at most one successor, and all authorization indices satisfy $0\le a<N$. For an edge $u\to w$, the predecessor is initial or confirmed and live at authorization, with $\ell(u)\le a(w)$; if w confirms, $a(w)<\ell(w)<N$, otherwise $\ell(w)=N$. A pending asset cannot be a predecessor.

**Statement.** The lineage relation is a disjoint union of finite directed paths rooted in initial assets. Along every edge $u\to w$, $\ell(u)<\ell(w)$. For every initial identity x and every stage $0\le t<N$, its path contains exactly one live asset. The mapping from initial assets to live representatives is a bijection onto $U_t$.

**Proof.** For every edge $u\to w$, the stated authorization constraint gives $\ell(u)\le a(w)$. For confirmed w, $a(w)<\ell(w)$; for pending w, $a(w)<N=\ell(w)$. Thus $\ell(u)<\ell(w)$ in either case. A directed cycle would imply a strict chain of inequalities returning to its starting entry index, which is impossible.

Every noninitial vertex has exactly one incoming edge and each vertex has at most one outgoing edge. Following predecessors in the finite acyclic graph must terminate at a vertex with no predecessor, which is an initial asset. Following successors from that initial vertex yields a single path. Unique predecessors and successors rule out merges and splits, so distinct initial paths cannot intersect. This also covers an empty inventory, which has no paths.

For a given path $x=u_0\to u_1\to\cdots\to u_j$, let the entry indices be $0=\ell(u_0)<\ell(u_1)<\cdots<\ell(u_j)\le N$. For every nonterminal member, its exit index equals its successor's entry index: this is the declared confirmation index if confirmed, and N if pending. The terminal member has exit index N. A pending terminal member has interval $[N,N)$, which contains no modeled stage.

The intervals $[\ell(u_i),e(u_i))$ therefore partition $[0,N)$, ignoring an empty terminal interval. They are consecutive, nonoverlapping and cover the horizon. Each stage has exactly one live representative of the path, including its confirmation boundary (the predecessor exits precisely when the confirmed successor enters). Taking this unique representative on each of the disjoint paths gives an injective and surjective map from the initial cohort onto $U_t$. $\square$

**Boundary.** Counting a predecessor and its confirmed successor as simultaneously live at the confirmation index would violate the half-open interval definition. Allowing a pending successor to become a predecessor, permitting noncausal confirmation, or allowing multiple successors without additional accounting invalidates this proof.

### CRV-THM-006 — Conservation of modeled lineage value and pending-stock accounting

**Hypotheses.** DEF-005, H3 and LEM-003. Values are nonnegative integers and every edge preserves value. Define the initial tracked value $V_*=\sum_{x\in U_0^{\rm init}}v(x)$.

**Statement.** For every modeled stage $0\le t<N$,

$$
\boxed{V_t=V_*,\qquad 0\le P_t\le V_t.}
$$

The live output count is constant and equals the initial cohort size. Pending stock is counted within tracked value, not in addition to it. Confirmed flow $Q_t$ is the value of distinct predecessors replaced at stage t, and $0\le Q_t\le V_*$ for each t. Its cumulative sum counts value per confirmed transition and may exceed $V_*$.

**Proof.** Let $\rho_t(x)$ be the unique live representative of the initial identity x supplied by LEM-003. Edge-by-edge preservation gives $v(\rho_t(x))=v(x)$ by induction along each path, including paths containing no transitions. The bijection then yields

$$
V_t=\sum_{u\in U_t}v(u)=\sum_{x\in U_0^{\rm init}}v(\rho_t(x))
=\sum_{x\in U_0^{\rm init}}v(x)=V_*.
$$

The same bijection proves the live-count equality.

Take any successor w counted in $P_t$, so $a(w)\le t<\ell(w)$. Its predecessor u has $\ell(u)\le a(w)\le t$, and $e(u)=\ell(w)>t$. Thus u is live at t. The map from pending successors to their predecessors is injective, since each predecessor has at most one successor. By value preservation and nonnegativity, the sum of values over the pending successors equals the sum over this subset of live predecessors and lies between zero and $V_t$. This proves the pending inequality.

For $t\ge1$, if w confirms at t, its predecessor has $\ell(u)\le a(w)<t=e(u)$. The indices are integers, so u is live at $t-1$. Distinct successors confirmed at t have distinct predecessors, and the successor value equals predecessor value. Consequently $Q_t$ is the sum of values over a subset of $U_{t-1}$, implying $0\le Q_t\le V_*$. No successor can confirm at stage zero, hence $Q_0=0$. Summing $Q_t$ over t counts each confirmed transition once, rather than each initial lineage once. $\square$

**Corollary (pending ledger balance).** Let $A_t=\sum_{w:a(w)=t}v(w)$, summing over declared successors authorized at stage t. Put $P_{-1}=0$. Since authorization strictly precedes confirmation, each authorization introduces its value into pending stock and each modeled confirmation removes that same value. By the indicator identity

$$
\mathbf1[a(w)\le t<\ell(w)]-\mathbf1[a(w)\le t-1<\ell(w)]
=\mathbf1[a(w)=t]-\mathbf1[\ell(w)=t],
$$

summing over successors gives

$$
P_t=P_{t-1}+A_t-Q_t.
$$

This holds also for stage zero, where there is no confirmed successor, and for unconfirmed successors whose entry index N is outside the horizon. Therefore the final pending stock is precisely the sum of values of unconfirmed successors, equivalently the sum of their live predecessors' values. This identity follows from the definitions; it introduces no new SDK field or transaction capability.

**Illustrative ledger.** A single 100-satoshi lineage is authorized at stage 0, replaced at stage 1, authorized again at stage 1 and replaced again at stage 2. The predecessor and successor at each confirmation are distinct identities with equal value.

| Stage | Tracked value | New authorization flow | Pending value | Confirmed flow |
|---:|---:|---:|---:|---:|
| 0 | 100 | 100 | 100 | 0 |
| 1 | 100 | 100 | 100 | 100 |
| 2 | 100 | 0 | 0 | 100 |

Cumulative confirmation flow is 200 satoshis while tracked value is 100 at every stage. Adding confirmed flow or pending value to tracked stock would double-count the lineage.

**Boundary.** A fee-bearing transition from value 100 to 99 invalidates the value-preserving hypothesis; conservation then requires an explicit fee sink or a different accounting model. Splits, merges, reorgs and exogenous flows are outside DEF-005. Unresolved inventory value is not silently identified with tracked value. The proof establishes conservation of the declared initial cohort even when a separate unresolved quantity is present, but H5 is required for exact full-horizon exposure metrics. This is modeled accounting, not a proof of monetary conservation across the actual Bitcoin network.

### CRV-LEM-004 — Exact reachable-prefix extrema with independent witnesses

**Hypotheses.** DEF-006–008, H4, and exact stage rewards from the structural model. All states allowed initially are those of the declared state set. For each stage the next-state predicate depends only on the incoming stage and the previous and next state. The schedule and stage rewards are fixed, finite except for permitted positive-infinite cut values, and independent of the prior path except through its current state. No hidden cumulative constraint is permitted.

For state f at stage t define the feasible prefix family

$$
\mathscr P_t(f)=\{(F_0,\ldots,F_t):F_i\in\mathcal F,\ F_t=f,\
(F_{i-1},F_i)\in E_i\ \forall\,1\le i\le t\}.
$$

A state is reachable at t iff this family is nonempty. For prefix p define

$$
l(p)=\min_{1\le i\le t}k_i(F_i),\quad
h(p)=\sum_{i=0}^t d_i(F_i),\quad
w(p)=\sum_{i=0}^t w_i(F_i),
$$

with $\min\varnothing=+\infty$ for t=0. The symbol $w(p)$ denotes a prefix total, while $w_i$ is the stage reward.

**Statement.** The recurrence of DEF-008 stores precisely the reachable states. For every such state,

$$
L_t(f)=\min_{p\in\mathscr P_t(f)}l(p),\quad
H_t(f)=\max_{p\in\mathscr P_t(f)}h(p),\quad
W_t(f)=\max_{p\in\mathscr P_t(f)}w(p).
$$

Each stored extremum is attained by its own feasible prefix, recoverable by retaining a minimizing or maximizing predecessor and that predecessor's corresponding witness. This includes infinite L values.

**Proof by induction on t.** At t=0, every admitted state f has exactly one length-one prefix (f). Its transition-stage minimum is infinity and its exposure sums are $d_0(f)$ and $w_0(f)$. DEF-008 initializes exactly those values with witness (f). No inadmissible state is initialized.

Assume the statement at stage $t-1$. The sufficient-state transition hypothesis gives the exact decomposition

$$
\mathscr P_t(f)=\bigcup_{g\in\operatorname{Pred}_t(f)}
\{p\mathbin{\Vert} f:p\in\mathscr P_{t-1}(g)\},
$$

where $\Vert$ appends a state. Each feasible prefix ending in f has a unique penultimate state g and hence occurs on the right. Conversely any right-hand prefix extends by a permitted edge and is feasible; no other historical condition can prohibit the extension under the hypotheses. If the predecessor set is empty then the prefix family is empty, so omitting f is correct. Otherwise the union is finite and nonempty.

For fixed g, appending f transforms the prefix objectives by

$$
l(p\Vert f)=\min(l(p),k_t(f)),\quad
h(p\Vert f)=h(p)+d_t(f),\quad
w(p\Vert f)=w(p)+w_t(f).
$$

The function $x\mapsto\min(x,k_t(f))$ is nondecreasing on the extended naturals. Each addition by a fixed finite stage reward is also nondecreasing. By the induction hypothesis there is a prefix attaining the minimum L at g, and independently prefixes attaining the maxima H and W at g. A nondecreasing function preserves an attained minimum or maximum in the corresponding direction. Thus for all extensions from that g the minimum first objective is $\min(L_{t-1}(g),k_t(f))$, and the maximum second and third are $H_{t-1}(g)+d_t(f)$ and $W_{t-1}(g)+w_t(f)$, each attained by extending the corresponding prefix.

Taking the minimum or maximum over the finite nonempty predecessor set gives exactly the three recurrences in DEF-008. Choosing an attaining predecessor separately for each coordinate and appending f preserves feasible witnesses. This completes the induction. $\square$

**Sufficient-state boundary.** Storing one optimal prefix per state **per coordinate** works because all prefixes ending in the same state admit the same next-state options. Consider an abstract three-stage system with stage-zero states a and b, both reaching state c at stage one. Give the a-prefix accumulated reward 1 and the b-prefix reward 0. Suppose a hidden history-dependent rule allows an extension to d with reward 10 only from the b-prefix, and otherwise the only allowed continuation has reward zero. Keeping just the best prefix at c can discard the true optimum 10; treating d as allowed from c without recording history could instead produce the infeasible score 11. The failure is the omitted state variable, not a contradiction to the theorem. A cumulative acquisition budget, history-dependent response or adaptive migration policy would require an adequate enlarged state or a different proof. The current SDK's simultaneous budget and optional per-transition rate are not such a hidden cumulative budget.

### CRV-THM-007 — Exact structural-temporal objective computation and attainment

**Hypotheses.** DEF-001–008, H1–H6, THM-002, LEM-003–004 and THM-006. The fixed model satisfies complete declared coverage and no unresolved stage value for numerical full-horizon metrics; the admissible trajectory family is nonempty. All required cut queries complete exactly and arithmetic does not exceed the successful computation domain.

**Statement.** Let $\mathcal R_{N-1}$ be the final reachable layer. The abstract assessment algorithm returns

$$
\boxed{
J_1=\min_{f\in\mathcal R_{N-1}}L_{N-1}(f),\quad
J_2=\max_{f\in\mathcal R_{N-1}}H_{N-1}(f),\quad
J_3=\max_{f\in\mathcal R_{N-1}}W_{N-1}(f).
}
$$

These are the exact extrema over all complete admissible trajectories of DEF-007. There exists a separate attaining trajectory for each objective, including an infinite J1. No assumption of a common attaining trajectory is needed.

**Proof.** THM-002 supplies exact stage and asset-specific residual cuts for each declared initiating state and target family. LEM-003 and THM-006 give the correct live inventory and conserved values used by the stage rewards. Consequently $k_t(f)$, $d_t(f)$ and $w_t(f)$ coincide with the mathematical quantities in DEF-007.

Every complete admissible trajectory has exactly one final state. The complete family $\mathscr A$ is therefore the disjoint union of $\mathscr P_{N-1}(f)$ over the reachable final states f. By nonemptiness of $\mathscr A$, this is a nonempty finite union. By LEM-004 each prefix extremum at the final layer is exact and attained. Taking the appropriate outer extrema over the final-state partition gives the minimum transition-stage cut and the two maximum cumulative exposure totals specified by DEF-007. Choosing a final attaining state for each coordinate and its own stored feasible prefix gives an attaining complete trajectory.

If $J_1=+\infty$, every complete trajectory has transition-stage minimum infinity; any of the corresponding attaining paths certifies that mathematical value for its own trace. J2 and J3 are finite because they are finite sums of finite nonnegative dwell and value terms. In particular no arithmetic involving infinity is needed for those rewards; comparing an infinite cut with finite $\tau$ makes the indicator zero. This proves the theorem. $\square$

**Corollary (temporal exposure envelope).** For each live output, $\mathcal T_{u,t}\subseteq\mathcal T_t$. By the disjunctive minimum law (THM-004), $k_t(F)\le k_{u,t}(F)$. Thus an output whose residual cut is below threshold implies that the composite cut is below threshold, but not conversely. Using THM-006 and nonnegative dwell,

$$
0\le w_t(F)\le V_*d_t(F)\le V_*h_t.
$$

Summing along any admissible trajectory and maximizing (using the same complete trace family on both sides) gives, with $H_*=\sum_t h_t$,

$$
\boxed{0\le J_2\le H_*,\qquad 0\le J_3\le V_*J_2\le V_*H_*.}
$$

The inequality does not require the trajectories attaining J2 and J3 to coincide. If $V_*=0$ or $J_2=0$, then $J_3=0$. The converse need not hold: a stage-wide governance target may be below threshold even when all live output-specific cuts are at or above threshold. This bound applies to the declared tracked cohort and complete-model objective semantics; unknown coverage must not be converted to a numeric zero or a purported exact exposure interval.

**Counterexample to common attainment.** Consider a finite graph with independent roots a,b and components c_a,c_b with respective singleton incidence. No reductions. Two stages have dwell 2 and 1, and threshold $\tau=1$. Stage governance is the singleton target $\{c_a\}$ at both stages. One 100-satoshi asset has empty governance and settlement target families initially; its equal-value successor is authorized at stage 0, confirmed at stage 1, with empty governance and settlement family $\{\{c_b\}\}$. Use a static profile with exactly two admissible initiating states $\{a\}$ and $\{b\}$, budget one. The initial empty target family gives the initial asset an infinite cut. Residual queries use A=R.

| Static initiating state | Transition-stage minimum | Below-target hours | Satoshi-hours below target |
|---|---:|---:|---:|
| a | 0 | 3 | 0 |
| b | 0 | 1 | 100 |

The objective vector is $(J_1,J_2,J_3)=(0,3,100)$, but neither admissible trajectory attains all three coordinates simultaneously. The first trajectory maximizes J2; the second maximizes J3. The output vector is a collection of individual worst-case extrema, not a description of one realized trajectory or a jointly feasible payoff. This is a synthetic mathematical countermodel, not an operational migration proposal.

**Stage-index boundary.** J1 starts at transition stage 1 even if a transition stage has zero dwell. J2 and J3 include stage zero and weight every stage by dwell. For example, with no failures, initial governance target $\{c_a\}$, later governance target $\{c_a,c_b\}$, no assets, threshold 2 and dwell (2,0), the stage cuts are (1,2), hence J1=2, J2=2 and J3=0. Including stage zero in J1 would give the incorrect value 1. Zero dwell does not remove a stage from the J1 minimum. The model has positive total dwell as required.

**Complexity of the abstract recurrence.** For M admissible states and N stages, given precomputed rewards and constant-time transition predicates and unit-cost arithmetic on objective values, the straightforward three-coordinate recurrence checks at most $3(N-1)M^2$ predecessor-state pairs, plus $O(NM)$ initialization/finalization work. This is a polynomial bound in N and M for the recurrence only, not in the number of initiating roots used to generate M. Exact residual-cut computations can require exponentially many root subsets. A predecessor-pointer implementation can store $O(NM)$ witness links and use $O(M)$ rolling objective-value storage, excluding stage reward tables and the input model. The present Python implementation stores/copies explicit prefix traces and has other overheads; the pointer bound is not asserted as its memory bound. The Phase 8F.4 exploratory timings and caps remain implementation-specific.

**Source correspondence and limits.** The frozen [migration implementation](src/crv/_migration.py) constructs half-open live intervals, checks value equality, builds the fixed state relation, uses an infinity reward at stage zero only for J1, and separately applies min or max to each coordinate's predecessor options. At stage zero its empty prefix initialization over all states yields the same values as DEF-008. The reporting [ledger and witness replay](src/crv/migration.py) independently check stock and pending accounting and attainment of reported witnesses. The [Phase 8F.3 exhaustive reference](examples/reference_validation.py) independently enumerated complete traces, corroborating the mathematical recurrence in the recorded finite campaign. Witness replay alone is not global optimality verification. The deduction above proves the specified abstract recurrence; it does not prove a formal refinement relation for all Python operations, schemas, external libraries or accepted implementation branches.

### 9C temporal proof audit

| Obligation | Deductive status | Boundary |
|---|---|---|
| CRV-LEM-003 | Proved above | Finite one-to-one causal lineage |
| CRV-THM-006 | Proved above | Nonnegative, value-preserving modeled assets |
| CRV-LEM-004 | Proved above | Sufficient Markov state, fixed stage-local rewards |
| CRV-THM-007 | Proved above | Nonempty complete trace family, exact cuts and valid arithmetic |

The four written proofs complete the registered 9C obligations. LAW-005 and LAW-006 are promoted in the cumulative register. The pending ledger identity and exposure envelope are derived corollaries of the proved results, not separately counted theorem obligations. No new algorithms, contract fields, schema changes or execution capabilities are introduced. The optimization proofs follow in 9D, selected formal verification in 9E and the unified proof in 9F; external review remains pending.

## 9D — Adversarial optimization laws

**Status:** CRV-THM-008–013 are deductively proved below, with an explicit sufficient strengthening of THM-011's predicate-comparison hypothesis. This completes the supporting written proof obligations; selected formal verification and the unified theorem follow in 9E and 9F. All numerical comparisons are conditional on the declared evaluable model.

### CRV-THM-008 — Monotonicity under nested admissible trajectory families

**Hypotheses.** DEF-007, H1–H7 as applicable; fix graph, schedule, target families, threshold, residual-root universe and reward functions. Let two finite nonempty feasible trajectory families on the same horizon satisfy $\mathscr A\subseteq\mathscr B$.

**Statement.**

$$
\boxed{
J_1(\mathscr B)\le J_1(\mathscr A),\qquad
J_2(\mathscr B)\ge J_2(\mathscr A),\qquad
J_3(\mathscr B)\ge J_3(\mathscr A).
}
$$

**Proof.** Define the trace payoff functions $l(\alpha)=\min_{1\le t<N}k_t(F_t)$, $h(\alpha)=\sum_t d_t(F_t)$ and $w(\alpha)=\sum_t w_t(F_t)$. By the fixed-model hypothesis the payoff of a common trace is unchanged. Each extremum over $\mathscr A$ is attained by finiteness and nonemptiness, including an infinite minimum of l. Every attaining trace of $\mathscr A$ is also in $\mathscr B$. The minimum over $\mathscr B$ cannot exceed the value at the old minimum witness, and each maximum cannot be less than its value at the respective old maximum witness. This proves all three inequalities, without requiring common witnesses. $\square$

Equality is permitted even for strict inclusion: new traces may not improve any adversarial payoff. For equal trajectory families the objective vectors are identical, although witness tie-breaking may differ.

**Boundary and counterexample to budget-only ordering.** Let independent roots a,b,c have no reductions; a component depends on a, and the sole live 100-satoshi output has that singleton settlement target at both stages. Governance targets are empty, threshold one, dwell (0,1). Static profile A has budget one and the explicit singleton state family containing only $\{a\}$. Static profile B has budget two and the explicit singleton state family containing only $\{b,c\}$. With unrestricted residual queries A=R, the objective vectors are respectively $(0,1,100)$ and $(1,0,0)$. The higher-budget profile is less adverse in this example because the actual trace families are disjoint. The budget alone does not order profiles with different admissibility restrictions. An empty family is unresolved under DEF-006, not a numerically best or worst profile.

### CRV-THM-009 — Exact trace-family inclusion from states and stage edges

**Hypotheses.** DEF-006 and H4. Two profiles P,Q have the same horizon $N\ge2$, state identities drawn from a common universe, finite nonempty state sets $S_P,S_Q$, and stage-indexed relations $E^P_t,E^Q_t$ on their respective states. Every state is initially available and each relation contains all self-loops on its state set.

**Statement.**

$$
\boxed{
\mathscr A_P\subseteq\mathscr A_Q
\iff
S_P\subseteq S_Q\ \land\
\bigl(\forall\,1\le t<N,\ E^P_t\subseteq E^Q_t\bigr).
}
$$

**Proof.** For sufficiency, every P trace uses P states and P edges only. The stated inclusions ensure all its states and all its consecutive edges are allowed in Q, so it is a Q trace.

For necessity, assume trace inclusion. For each $f\in S_P$, the constant trace $(f,\ldots,f)$ belongs to P by initial availability and self-loops. It belongs to Q by inclusion, so $f\in S_Q$. For any $(f,g)\in E^P_t$, form the complete trace that stays at f at stages 0 through $t-1$, takes the specified edge into g at stage t, and stays at g thereafter. Initial availability and the self-loops certify every other step. The trace is in P and hence Q, so that edge is in $E^Q_t$. These constructions establish both required inclusions. $\square$

Applying the theorem in both directions distinguishes equality, proper inclusion in either direction, and nonnested families. With THM-008 it justifies the objective-order check for a nested pair. Under otherwise identical states and constraints, the unrestricted static transitions are a subset of persistent transitions, which are a subset of unrestricted mobile transitions; equality may occur. Remediation, rate limits and allowed-root restrictions must be compared explicitly.

**Why the hypotheses matter.** On a three-stage horizon with states a,b, let both profiles have only edge $(a,a)$ into stage one. Let P's second relation contain $(a,a),(b,b)$ and Q's second relation contain only $(a,a)$. Both have exactly the constant a trace, so trace inclusion holds both ways, but P's second edge set is not contained in Q's. The b edge cannot occur on a complete trace because the stage-one b self-loop is absent. Likewise, if some states are not initially available and never reachable, they can exist in a state catalog without occurring on any trace. State and edge inclusion are still sufficient with matched initial sets, but the necessity direction needs an extension/reachability argument; H4 supplies it here.

**Source correspondence.** [Trace profiling and inclusion](src/crv/migration_sensitivity.py) construct the declared state set, verify every self-loop, compare corresponding incoming-stage edge sets, and handle empty families separately. All scenarios in a matched study share a horizon. The proof is for these stated conditions, not a general result for arbitrary transition systems with hidden history or terminal acceptance constraints.

### CRV-THM-010 — Value scaling, clock scaling and typed identity invariance

**Hypotheses.** DEF-001–007, H1–H7 as applicable. Changes preserve the same feasible trajectory family (up to bijection), stage ordering, threshold, target semantics, lineage, complete coverage and valid arithmetic domain. Scale factors are positive integers.

**Statement.** Let $v'=a v$ for $a\in\mathbb N_{>0}$, or $h'_t=b h_t$ for $b\in\mathbb N_{>0}$. Then

$$
\boxed{
\begin{aligned}
v\mapsto av &: (J_1,J_2,J_3)\mapsto(J_1,J_2,aJ_3),\\
h\mapsto bh &: (J_1,J_2,J_3)\mapsto(J_1,bJ_2,bJ_3).
\end{aligned}
}
$$

Simultaneous scaling gives $(J_1,bJ_2,abJ_3)$. Consistent typed bijective renaming of root, component and asset identities preserves all three objectives, tracked lineage accounting and attainable witnesses up to the same bijections.

**Proof.** Under value scaling every lineage equality is preserved and the live identities, cuts and threshold tests are unchanged. Consequently each trace has unchanged l and h and an asset-weighted payoff multiplied by a. A positive scalar preserves the order of every finite set of payoffs, so its maximum is multiplied by a; the other extrema are unchanged. Under clock scaling, nonnegative dwell and positive horizon are preserved. Cut and live-asset predicates are unchanged because the fixed transition and confirmation semantics depend on stage indices, not absolute elapsed hours. Each trace's h and w is multiplied by b, with unchanged l. Maximizing over the same family proves the second relationship and composing the operations proves simultaneous scaling.

For renaming let $\pi_R,\pi_C,\pi_U$ be bijections on the respective typed identity sets to renamed sets. Transport the stratum, incidence and reduction relation, targets, prior and allowed sets, trajectory edges, asset values, lineage and authorization/confirmation indices consistently. Each directed reachability path maps bijectively to a renamed path, so

$$
\operatorname{cl}_{D'}(\pi_R(F))=\pi_R(\operatorname{cl}_D(F)),
\qquad
B'(\pi_R(F))=\pi_C(B(F)).
$$

The second equality follows by transported incidence and bijective intersection membership. Thus every target-containment test is preserved. Each additional candidate X corresponds bijectively to $\pi_R(X)$ of the same cardinality, proving equality of residual minima, including zero and infinity. The transported lineage preserves entry and exit indices, so the live representatives are mapped by $\pi_U$ with equal values. Transporting the state relations gives a bijection on complete trajectories, preserving all stage cuts and rewards. The payoff sets and their extrema coincide, and any attaining witness maps to an attaining witness in the other model. This does not require lexicographic tie-breaking to select the corresponding witness. $\square$

**Boundary.** The clock theorem is not a statement about real-time adversarial budgets, timed key expiry or deadlines that change with elapsed hours. The value theorem does not cover value-dependent target or attack rules, fee schedules, supply caps violated by scaling or arithmetic outside the contract domain. Renaming is mathematical identity transport, not an assertion that receipt digests, ordering, signatures or chosen tied witnesses are identical.

### CRV-THM-011 — Conditional confirmation-timing dominance

**Revision record (9D).** The 9A registration said that the early asset's compromise predicate implies the late asset's predicate "at each stage/state." Interpreting state as only the admitted initiating-state set is insufficient for residual-cut ordering. This subsection strengthens the hypothesis explicitly to every relevant augmented initiating set, including all additional residual-cut candidates. The original registration is retained in PR #27 history and quoted here; the revised statement supersedes that potentially weaker interpretation. No solver behavior or experimental population is changed.

**Hypotheses.** DEF-001–007, H1–H7 as applicable. Compare two complete matched fixed schedules E (early) and L (late) on the same graph, initial cohort, clock, threshold and nonempty trace family. At each stage, pair the two live representatives of every initial lineage; they have equal value by THM-006. Stage governance is identical. For every stage t, every paired lineage x, every admitted state F at that stage, and every additional initiating set $X\subseteq R\setminus F$, require

$$
\psi_{\mathcal T^E_{x,t}}(F\cup X)=1
\ \Longrightarrow\
\psi_{\mathcal T^L_{x,t}}(F\cup X)=1.
$$

Here each target family includes that representative's own governance and settlement targets. This is a comparison of the modeled compromise events, not a comparison of the apparent number of signatures. The condition is satisfied, for example, when the relevant early adverse target is a superset of the corresponding late adverse target and all other predicates are unchanged; requiring more compromised components makes that adverse event harder to attain.

**Statement.**

$$
\boxed{
J_1(E)\ge J_1(L),\qquad
J_2(E)\le J_2(L),\qquad
J_3(E)\le J_3(L).
}
$$

**Proof.** Fix a stage and admitted F. For each paired lineage the hypothesis implies inclusion of the early feasible additional-root family in the late feasible additional-root family. Hence its early residual minimum is at least its late residual minimum, with the same infinity convention. The same implication holds for the stage composite: if its early predicate is true, either the common stage governance predicate is true or one of its early live-asset predicates is true. In the first case the late stage governance is true; in the second the corresponding late live-asset predicate is true. Therefore the early composite residual minimum is at least the late composite residual minimum.

For a finite fixed threshold, a larger cut cannot change a false below-threshold indicator to true. With matched nonnegative dwell and equal-value paired lineages this gives $d^E_t(F)\le d^L_t(F)$ and $w^E_t(F)\le w^L_t(F)$ at every stage/state. For every common trace the early transition-stage minimum is no smaller, and both early cumulative exposures are no larger. Taking the respective minima and maxima over the same nonempty family preserves those pointwise inequalities. $\square$

**Counterexample to the original weaker interpretation and to unrestricted faster migration.** Use roots a,b with independent singleton components c_a,c_b, no reductions and empty governance. One initial 100-satoshi output has settlement family $\{\{c_a,c_b\}\}$, with successor settlement family $\{\{c_a\}\}$. The same successor is authorized at stage 0, confirmed at stage 1 in E or stage 2 in L. Both schedules have dwell (0,1,1), threshold 2, and static budget zero (only F empty). All live-output compromise predicates are false at that admitted F, so pointwise implication on admitted states alone holds in both directions. But adding root a hypothetically compromises the early successor and not the late initial output at stage 1. The cuts are (2,1,1) in E and (2,2,1) in L, giving

| Schedule | J1 | J2 (hours) | J3 (satoshi-hours) |
|---|---:|---:|---:|
| Early | 1 | 2 | 200 |
| Late | 1 | 1 | 100 |

Thus earlier confirmation into a weaker policy can increase exposure, even with matched terminal policies and equal values, and implication merely on current adversarial states is insufficient. The stronger augmented-set hypothesis excludes this counterexample. The Phase 8F.2 timing ablation instead replaced a singleton adverse settlement target by a conjunction containing it, meeting the sufficient predicate implication at each intermediate stage. Its earlier observed inequalities remain supported. Pending-stock reduction alone is not security dominance.

### CRV-THM-012 — Finite-family Pareto and robust-envelope correctness

**Hypotheses.** DEF-009, H3–H7 as applicable. Finite declared strategy identities S, evaluable subset K, a common objective orientation (minimize all coordinates of $z=(-J_1,J_2,J_3)$ or append goal shortfall G), and finite nonempty scenario family $\mathscr Q$ for robust assessment. Known vectors have equal dimension and ordered coordinates, including negative infinity only in the first coordinate. Unknown is not an ordered numeric value.

**Statement, part A (frontier).** Define $x\prec y$ iff $x_i\le y_i$ for every coordinate i and $x_j<y_j$ for at least one j. The algorithm that returns

$$
\boxed{
\operatorname{ND}(K,z)=
\{s\in K:\nexists r\in K,\ z(r)\prec z(s)\}
}
$$

by checking all known pairs returns exactly the nondominated identities. Tied identities are retained or excluded together; no one tie dominates another. A nonempty finite K has at least one nondominated identity, and every dominated identity is dominated by a nondominated identity.

**Proof.** The coordinate order is total in each coordinate, including the admitted infinity convention. The strict dominance relation is irreflexive (no strict self inequality) and transitive: coordinatewise inequalities compose, and a strict inequality in either of two comparisons stays strict through the other comparison. It is therefore asymmetric. For each ordered pair of vectors x and y exactly one of four cases holds. They coincide, x dominates y, y dominates x, or they differ and neither dominates. In the last case one coordinate favors x and another favors y, by totality of each coordinate order. Inspecting all known pairs produces exactly the set of dominators for each strategy, so accepting only empty dominator sets is equivalent to the displayed definition. Distinct identities with equal vectors cannot dominate one another and have identical dominator conditions. For a nonempty finite K, repeatedly choosing a dominator of a dominated identity must terminate because transitivity and irreflexivity forbid cycles. The terminating identity is nondominated and dominates the starting identity by transitivity. $\square$

**Audit correction to the proof.** The 9F text said “either vectors are identical, one dominates the other, or neither dominates” and called these cases mutually exclusive. Taking x = y satisfies the first and last descriptions. Restricting the last case to unequal vectors repairs the partition. The frontier formula never used an exclusive classification of ties.

This establishes finite-family correctness, not global optimization over unenumerated schedules. If K is empty the returned frontier is empty; if K is a proper subset of S it is conditional on K. An excluded unknown strategy could dominate known ones if its metrics become available. Goal-aware dominance is computed anew in four dimensions; it is not necessarily the three-dimensional frontier with a filter applied.

**Statement, part B (robust envelope).** For a strategy s evaluable in every scenario, set $Z_i(s)=\max_{q\in\mathscr Q} z_i(s,q)$ for the three oriented objective coordinates. Then

$$
Z(s)=(-R_1(s),R_2(s),R_3(s))
$$

with R defined in DEF-009, and each coordinate is attained in at least one declared scenario. If $z(s,q)\le z(r,q)$ coordinatewise for all q, then $Z(s)\le Z(r)$ coordinatewise (not necessarily strict). The robust frontier is $\operatorname{ND}(K_{\rm all},Z)$ where $K_{\rm all}$ comprises the identities known in every scenario; the goal-aware vector appends G(s). Each worst coordinate equals the corresponding extremum over the union of the declared feasible scenario trace families for that fixed schedule and common payoff semantics.

**Proof.** For the first coordinate, negation reverses the order on extended cut values, so $\max_q(-J_1(s,q))=-\min_q J_1(s,q)$. The other two coordinates are already maxima. Finiteness and nonemptiness ensure each coordinate has an attaining scenario. Pointwise inequalities are preserved by maximizing over a common set. Since the schedule and terminal goal declarations are fixed across scenarios, its terminal live representatives depend only on the declared confirmation events (LEM-003), not on failure trajectories. G is therefore scenario-independent. For each coordinate, maximizing the oriented payoff over a union of the scenario trace sets equals the maximum of their individual maxima: each member of the union belongs to a scenario, and each scenario's maximizing trace belongs to the union. The equivalent minimum statement holds for J1. These identities establish the stated robust extrema. Part A applied on $K_{\rm all}$ proves the frontier computation. $\square$

By the current reporting contract an unknown scenario blocks a complete numerical envelope; the max of known scenarios alone is not a complete result. This is a conservative evidence rule, not a proof that every partially known envelope is mathematically indeterminable using additional certified bounds. The current SDK does not perform such inference.

**Realizable counterexample: robust frontier is not the intersection of scenario frontiers.** Two independent roots a,b control singleton components c_a,c_b. One initial 100-satoshi output has empty governance and settlement targets; all stage governance is empty. In strategy s, a successor with singleton settlement target $\{c_a\}$ is authorized at stage 0 and confirmed at stage 1; in strategy r the successor instead has target $\{c_b\}$ and confirms at stage 2. Both use the same initial inventory, graph, threshold one and dwell (0,1,1). The two static scenarios admit only $\{a\}$ or only $\{b\}$ respectively, with budget one and unrestricted residual cuts. The actual vectors are

| Strategy | Scenario a (J1,J2,J3) | Scenario b (J1,J2,J3) | Worst-coordinate envelope |
|---|---|---|---|
| s | (0,2,200) | (1,0,0) | (0,2,200) |
| r | (1,0,0) | (0,1,100) | (0,1,100) |

Scenario a's objective frontier is {r}; scenario b's is {s}. Their intersection is empty. The robust objective frontier is {r}, because r's worst envelope dominates s's. The example concerns objective frontiers, without terminal-goal ranking. The result is derived for a valid declared synthetic fixed-schedule model; it is not a recommended transaction strategy.

**Counterexample to jointly attained robust coordinates.** Use the same two independent roots, two stages with dwell (2,1), threshold one, governance target $\{c_a\}$ at both stages, one initially empty-target 100-satoshi output and a successor confirmed at stage 1 with singleton settlement target $\{c_b\}$. The static singleton scenarios $\{a\}$ and $\{b\}$ give vectors $(0,3,0)$ and $(0,1,100)$, respectively. Their robust envelope $(0,3,100)$ is attained coordinatewise but not by either scenario or a single trajectory in their union. This is the THM-007 common-attainment countermodel separated into scenarios.

**Source correspondence.** [Strategy assessment](src/crv/migration_strategies.py) uses pairwise strict dominance, preserves identity ties, and excludes unknown vectors; [sensitivity assessment](src/crv/migration_sensitivity.py) computes worst-coordinate values with their attaining scenario IDs, requires every cell known for a robust envelope, checks invariant goal shortfall, and computes the robust fronts. These procedures correspond to the abstract statements above; the proofs do not establish the correctness of all possible Python input processing or physical migration outcomes.

### CRV-THM-013 — Conditional refinement of finite architectural completion families

**Hypotheses.** DEF-003, H1–H2, and the finite completion semantics of HYP-001. Let $\varnothing\ne\mathcal M'\subseteq\mathcal M$ be a refinement of a nonempty finite declared completion family. The outcome, prior/allowed-root query within each retained model, and cut function $k:\mathcal M\to\mathbb N_0\cup\{+\infty\}$ do not change. This is elimination of alternatives, not an alteration of the retained models.

**Statement.**

$$
\boxed{
\min_{m\in\mathcal M}k(m)
\le\min_{m\in\mathcal M'}k(m)
\le\max_{m\in\mathcal M'}k(m)
\le\max_{m\in\mathcal M}k(m).
}
$$

The refined conditional cut range is contained in the original conditional cut range. If sound member intervals $[l_m,u_m]$ are fixed, then the conservative enclosure $[\min l_m,\max u_m]$ also contracts by inclusion; the respective minimum and maximum bounds from THM-005 remain sound.

**Proof.** The set of cut values on $\mathcal M'$ is a nonempty subset of the set of cut values on $\mathcal M$. The minimum of the larger set is a lower bound for every retained value, and its maximum is an upper bound for every retained value. Taking the retained extrema and using nonemptiness proves the chain. The same minimum and maximum subset argument applies separately to the fixed lower and upper endpoints. THM-005 establishes their relation to the true modeled extrema. $\square$

**Boundary.** Refinement can leave the range unchanged; it does not necessarily increase the actual security of any architecture. For example, cuts (1,2,3) refined to the singleton model of cut 2 produce [2,2], not a physical security improvement. If the true architecture was excluded, the interval no longer encloses it. Digest verification or catalog filtering is not evidence that membership is true. If refinement changes the graph or the outcome function of retained models, subset monotonicity need not apply. Recomputing bounds with different algorithms can also change reported interval endpoints; the contraction of the conservative *reported* enclosure requires fixed valid member bounds (or independently proven tighter replacements). Empty or out-of-scope families are not assigned numerical extrema by this theorem.

### 9D optimization proof audit

| Obligation | Deductive status | Critical scope |
|---|---|---|
| CRV-THM-008 | Proved above | Nested nonempty trace families, fixed payoffs |
| CRV-THM-009 | Proved above | Common horizon, all states initial, every self-loop present |
| CRV-THM-010 | Proved above | Positive scaling, stage-local unchanged semantics, typed bijections |
| CRV-THM-011 | Proved with explicit strengthened hypothesis | Predicate implication on all augmented residual-query states |
| CRV-THM-012 | Proved above | Evaluable finite declared families, complete scenario coverage for envelopes |
| CRV-THM-013 | Proved above | Nonempty subset of fixed alternative models and same cut function |

THM-011's original admitted-state-only premise is insufficient and is recorded rather than treated as a proof of the weaker interpretation. All five remaining law candidates are promoted with their precise hypotheses. Seventeen of eighteen registered written proof obligations are complete under their stated (including explicitly revised) hypotheses. CRV-THM-014 is proved by composition in 9F. Phase 9E identifies exactly which results are formalized and kernel-checked; a written proof or successful CI replay alone is not machine verification.

## 9E — Lean 4 machine-checked verification

**Status:** All 25 registered Lean declarations kernel-checked; fail-closed axiom audit passed in workflow 49011231635, job 150750770421, at PR head ef10b217f2570e6fd65143c614c8bb0a321447e7. The local execution environment did not have Lean and could not download it. The pinned official release is verified as available in GitHub release metadata; no upstream archive digest was supplied there. CI records the archive's observed SHA-256, not an independently authenticated checksum.

### Formal verification protocol

- [Lean source](verification/lean/CRV.lean), [statement/axiom register](verification/lean/proof_manifest.json), [audit](verification/lean/audit.py), [workflow](.github/workflows/lean.yml).
- Pinned Lean 4.19.0, standard library only; no Mathlib or extra Lake packages. Reproduce from the repository root with the pinned Lean distribution on PATH: `cd verification/lean; set -euo pipefail; lean -o /tmp/CRV.olean CRV.lean 2>&1 | tee /tmp/crv-lean-axioms.txt; python3 audit.py /tmp/crv-lean-axioms.txt`. Use a shell supporting pipefail (bash).
- The workflow compiles source with warnings treated as errors, prints transitive axiom dependencies for every registered theorem, and fails closed if any report is absent, duplicated or contains an axiom outside the standard Lean logical allowlist (propext, Classical.choice, Quot.sound). The audit screens the listed tokens and compares names in the source's current line format. These regular expressions do not parse arbitrary Lean syntax or certify proposition identity. Actual per-declaration dependencies are emitted, not assumed.
- The kernel checks the declarations, not the Markdown document as prose. The mapping below is a scope audit. In particular an abstract extremum predicate includes an attaining witness; it does not assert existence of an optimum for an arbitrary infinite feasible set. Exact cuts use Option Nat with none denoting positive infinity only when the feasible family is empty; duplicate-free candidate lists encode cardinality. Relational closure is parameterized by the already reflexive-transitive reachability relation, rather than formalizing the executable graph traversal.

### Registered formal statement mapping

| Written result | Lean declarations (CRV namespace) | Exact scope |
|---|---|---|
| CRV-LEM-001 | `closure_extensive`, `closure_monotone`, `closure_idempotent`, `closure_indexed_union`, `blast_indexed_union` | Relational D* supplied; reflexivity/transitivity explicit; no graph-to-path executable refinement. |
| CRV-LEM-002 / THM-001 | `residual_hit_iff`, `residual_cut_equiv`, `exact_cut_unique` | Exact feasible-family equivalence for duplicate-free candidate lists; cut finite/infinite semantics and uniqueness. No proof of enumeration existence or completeness. |
| CRV-THM-003 / THM-004 | `exact_cut_antitone`, `exact_cut_union` | Feasible-set inclusion and disjunction minimum; graph-to-inclusion and prior-set witness transformation remain written proofs. |
| CRV-THM-006 | `lineage_value_conservation`, `pending_le_tracked` | Value-preserving representative map and pending subset sum; live-representative bijection/causality (LEM-003) and pending balance remain written. |
| CRV-LEM-004 / THM-007 | `extremum_transform`, `extremum_over_fibers`, `cut_min_monotone`, `prefix_cut_step`, `prefix_exposure_step` | One-step recurrence, attained witnesses, predecessor/final-state partition; the horizon induction is written and executable refinement remains open. |
| CRV-THM-008 | `nested_extremum` | Generic attained extrema over nested feasible families, both orientations; includes extended values when relation supplied. |
| CRV-THM-009 | `trace_inclusion_iff` | Full bounded-horizon relation theorem with all states initially available and self-loops; edges have endpoints in state set. |
| CRV-THM-010 | `exposure_scaling` | Scaling an attained nonnegative exposure maximum; full schedule scaling/typed renaming remain written. |
| CRV-THM-011 | `timing_residual_order` | Generic cost antitonicity for predicates on any type X. The written argument supplies the augmented domain and early/late predicates. |
| CRV-THM-012 | `dominance_irreflexive`, `dominance_transitive`, `tied_dominators`, `extremum_over_fibers` | Integer-valued coordinates over an arbitrary index type, strict order and tied dominators; robust union extremum core. Infinity orientation, algorithmic frontier and complete scenario coverage remain written. |
| CRV-THM-013 | `completion_refinement` | Finite-valued attained minimum/maximum contraction; infinity case follows written proof, not this declaration. |

The verified source has 25 registered theorem declarations. These are selected proof cores and some full scoped statements, not 25 fully formalized Markdown theorems. Full cardinality-layer algorithm correctness (THM-002), bounded search and interval propagation (THM-005), lineage causality/bijection (LEM-003), the complete recurrence induction, full timing/scaling statements and CSTRAT are not claimed machine-checked by this source. No Python refinement proof is provided. The eleven laws retain their written deductive status; any machine-check status must refer to exact declarations and their coverage, not a blanket label. The following durable record preserves the successful execution and its scope.

### Observed kernel verification and axiom audit

[Successful workflow](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49011231635) and [artifact](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49011231635/artifacts/16631814857) evaluated PR head `ef10b217f2570e6fd65143c614c8bb0a321447e7`. Lean 4.19.0 (compiler commit 6caaee842e94) compiled all 25 registered theorem declarations; the audit succeeded. 14 declarations reported no axiom dependencies, 11 reported only permitted standard logical axioms, and zero reported unapproved dependencies. The source digest logged by CI was independently recomputed from the exact repository file and matched: `22273b0aa69f9f99d7d09edcba97b1f08f5fd363e5d9958bf381cc1e32f655c3`.

The [exact successful audit JSON](reports/phase9e/verified_axioms.json) and [execution provenance](reports/phase9e/provenance.json) are version-controlled. The initial [failed run](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49011140863) rejected the infinity branch of exact_cut_antitone because CutLE b none did not reduce definitionally before case analysis; timing_residual_order consequently depended on sorryAx in that failed elaboration. The correction split b explicitly without changing the theorem statement, weakening a hypothesis or relaxing the axiom gate. The corrected run contains no such dependency. The failed attempt is retained as part of the scientific record.

All law entries have checked formal coverage at the level explicitly mapped in this section; this is not a blanket kernel proof of every written theorem or law in its entirety. The full abstract recurrence induction and other unformalized arguments remain written proofs. External mathematical review remains pending; the unified written theorem follows in 9F. The verification archive's digest is metadata; its bytes were not independently downloaded and rehashed. No upstream distribution checksum was available in release metadata; the recorded download digest is observational.

## 9F — Unified theorem and scientific closure

### CRV-THM-014 — Conditional Structural-Temporal Resilience Assessment Theorem (CSTRAT)

**Status:** Deductively proved in this section under explicit hypotheses; selected supporting formal statements are kernel-checked (9E). The complete unified theorem is not itself a Lean declaration. External mathematical review and Python implementation refinement remain outstanding.

**Statement revision and interpretation.** The 9A registration proposed a unified exact structural-temporal assessment with scoped optimization properties and separate bounded reporting. This final statement separates the conclusions by their applicable hypotheses instead of requiring every optional comparison hypothesis for every query. It incorporates the strengthened augmented-set condition of THM-011. No claim of universal deployment security or mathematical priority is added.

**Hypotheses and domain.** Use DEF-001–009 and HYP-001. In particular:

- Structural queries satisfy H1–H2: finite typed roots/components, fixed OR-incidence and binary mathematical reductions, fixed adverse target families, unit initiating-root cost, and specified prior/allowed roots.
- Exact structural computation uses the complete cardinality-layer procedure of THM-002. Bounded computation uses the specifically described sound procedure of THM-005 instead; its finite budget is not a premise for exactness.
- Migration adds H3–H6: finite causal value-preserving one-to-one lineage, fixed stage policies and clock, sufficient finite transition state, nonempty feasible complete trace family, declared complete dependency/route/asset coverage, zero unresolved value, and completed exact residual cuts and arithmetic. The residual query allows all R, independently of the restricted adversarial initiating states. Stage zero is excluded only from the transition-cut objective.
- Comparisons use H7 and the specific additional hypotheses of THM-003–004 and THM-008–013. Each strategy is a fixed schedule, not an adaptive policy. Known and unknown strategies are explicitly distinguished; robust envelopes are reported only on the all-scenarios-known subset.
- Declared coverage, completion membership, reductions and lineage events are inputs to the model, not verified facts about a deployed system.

**Conclusion A — Structural correspondence.** For each specified structural query, define the feasible family

$$
\mathcal X_{\mathcal T}(F;A)
=\{X\subseteq A\setminus F:\psi_{\mathcal T}(F\cup X)=1\}.
$$

The exact procedure returns the extended minimum

$$
\boxed{
\kappa_{\mathcal T}(F;A)
=\min_{X\in\mathcal X_{\mathcal T}(F;A)}|X|
=\min_{T\in\mathcal T}m_T(F;A).
}
$$

A finite answer has an allowed minimum witness, and infinity means the declared feasible family is empty. If the bounded procedure stops with a finite interval, it returns a feasible upper witness and sound lower bound,

$$
L\le\kappa_{\mathcal T}(F;A)\le U.
$$

Coincident endpoints certify exactness; otherwise the interval remains bounded. Valid completion-family intervals enclose the extrema only on their declared finite nonempty family.

**Conclusion B — Temporal accounting and optimality.** Let $V_*=\sum_{x\in U_0^{\rm init}}v(x)$, $H_*=\sum_{t=0}^{N-1}h_t$. Every initial lineage has exactly one live representative at each modeled stage, and

$$
V_t=V_*,\qquad 0\le P_t\le V_*,
\qquad P_t=P_{t-1}+A_t-Q_t.
$$

Here $A_t$ is newly authorized value and $Q_t$ is confirmed transition flow. Let $\mathcal R_{N-1}$ denote the reachable final-state layer. The exact cut-and-recurrence algorithm of DEF-008 returns

$$
\boxed{
\begin{aligned}
J_1
 &= \min_{f\in\mathcal R_{N-1}}L_{N-1}(f)
 = \min_{\alpha\in\mathscr A}\min_{1\le t<N}k_t(F_t),\\
J_2
 &= \max_{f\in\mathcal R_{N-1}}H_{N-1}(f)
 = \max_{\alpha\in\mathscr A}\sum_{t=0}^{N-1}d_t(F_t),\\
J_3
 &= \max_{f\in\mathcal R_{N-1}}W_{N-1}(f)
 = \max_{\alpha\in\mathscr A}\sum_{t=0}^{N-1}w_t(F_t).
\end{aligned}
}
$$

Each objective has an independently attaining admissible trajectory, including an infinite J1. The exposure envelope is

$$
\boxed{0\le J_2\le H_*,\qquad 0\le J_3\le V_*J_2\le V_*H_*.}
$$

**Conclusion C — Comparative and robust optimality on declared families.** For known strategy vectors $z=(-J_1,J_2,J_3)$, or the goal-aware extension, the finite pairwise comparison procedure returns exactly

$$
\operatorname{ND}(K,z)=\{s\in K:\nexists r\in K,\ z(r)\prec z(s)\}.
$$

For a finite nonempty scenario set $\mathscr Q$ and an all-scenarios-known strategy s, the robust oriented envelope is $Z_i(s)=\max_{q\in\mathscr Q}z_i(s,q)$ for each of the three objective coordinates, with the same nondominance procedure on the all-known subset. The goal-aware robust vector appends the scenario-independent terminal goal shortfall. Each coordinate is attained, but the complete envelope need not be jointly attainable. These results assert objective extrema for fixed schedules and exact nondominance among declared known candidates, not the discovery of an optimal schedule outside those candidates.

**Conclusion D — Scoped mathematical laws.** Under their respective additional conditions the eleven laws in the cumulative register follow: union-preserving closure; residual-cut equivalence; structural and residual-cut monotonicity; disjunctive boundary minimum and settlement invariance; lineage conservation; exact structural-temporal recurrence; nested adversarial-family monotonicity and state/edge inclusion; positive scaling and typed identity invariance; conditional confirmation-timing dominance; finite-family Pareto and robust-envelope characterization; and conditional completion-family refinement. None is asserted outside its stated hypotheses.

**Proof (composition, not empirical inference).**

1. **Structural layer.** LEM-001 proves that binary reduction closure and component blast radius distribute over unions. Therefore LEM-002 transforms each residual target predicate into intersection with its residual hit sets for exactly the same allowed additional candidates. THM-001 then identifies the feasible candidate families across the disjunctive target alternatives, establishing equality of the two minima and their minimum witnesses. By THM-002 irrelevant-root pruning preserves every minimum witness and cardinality-ordered exhaustive enumeration returns the minimum or certifies infeasibility. When the separately specified bounded branch is used, THM-005 supplies an attainable upper witness and the completed-layer lower invariant; its completion-family part propagates pointwise bounds through finite extrema. These arguments establish A, including zero, infinity and bounded cases. No bounded interval is substituted for an exact migration cut.

2. **Temporal layer.** The authorization and confirmation constraints imply strict entry-index increase along lineage edges. LEM-003 partitions the horizon into consecutive half-open live intervals on each initial path, so a unique live representative is available at every stage. THM-006 transports initial values to those representatives, establishes the pending subset bound and derives the authorization/confirmation balance. The fixed-schedule hypothesis in DEF-005 and H3 makes those representatives and their stage/asset policies independent of the adversarial trajectory. For every admitted state and stage, A supplies the exact residual minima required to define $k_t$, $d_t$ and $w_t$. These are deterministic stage-local reward functions. H4 ensures that feasible extensions depend only on the sufficient current state and incoming stage. LEM-004 then proves by prefix induction that retaining one attained extremum per state per coordinate is exact: extending a prefix applies a nondecreasing minimum or additive transformation and taking the appropriate extremum across predecessor fibers preserves attainment. THM-007 partitions complete traces by final state and obtains exactly the displayed objective extrema. Its exposure-envelope corollary follows because every output's adverse family is included in the stage composite, giving $w_t(F)\le V_* d_t(F)\le V_*h_t$ pointwise. Sum along each trace and take maxima over the same family. This establishes B without assuming a common attaining trajectory or that the computationally tested traces exhaust every possible finite model.

3. **Comparative layer.** Apply B separately to each evaluable fixed schedule in a matched family. Its objective vector is therefore the exact vector specified by DEF-009. LEM-003 and THM-006 identify its terminal representative and value per initial lineage, so the terminal goal calculation compares the stipulated target-family equalities and counts each lineage's value once. With a finite family of oriented vectors, THM-012 proves that the pairwise strict dominance procedure returns exactly the nondominated identities, preserving ties. For each schedule with complete scenario metrics, the extrema over the union of its declared scenario trace families equal the appropriate extrema over their individual extrema, as proved in THM-012. Negation reverses the J1 order; hence the worst oriented vector is the coordinatewise maximum. Terminal goal shortfall depends on the fixed schedule, not on a failure trajectory. Apply the same nondominance proof to these envelopes on the all-known domain. This proves C; no extension to unknown vectors or undeclared strategies follows.

4. **Scoped consequences.** For D, LEM-001 and THM-001 yield LAW-001–002. THM-003–004 yield LAW-003–004 by feasible-set inclusion (with the prior-failure witness transformation) and disjunctive union, with a fixed settlement projection for invariance. LEM-003–004 and THM-006–007 yield LAW-005–006. THM-008–009 yield LAW-007 on nested nonempty families and under the self-loop extension hypotheses. THM-010 yields LAW-008 for positive scaling and transported identities. THM-011 yields LAW-009 only when predicate implication holds on all relevant augmented residual-query sets, not merely the admitted initiating states. THM-012 yields LAW-010 on the finite evaluable domain and THM-013 yields LAW-011 on a nonempty subset with fixed cut function. These deductions invoke earlier theorems under their respective stipulated hypotheses; none relies on a generalization inferred from the experiments.

The four conclusions follow from the supporting deductive results with no dependence on a later theorem, on CI success, or on an assumption of the conclusion. This completes the conditional abstract-algorithm theorem. $\square$

### 9F.1 — Proof dependency and coverage ledger

The dependency order below is acyclic. Definition and hypothesis identifiers are omitted from the dependency column where they are already explicit in the corresponding statement. The formal coverage column describes the exact 9E declarations rather than claiming that a Lean result proves all surrounding prose.

| ID | Principal earlier results used | Written proof | Lean coverage |
|---|---|---|---|
| LEM-001 | Definitions | 9A.1 | Relational closure and blast union, with reachability supplied |
| LEM-002 | LEM-001 | 9A.1 | Residual hit feasibility |
| THM-001 | LEM-002 | 9A.1 | Feasible-family exact-cut equivalence/uniqueness, not enumeration existence |
| THM-002 | LEM-001–002, THM-001 | 9B | Not separately formalized |
| THM-003 | LEM-001, THM-001 | 9B | Abstract feasible-set antitonicity core |
| THM-004 | DEF-002–003 | 9B | Disjunction minimum core |
| THM-005 | LEM-001–002, THM-001–002 | 9B | Not separately formalized |
| LEM-003 | DEF-005 | 9C | Not separately formalized |
| THM-006 | LEM-003 | 9C | Representative-map sum and pending-subset bound |
| LEM-004 | DEF-006–008 | 9C | One-step monotone transformation and predecessor-fiber extrema |
| THM-007 | THM-002, LEM-003–004, THM-006; THM-004 for envelope | 9C | Prefix-cut/exposure steps and final-fiber extrema; no full induction |
| THM-008 | DEF-007 | 9D | Generic nested attained extrema |
| THM-009 | DEF-006 | 9D | Full scoped trace inclusion (given self-loops/endpoints) |
| THM-010 | DEF-001–007, lineage conservation | 9D | Exposure scaling core; no full typed renaming |
| THM-011 | THM-006, DEF-003, DEF-007 | 9D | Generic inclusion core only. Augmented domain supplied in prose |
| THM-012 | LEM-003, DEF-009 | 9D | Integer-coordinate strict-order and fiber-extremum cores |
| THM-013 | DEF-003, THM-005 | 9D | Finite-valued attained extrema contraction |
| THM-014 | All supporting results as scoped in conclusions A–D | 9F | Composition in prose; no unified Lean declaration |

All eighteen registered obligations (four lemmas and fourteen theorems) have written proofs under their final stated hypotheses. This does not mean eighteen complete theorem translations have been checked in Lean. The twenty-five exact formal declarations from 9E are separately inventoried in the proof manifest; their individual axiom dependencies are preserved. The eleven laws are a theorem-backed register, not eleven additional independent proof obligations.

### 9F.2 — Boundary and counterexample audit

| Excluded inference | Why the theorem does not establish it |
|---|---|
| General joint-trigger compromise reduces to singleton hitting sets | 9A.1 countermodel: binary union property fails; actual cut 2 versus singleton-derived infinity |
| Additional dependencies always strictly reduce resilience | THM-003 permits equality and requires the same adverse event |
| Governance and settlement conjunction equals their disjunctive minimum | THM-004 gives separate-root counterexample: conjunction cut 2, disjunction 1 |
| All bounded results are exact | THM-005: partially searched layers preserve only a certified interval |
| Pending or cumulative confirmed flow adds to tracked stock | THM-006: a 100-sat lineage with two confirmations has 200-sat cumulative flow, not 300-sat stock |
| Hidden history can be omitted from a Markov state | LEM-004: retaining only the best prefix can discard a feasible better continuation |
| All objective extrema share one trace | THM-007: separate traces attain 3 hours and 100 sat-hours |
| Higher nominal budget orders all adversaries | THM-008: disjoint restricted profiles can reverse the comparison |
| Trace inclusion always implies catalog/edge inclusion | THM-009: unreachable edges need not occur on complete traces |
| Earlier confirmation is universally safer | THM-011: earlier weaker replacement yields 2 hours/200 sat-hours versus 1 hour/100 sat-hours |
| Robust frontier equals intersection of individual frontiers | THM-012: individual frontiers are disjoint but robust frontier is nonempty |
| Narrower model family proves physical improvement or actual membership | THM-013: refinement changes alternatives, not necessarily architecture |

These are constructed mathematical countermodels or logical boundaries, not claims about attacks on real wallets. They show why the stated assumptions must be preserved. The original weaker interpretation of THM-011 is explicitly rejected and retained in the revision record.

### 9F.3 — Scientific closure and reproducibility

The scientific result has three distinct evidence layers:

| Evidence layer | Verified record | Scope |
|---|---|---|
| Computational corroboration | Phase 8F: 640 independently assessed randomized cells; 221,368 admissible traces in those cells; 120 metamorphic checks; 32 additional sensitivity cells; 24 frontier checks; 9 edge controls; no detected reference disagreements; 130 SDK tests per installed distribution | Bounded synthetic declared models; overlapping observations, not independent population samples |
| Deductive mathematical argument | Four lemmas, fourteen theorems and eleven conditional law entries in this document | Abstract model and algorithms under explicit hypotheses |
| Kernel verification | Lean 4.19.0: 25 registered declarations, 14 without axiom dependencies, 11 using only allowlisted standard logical axioms; zero unapproved dependencies | Exact declarations and scope of 9E; no whole-document or Python refinement claim |

The 9E closure head 5d34ae0098e0a169cdfb1d6fda77e54afd342269 passed all four workflows: [SDK](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49011420797), [prospective computational validation](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49011420808), [Bitcoin Core Regtest](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49011420864), and [Lean](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49011420809). The Lean replay report from job 150751383981 matches the archived successful audit JSON exactly. This is verified pre-9F evidence; the final candidate's CI is a separate check.

The completed Phase 9 written theorem is a finite-model correctness result. It explains why the specified mathematical assessment procedures compute their declared outcomes. It does not prove that a deployed architecture is correctly described by the input graph, that a reduction is physically realizable, that a wallet is non-bypassable or post-quantum secure, or that an adversary will follow the model. Unknown coverage remains unknown. Operational availability, fees, reorganization, adaptive control, actual recovery, cryptographic authenticity, financial loss and population-level exposure are outside the claim. No actual mainnet wallet campaign or transaction execution is authorized or performed by this proof.

Section 9F establishes a conditional integration of structural cut analysis, temporal accounting and adversarial objective optimization. The scientific assessment below distinguishes the prior mathematical techniques from the contribution of their application here.

**Reproduction and release boundary.** The exact computational record is [Phase 8F results](docs/PHASE8F_RESULTS.md) and its qualification JSON/provenance; the formal record is [verified axioms](reports/phase9e/verified_axioms.json), [Lean provenance](reports/phase9e/provenance.json) and the pinned verification protocol in 9E. The [Phase 9 closure register](reports/phase9f/closure_register.json) preserves the proof inventory and known verification baseline. This increment does not change the frozen engine, runtime SDK, schemas, Lean source, published v1.2.0 tag or historical evidence. Final candidate CI and explicit author merge approval are required before repository integration. The written proof is complete within its declared domain, not externally certified.

## Conditional principles of structural and temporal resilience

This section is the cumulative, theorem-backed summary of the mathematical relationships established in Phase 9. "Law" denotes a conditional mathematical identity, inequality or invariant in this document's explicitly defined model. It does not denote a new empirical law of nature, a universally valid security principle, a priority claim, or a guarantee about deployed systems. The underlying mathematics may be established in earlier literature; nomenclature here organizes this research programme, not ownership of mathematical ideas.

A law is admitted to the proved register only when its exact statement follows from a complete written proof identified below. Machine-checking and external review are separate evidence statuses. A candidate is not an established law. Stable law and theorem identifiers, hypotheses and excluded cases must be retained across revisions. If a result is narrowed or refuted, record the original statement and reason rather than silently deleting it.

### CRV-LAW-001 — Reduction and blast-radius superposition

**Status:** Deductively proved; selected formal statements kernel-checked (scope in 9E).

For the binary reduction and OR-incidence model, any family of initiating sets $(F_j)_{j\in J}$ satisfies

$$
\operatorname{cl}_D\left(\bigcup_{j\in J} F_j\right)
=\bigcup_{j\in J}\operatorname{cl}_D(F_j),
\qquad
B\left(\bigcup_{j\in J} F_j\right)
=\bigcup_{j\in J}B(F_j).
$$

**Foundation:** [CRV-LEM-001](#crv-lem-001--union-preserving-reduction-closure-and-blast-radius), DEF-001, H1. Valid for directed cycles and empty unions. Joint-trigger reductions and non-OR component failure predicates are not covered. This is set-union superposition, not linear additivity of cardinality or physical independence.

### CRV-LAW-002 — Residual-cut equivalence

**Status:** Deductively proved; selected formal statements kernel-checked (scope in 9E).

$$
\boxed{\kappa_{\mathcal T}(F;A)=\min_{T\in\mathcal T}m_T(F;A).}
$$

**Foundation:** [CRV-THM-001](#crv-thm-001--residual-minimum-cut--minimum-hitting-set-equivalence), CRV-LEM-001–002, DEF-001–004, H1. The two formulations have identical feasible initiating sets across the alternative targets and therefore identical finite minimum witnesses. Zero and positive infinity are included under the stated conventions. Unknown coverage is not infinity. The joint-trigger countermodel in 9A.1 demonstrates the boundary of the claim. The result does not establish correctness of every solver implementation.

### CRV-LAW-003 — Structural and residual-cut monotonicity

**Status:** Deductively proved; selected formal statements kernel-checked (scope in 9E).

For fixed root and component sets, prior failures, additional-root admissibility and adverse targets, adding incidence or binary reduction edges cannot increase the modeled residual cut:

$$
\bigl(\forall c\in C,\ I(c)\subseteq I'(c)\bigr),\ D\subseteq D'
\ \Longrightarrow\
\kappa_{I',D',\mathcal T}(F;A)\le\kappa_{I,D,\mathcal T}(F;A).
$$

Likewise $A\subseteq A'$ implies $\kappa(F;A')\le\kappa(F;A)$, and $F\subseteq F'$ implies $\kappa(F';A)\le\kappa(F;A)$.

**Foundation:** [CRV-THM-003](#crv-thm-003--structural-and-residual-cut-monotonicity), LEM-001, DEF-001–004, H1, H7. Equality is permitted. The prior-failure proof removes already failed roots from an old witness; it does not assume the additional candidate universe expands. These are unit-cost conditional cut inequalities, not probabilities or availability guarantees.

### CRV-LAW-004 — Disjunctive boundary minimum and settlement invariance

**Status:** Deductively proved; selected formal statements kernel-checked (scope in 9E).

$$
\kappa_{\mathcal T_g\cup\mathcal T_s}(F;A)
=\min\{\kappa_{\mathcal T_g}(F;A),\kappa_{\mathcal T_s}(F;A)\}.
$$

With fixed F, A, settlement targets and settlement blast-radius projection for every allowed additional-root set, $\kappa'_{\mathcal T_s}=\kappa_{\mathcal T_s}$. The composite disjunctive cut cannot exceed the settlement cut.

**Foundation:** [CRV-THM-004](#crv-thm-004--disjunctive-boundary-minimum-and-settlement-invariance), DEF-001–003, H1–H2. The equality for the composite is an OR-event relationship, not an AND-event relationship. A governance-only label does not establish that the settlement projection is fixed. A shared reduction or dependency reaching settlement can invalidate the invariance condition.

### CRV-LAW-005 — Modeled lineage value conservation

**Status:** Deductively proved; selected formal statements kernel-checked (scope in 9E).

For valid finite, causal, value-preserving one-to-one lineage, every initial asset has exactly one live representative at every stage. Thus

$$
\boxed{V_t=V_*,\qquad 0\le P_t\le V_*}.
$$

With authorization flow $A_t$ and confirmed flow $Q_t$, the derived pending-stock identity is $P_t=P_{t-1}+A_t-Q_t$, with $P_{-1}=0$. Pending value is included in tracked stock; cumulative confirmed flow counts transitions and may exceed the stock.

**Foundation:** [CRV-LEM-003](#crv-lem-003--acyclic-lineage-and-unique-live-representation), [CRV-THM-006](#crv-thm-006--conservation-of-modeled-lineage-value-and-pending-stock-accounting), DEF-005, H3. Applies to the declared initial cohort, not unresolved balances or network-wide value. Fees, splits, merges, reorgs and external value flows require additional accounting.

### CRV-LAW-006 — Exact structural-temporal recurrence

**Status:** Deductively proved; selected formal statements kernel-checked (scope in 9E).

With exact residual cuts and a finite nonempty admissible trajectory family over sufficient states, the recurrence extrema satisfy

$$
\boxed{
(J_1,J_2,J_3)=
\left(\min_f L_{N-1}(f),\max_f H_{N-1}(f),\max_f W_{N-1}(f)\right).
}
$$

The extrema range over reachable final states and have independently attaining trajectories. With $H_*=\sum_t h_t$ and conserved tracked value $V_*$, a derived exposure envelope is

$$
0\le J_2\le H_*,\qquad 0\le J_3\le V_*J_2\le V_*H_*.
$$

**Foundation:** [CRV-LEM-004](#crv-lem-004--exact-reachable-prefix-extrema-with-independent-witnesses), [CRV-THM-007](#crv-thm-007--exact-structural-temporal-objective-computation-and-attainment), THM-002, THM-004, THM-006, DEF-006–008, H1–H6. J1 excludes stage zero; cumulative exposure includes it. Separate extrema need not share a witness. The envelope concerns modeled vulnerability, not expected loss or confirmed spendability. Missing coverage, hidden path-dependent constraints and adaptive schedules fall outside the exact claim.

### CRV-LAW-007 — Adversarial feasible-family monotonicity

**Status:** Deductively proved; selected formal statements kernel-checked (scope in 9E).

For fixed payoff semantics and nonempty nested feasible trace families $\mathscr A\subseteq\mathscr B$,

$$
J_1(\mathscr B)\le J_1(\mathscr A),\qquad
J_2(\mathscr B)\ge J_2(\mathscr A),\qquad
J_3(\mathscr B)\ge J_3(\mathscr A).
$$

With all states initially available and self-loops at every incoming stage, trace inclusion is equivalent to state inclusion and inclusion of every corresponding stage edge set. **Foundation:** [CRV-THM-008](#crv-thm-008--monotonicity-under-nested-admissible-trajectory-families), [CRV-THM-009](#crv-thm-009--exact-trace-family-inclusion-from-states-and-stage-edges). Equality is permitted; higher budget alone does not guarantee nesting. Unknown is not a numeric extremum.

### CRV-LAW-008 — Value, clock and identity invariance

**Status:** Deductively proved; selected formal statements kernel-checked (scope in 9E).

Under matched fixed stage-local semantics, positive integer value and clock scaling satisfy

$$
(v,h)\mapsto(av,bh)
\quad\Longrightarrow\quad
(J_1,J_2,J_3)\mapsto(J_1,bJ_2,abJ_3).
$$

Consistent typed bijective identity renaming preserves the objective vector and maps attaining witnesses to attaining witnesses. **Foundation:** [CRV-THM-010](#crv-thm-010--value-scaling-clock-scaling-and-typed-identity-invariance). Scaling must stay within the valid domain; real elapsed-time constraints or value-dependent policies require separate analysis.

### CRV-LAW-009 — Conditional confirmation-timing dominance

**Status.** Deductively proved under the strengthened hypothesis of THM-011. The kernel checks generic predicate inclusion as a premise of the cut comparison (scope in 9E).

For matched fixed schedules E and L with equal-value live representatives paired by initial lineage, unchanged stage governance, common admissible traces, and early compromise implying late compromise on every relevant augmented set $F\cup X$ for $X\subseteq R\setminus F$,

$$
J_1(E)\ge J_1(L),\qquad J_2(E)\le J_2(L),\qquad J_3(E)\le J_3(L).
$$

**Foundation:** [CRV-THM-011](#crv-thm-011--conditional-confirmation-timing-dominance). This is a scoped sufficient condition, not a law that arbitrary earlier confirmation is safer. The proof explicitly supersedes the weaker reading restricted to admitted F alone.

### CRV-LAW-010 — Finite-family Pareto and robust-envelope characterization

**Status:** Deductively proved; selected formal statements kernel-checked (scope in 9E).

For known oriented vectors z on an evaluable finite strategy set K,

$$
\operatorname{ND}(K,z)=
\{s\in K:\nexists r\in K,\ z(r)\prec z(s)\}.
$$

For a fixed schedule with all declared scenario cells known, the robust oriented vector is $Z_i(s)=\max_{q\in\mathscr Q}z_i(s,q)$, and the robust frontier uses the same nondominance relation on these complete envelopes. **Foundation:** [CRV-THM-012](#crv-thm-012--finite-family-pareto-and-robust-envelope-correctness). Distinct tied identities remain distinct. Robust frontiers need not equal intersections of scenario frontiers; separate worst coordinates need not be jointly attained. Unknown strategies remain outside the corresponding evaluable domain.

### CRV-LAW-011 — Conditional completion-family refinement

**Status:** Deductively proved; selected formal statements kernel-checked (scope in 9E).

For a nonempty refined family $\mathcal M'\subseteq\mathcal M$ with a fixed modeled cut function k,

$$
\min_{\mathcal M}k\le\min_{\mathcal M'}k
\le\max_{\mathcal M'}k\le\max_{\mathcal M}k.
$$

**Foundation:** [CRV-THM-013](#crv-thm-013--conditional-refinement-of-finite-architectural-completion-families), THM-005. Narrower conditional ranges do not imply that any actual architecture improved or that it is included in the retained family.

### Final law-register status at Phase 9F

All eleven registered relationships have written deductive support within their stated hypotheses, including the explicitly strengthened LAW-009. They are conditional mathematical laws of the defined cybersecurity resilience model, not independent discoveries of physical laws or claims of originality. Machine-verification scope is recorded in 9E; final independent review remains pending. CSTRAT is deductively proved in 9F, with the law-specific hypotheses preserved.

Algorithm-correctness and bounded-search guarantees (THM-002, THM-005), though necessary to the overall theorem, are not counted as separate laws. The unified CSTRAT statement (THM-014) is the culminating theorem, not an additional independent law.

### Phase 9 closure criteria and status

The historical 9F closure register describes the state at registration. The audit below supersedes its pending literature assessment and qualifies the formal mapping. Full Lean formalization, Python refinement, independent human peer review and merge approval remain open. A green software workflow alone is insufficient for any of these conclusions.

## Source correspondence and computational baseline

| Mathematical object | Implementation reference |
|---|---|
| Closure, blast radius, target predicate and exact cut | [Frozen research engine](appendix_bcd_validation_engine.py), HypergraphSpec and solve_min_cut_id_mhs |
| Structural bounds, separate coverage and boundary cuts | [Structural SDK](src/crv/_structure.py), Graph, bounded_cut, assess |
| Evidence-conditioned completion extrema | [Completion assessment](src/crv/_dependency_completion.py) |
| Lineage, admissibility, recurrence | [Migration engine](src/crv/_migration.py), _lineage, _adversary, _optimize |
| Ledger and witness-attainment replay | [Reporting](src/crv/migration.py) |
| Goal matching and finite dominance | [Strategy assessment](src/crv/migration_strategies.py) |
| Trace inclusion and robust envelopes | [Sensitivity](src/crv/migration_sensitivity.py) |
| Separate exhaustive reference | [8F.3 oracle](examples/reference_validation.py) |
| Scaling and integrated qualification | [8F.4 results](docs/PHASE8F_RESULTS.md), [exact aggregate](reports/phase8f/verified_qualification.json) |

The Phase 8F baseline records 130 tests per installed distribution across Python 3.11–3.14; 640 randomized reference cells; 221,368 enumerated admissible traces in those cells; 120 metamorphic checks; 32 additional sensitivity cells; 24 frontier checks; nine edge controls; zero detected reference mismatches. The counts overlap and do not establish universal correctness.

Phases 9A.1–9F establish CRV-LEM-001–004 and CRV-THM-001–014 deductively under their explicit hypotheses, including the strengthened THM-011 condition recorded in 9D. Eleven conditional mathematical laws have written deductive support. Twenty-five selected Lean declarations have passed kernel and axiom verification, with exact coverage recorded in 9E; the written proofs have not undergone external review. CSTRAT is the unified written theorem, not a complete machine-checked refinement proof. Existing formal/computational results are preserved as evidence for their specific earlier statements, not transferred automatically to these theorem formulations.

## Scientific Originality, Theoretical Significance and Research Contributions

**Review basis, 12 December 2026.** This is a mathematical and computational reanalysis of the [complete 9F text at ccf3a8a34a05accbe26d17ec1a547ae9101c3e07](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/ccf3a8a34a05accbe26d17ec1a547ae9101c3e07/MATHEMATICAL_PROOFS.md). The earlier statements, proof inventory and scope descriptions remain recoverable there. The reanalysis was AI-assisted, with separate derivations and a fresh calculation from the registered seed protocol. It has no claim to independent institutional replication or human peer review.

**Finding.** The strongest contribution is a conditional method for comparing fixed migration plans. It connects the number of additional initiating failures needed for a specified event to the time and value carried by vulnerable live assets. The distinction between an attainable scalar extreme and a jointly realizable vector matters at both the trajectory and scenario levels. The mathematical techniques have substantial precedent. The audit also identifies when the temporal model cannot distinguish two adversaries, which materially changes the interpretation of the experiments.

### 9.1 Mathematical audit findings

#### Definitions and quantifiers

| Definition | Audit and operative reading |
|---|---|
| DEF-001 | Reachability follows the declared implication direction. Cycles, shared roots and an empty component set cause no problem. Root labels distinguish initiators without supplying a statistical model. |
| DEF-002 | The event is an OR of ANDs. Redundant targets leave feasibility unchanged. An empty family is false. An empty individual target would be true at every state and is excluded. |
| DEF-003 | Prior roots need not lie in A. Charge initiators outside F, even when closure already contains some of them. Such redundant roots cannot occur in a unit-cost minimum. With A = R, nonempty incidence and a nonempty target family imply a finite cut by choosing all remaining roots. |
| DEF-004 | Hit constraints apply separately within each alternative. Intersecting constraints across all targets would change the adverse event. Minimum means least cardinality, whereas inclusion-minimal only rules out a proper feasible subset. |
| DEF-005 | The original definition left “initial assets have no predecessor” and the index domain to LEM-003. Both are now explicit. Without the former, a predecessor link into an initial identity need not satisfy the successor timing rule. Pending includes a later-confirmed successor until its confirmation. |
| DEF-006 | The original quantifier “∀ t ≥ 1” accessed undefined entries after the horizon. It now ranges from 1 through N−1. The acquisition cap is a nonnegative integer distinct from a confirmation index. Irreversibility concerns initiators. Empty profiles remain unresolved. |
| DEF-007 | Strict comparison excludes equality to the threshold. A zero-dwell transition can set J1. An empty cohort forces J3 to zero even when governance alone yields positive J2. With no targets anywhere the vector is $(+\infty,0,0)$ on a nonempty family. |
| DEF-008 | Initialize J1's prefix with infinity and both exposure sums with stage-zero rewards. Keep a witness per state **and coordinate**. A witness proves feasibility and score. The induction supplies optimality. |
| DEF-009 | “Values and policies” now explicitly refers to the initial assets. Replacement policies may differ. Fix the goal across schedules and scenarios. Set normalization removes ordering and duplicates, but adding a redundant superset target can change the goal without changing any cut. In particular zero shortfall need not imply goal equality on zero-value lineages. |

H1–H7 are sufficient packages. Their individual clauses do different work.

| Group | What is needed and what can be weakened |
|---|---|
| H1 | Relational images distribute over unions even on infinite sets. Reflexivity and transitivity supply closure laws. Finiteness ensures exhaustive termination. Feasible-family equality transfers any common cost, but dropping irrelevant roots from **every** optimum needs strict improvement on deletion. A zero-cost irrelevant root may tie. |
| H2 | Stipulate which modeled event is adverse. Disjunction alone gives the minimum identity. Equal settlement projections suffice for equal predicates, but even two different singleton predicates can have equal cut one. |
| H3 | Strictly increasing entry times and the predecessor/successor rules give unique representatives. Value preservation gives stock equality. Nonnegativity gives subset bounds. Integer values are convenient for satoshis, while the sum arguments also work for nonnegative real values. |
| H4 | The recurrence needs exact prefix extension and attained extrema. It tolerates unreachable states. THM-009 uses stronger reachability to recover the catalog from paths. For recovering state and edge inclusion from trace inclusion, it suffices that every source state and edge occurs on a complete source trace. The converse needs compatible initial and terminal semantics. |
| H5 | Coverage and zero unresolved value govern what may be reported as complete. An exact numerical optimization on an incomplete declared submodel can still omit the actual limiting dependency. |
| H6 | A successful exact calculation is required where CSTRAT claims algorithmic exactness. The proof derives optimality from specified operations. H6 assumes faithful arithmetic and completion, never agreement with the answer. Bounded search has its own invariant. |
| H7 | Match payoffs on common traces for THM-008, transport all data for THM-010, and compare live representatives under common states and clocks for THM-011. The intervention determines what may vary. |

#### Proof checks and countermodels

**Structural block.** LEM-001 and LEM-002 survive by moving the existential origin of a path through a union. Equivalently, write the component failure predicate as a disjunction over its singleton triggers. Substitute true for failures in F and false for unavailable additional triggers. Each unsatisfied component in one target now gives one positive clause. Satisfying the conjunction with the fewest additional true variables is exactly THM-001. Empty conjunction, empty clause and empty outer disjunction give zero, infeasibility for that target and global infinity respectively. In the joint-trigger example the pair succeeds without a true singleton clause. For equivalence for **all** single-component queries at F empty, equality between the actual blast radius and the union of singleton radii is also necessary for pointwise feasibility equivalence, by testing each component on each set X. A binary graph is one sufficient representation.

THM-002 preserves all least-cardinality sets by deletion. THM-003 must remove newly prior roots from the old witness. Its event restriction can be weakened to implication on the candidates that matter. In THM-004 the original “two distinct root-dependent components” could share a root. The example now stipulates separate singleton dependencies, no reductions and an unrestricted empty-prior query. If both used a, even their conjunction would cost one.

THM-005 needs a completed rejection of every size **below** the lower endpoint. For example, let the singleton footprints on a six-component target be $\{1,2,3,4\}$, $\{1,2,5\}$ and $\{3,4,6\}$ in that order. Greedy takes three roots. The last pair alone covers the target. A budget of five tests rejects three singles and two pairs. Returning $[2,3]$ is sound, advancing to three is false. For a one-root witness no smaller positive layer exists. THM-013 applies THM-005 to retained members with unchanged bounds. A new looser interval for the very same true cut can expand the reported enclosure.

**Temporal block.** In LEM-003 the half-open intervals telescope path by path. At a confirmation followed by immediate reauthorization, the old pending amount leaves and the new one enters in the same stage. THM-006's balance is an identity in the integers, with a nonnegative result. The example with two 100-satoshi confirmations correctly gives cumulative flow 200 and stock 100. The fee example loses one unit. LEM-004 uses the exact prefix decomposition, not independence between stages. A hidden resource invalidates the substitution of one history for another. THM-007 then uses a disjoint partition by final state. Its two traces give $(0,3,0)$ and $(0,1,100)$, so the displayed vector of extrema is unattainable as a joint payoff. Stage cuts $(1,2)$ with dwell $(2,0)$ at threshold two correctly give $(2,2,0)$ for the empty cohort.

**Comparison block.** THM-008 survives by reusing each old witness. The disjoint budget profiles reverse all three inequalities one might infer from budget alone. THM-009's missing-loop example leaves only the constant a trace. Only the source profile needs the loop construction for a one-way inclusion proof. THM-010 preserves the entire attainable set under typed transport. Positive scaling preserves the order of scores, while zero value scaling would collapse ties and zero clock scaling violates DEF-005.

THM-011's 9D repair stands. At budget zero the earlier weak successor changes the intermediate residual cut from two to one despite identical current compromise truth values. The reported exposures of 2 versus 1 hours and 200 versus 100 satoshi-hours follow directly. The augmented condition is **sufficient, not necessary**. For instance, let an initial singleton settlement trigger a be replaced by a singleton b at stage 1 in E and stage 2 in L, with authorization at stage 0, empty governance, no reductions, only the empty state and equal positive dwell. Having b alone can distinguish the predicates at the intermediate stage, but both residual cuts are one. More generally, the cut order for one pair is equivalent to requiring, for each early feasible X, **some** late feasible Y with $|Y|\le |X|$. One direction chooses a late minimizer, the other applies the condition to an early minimizer, with infeasibility handled vacuously. THM-011 chooses Y = X. Its conclusion does not require a calendar order by itself. To attribute an effect solely to timing, hold the successor policies fixed and vary only confirmation indices.

THM-012's nonexclusive tie argument is corrected in place. Recalculation gives scenario fronts $\{r\}$ and $\{s\}$ with robust front $\{r\}$. The old LAW-010 phrase “are not intersections” is now “need not equal intersections” because a single scenario gives equality. The two-scenario unattainability example follows by splitting THM-007's two traces. Union here means union of **complete paths**. Combining edge sets can create new paths by switching scenarios midway. For example, with loops everywhere and three stages, one relation permits only the extra edge a to b at stage one and the other only b to c at stage two. Their edge union admits $(a,b,c)$, absent from both original families.

**Composition.** THM-014 is acyclic under the ledger in 9F.1. A supplies exact residual minima to B only on the exact branch. B uses fixed policies from H3 and DEF-005, not a deduction of policy independence from conservation. C applies B separately on each evaluable schedule/scenario cell, then applies the order argument. D collects implications with their own premises. Neither empirical performance nor a formal proof of a smaller proposition is a premise. A finite interval can sometimes decide a threshold test ($U<\tau$ or $L\ge\tau$), but this does not license replacing the exact J1 recurrence with an endpoint. No registered theorem conclusion required retraction under the clarified hypotheses.

### 9.2 Relationship to established mathematical literature

**Search and comparison method.** The targeted review used publisher records, public papers, institutional repositories, standards, bibliographic indexes and preprint records available by 12 December 2026. Searches combined terms for hypergraph transversals, diagnosis, common causes, shared-risk groups, attack graph minimization, timed attack trees, cumulative vulnerability exposure, dynamic programming, incomplete state spaces, point-based minmax efficiency, quantum-safe dependency scheduling, migration liveness and formal refinement. Selection turned on the decision variable, admissible family, order of quantifiers, objective and assurance boundary. DOI metadata establishes publication identity. Where only an abstract or summary was available, the comparison is limited to its stated method. This is a structured comparison, without a systematic-review completeness or priority claim.

**Equivalent mathematical objects.** In the following comparisons, “equivalent” concerns the displayed optimization or proof step, with the domain translation specified.

| Earlier formulation | Translation to CRV | Limit of equivalence |
|---|---|---|
| Set cover and transversal generation [1–3] | Fix T and F. Rows are residual components, columns are available roots and an entry is one for a singleton hit. Cover all rows with the fewest columns, or intersect every row's support. | Diagnosis often asks for every inclusion-minimal explanation. CRV takes the least cardinality over alternative targets. For edges $\{a,b\},\{a,c\}$, both $\{a\}$ and $\{b,c\}$ are minimal, only the former minimum. |
| Fault trees, shared-risk groups and attack graphs [4–6] | Each component expands to an OR of initiating events. Repeated root variables encode shared causes. AND within targets and OR across them give a monotone Boolean top event. | The cut is a minimum true assignment under conditioning. It is neither a probability nor necessarily a graph edge separator. Hitting every attack path with a defense [6] has different decision semantics from compromising one alternative. |
| Authorization logic [7] | Governance and settlement are separate adverse predicates. The experimenter specifies their composition. | No derivation proves that a request is authorized, that an enforcement mechanism implements the predicates or that an alternative route cannot bypass them. |
| Conserved markings, dynamic programming and weighted paths [8–10] | A lineage holds one live representative at a time. Stage-state pairs form a layered DAG. H and W are longest additive path scores, L is a minimum over path bottlenecks. | The lineage proof is direct. No general Petri net analysis is needed. The minimum over paths of their minima is distinct from maximizing a bottleneck. |
| Dynamic attacks and cumulative vulnerability management [11–14] | Time-dependent paths, resource-sensitive exposure and multiple objectives already occur in cybersecurity. | Minimum time to compromise, graph blocking, temporal centrality and operational remediation priorities answer different questions from maximizing below-threshold live value over a declared trace family. |
| Pareto efficiency and point-based minmax robustness [15,16] | Orient the first coordinate by negation. Take each coordinate's worst scenario before testing efficiency. This is the finite-scenario point-based minmax construction. | It discards cross-coordinate dependence. Efficient in every scenario, efficient on a set-valued outcome and efficient on the coordinatewise envelope are different requirements. |
| Partial-state reasoning [17] | Alternative admissible descriptions represent unresolved information. Elimination restricts the possible images of a fixed query. | CRV enumerates a catalog and computes range bounds. It does not decide realizability over all implementations of a partial specification. |

**Closest migration work.** Crypto agility already includes replacement of algorithms across dependent systems while preserving operations [18]. Loebenberger et al. [19] formalize migration precedence graphs and study structural complexity. Their edge constrains the order of changes. In DEF-001 an edge propagates a stipulated failure, and DEF-005 supplies the schedule separately. The two edges cannot be interchanged. Sharma et al. [20] are a particularly close comparison. They combine cryptographic dependencies, graph centrality, risk-weighted reverse topological scheduling, interoperability and cumulative quantum exposure. This precludes claiming that graph-based migration plus cumulative exposure is itself new. Their reported scheduling problem does not establish the CRV identity between a conditioned initiating-root query and the stage reward used in a fixed-schedule extremum. A numerical comparison would require a common translation of risk scores, precedence and event semantics.

In blockchain research, transition downtime [21], probabilistic migration liveness [22], governance and staged transition design [23] and asset-level quantum exposure estimates [24] already address important parts of the question. CRV assumes the declared confirmations and studies the resulting live representatives. It cannot infer a liveness probability, empirical exposure population or feasible upgrade window from those assumptions. Lean's proof architecture [25] and a system refinement project such as seL4 [26] also illustrate the difference between checking mathematical declarations and establishing an implementation chain.

**Prior work within the programme.** The [pre-audit repository description](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/ccf3a8a34a05accbe26d17ec1a547ae9101c3e07/README.md) already attributes residual cuts, temporal compromise and asset exposure to Paper II and the earlier computational programme. The [8F record](docs/PHASE8F_RESULTS.md) predates the Phase 9 proof. This internal chronology rules out treating every element of the application as a Phase 9 invention. The specific advance here is the explicit correctness argument, scope, countermodels and discriminating tests. The repository's account is used for chronology, without treating linked manuscripts as independent validation.

### 9.3 Originality assessment

Each row assigns the principal classification. **Established** means established mathematical result. **Adapted** means established result adapted to cybersecurity. **Application** means application-specific mathematical formulation. **Integration** means integration of previously separate mathematical frameworks within the stated method. The other proposed categories require more evidence. In particular, no row warrants a claim of potentially original general mathematics on this search. There is insufficient evidence to establish priority for the exact joint specification. A nontrivial methodological extension over the closest competing method would require an explicit comparison of expressiveness or results.

| Result | Classification | Reason and antecedents |
|---|---|---|
| THM-001 | Adapted | Positive clause satisfaction and set-cover transposition [1–4] with prior failures, allowed initiators and alternative events. |
| THM-002 | Established | Cardinality ordering plus deletion of empty columns. The all-witness conclusion needs the whole first successful layer [1,3]. |
| THM-003 | Adapted | Monotone Boolean propagation [4,5] and restriction of an old witness after conditioning. Strict improvement is unnecessary. |
| THM-004 | Application | The minimum of an OR is elementary [4]. The choice of boundaries and settlement projection makes the claim specific to this assessment [7]. |
| THM-005 | Established | Feasible incumbents, exhausted search layers and pointwise interval extrema [1,3,17]. No approximation ratio follows. |
| THM-006 | Application | A one-representative invariant and stock-flow accounting [8] specialized to authorized and confirmed replacements. |
| THM-007 | Integration | Bellman decomposition [9,10] uses residual cuts [1,4] and live asset weights [8]. The stage-zero convention and exposure bound specify the bridge. |
| THM-008 | Established | Restriction of an attained extremum with fixed payoff [9,16]. It does not order unmatched budgets. |
| THM-009 | Established | Project full paths onto states and consecutive pairs. Extendibility recovers every source edge. This elementary relation argument applies to the layered setting [10,12]. |
| THM-010 | Established | Homogeneity of sums and maxima and transport along isomorphisms [9,10]. The unit convention is application-specific. |
| THM-011 | Application | Pointwise implication transfers to a minimum-cost order. Matching moving representatives across all augmented queries is the substantive modeling condition [4,7,19,20]. |
| THM-012 | Established | Finite nondominance [15] and point-based minmax efficiency [16] after orienting J1. The terminal mismatch cost is an application choice. |
| THM-013 | Established | Restricting the domain contracts the range hull. Partial-state analysis [17] motivates the interpretation, without being required for the inequality. |
| THM-014 | Integration | Composition of [1–10,15–17] for a fixed migration problem with close application precedents [18–24]. No new general complexity or cryptographic security bound. |

| Register | Classification | Most precise description and basis |
|---|---|---|
| LAW-001 | Established | Union identity for relational images, applied to common failure propagation [4,5]. |
| LAW-002 | Adapted | Minimum-transversal equivalence on residual clauses [1–3,6]. |
| LAW-003 | Adapted | Conditional cut monotonicity for an unchanged or pointwise enlarged adverse event [4,5]. |
| LAW-004 | Application | Disjunction identity and a sufficient settlement invariance criterion [4,7]. |
| LAW-005 | Application | Live-stock invariant, pending bound and balance at confirmation [8]. |
| LAW-006 | Integration | Three scalar path recurrences and an asset-time envelope [8–10,14]. |
| LAW-007 | Established | Nested extrema and extendible path projections [9,10,12]. |
| LAW-008 | Established | Scaling identities and invariance under typed relabeling [9,10]. |
| LAW-009 | Application | Conditional timing comparison under matched residual predicates [4,19,20]. |
| LAW-010 | Established | Pareto filtering of worst-coordinate vectors [15,16]. |
| LAW-011 | Established | Monotonicity of lower and upper extrema on a restricted domain [17]. |

The four lemmas carry no separate priority claim. LEM-001 is a relational identity, LEM-002 its transversal reading, LEM-003 a causal path partition, and LEM-004 a finite optimal-substructure argument. The citations identify antecedents or neighboring models. They do not attribute the CRV theorem statements to those authors.

**Terminology decision.** The former heading “Foundational Mathematical Laws of Structural and Temporal Cybersecurity Resilience” suggests a broader domain than the proofs support. “Conditional principles of structural and temporal resilience” better describes the register. Retain CRV-LAW identifiers for stable citation and use “law” locally for the proved conditional relationship. In a paper use the last column's more precise terms. In particular a conservation identity is an invariant of a declared ledger, and an optimization convention does not acquire empirical status through repeated simulation.

### 9.4 Principal scientific contributions

1. **A specified interface between structural and temporal assessments.** Residual cuts count extra roots after F, while the trajectory budget restricts F itself. Conflating these sets can turn an attainable extra-root compromise into apparent infinity. For example, when only a may initiate a trace and the only settlement dependency is b, the cut at F = {a} is one with A = R and infinite with A = {a}. The two queries answer different questions.
2. **A checkable account of exposure.** Live representatives remove confirmation double counting. The stage-wide disjunction supplies an upper bound on the asset-weighted objective. The counterexamples identify which outputs cannot be interpreted as a realizable history.
3. **A conditional comparison procedure.** Matching, normalized goals, explicit unknowns and separate worst-case witnesses specify the domain on which candidates can be compared. A bounded search result carries a different certificate from an exact trajectory optimum.
4. **A falsifiable benchmark interpretation.** The replay in §9.7 reconstructs the randomized report by an alternative calculation. The corollaries below explain which comparisons are structurally incapable of revealing a mobility effect. This is a more informative test of the model than a pooled mismatch count alone.

The possible research contribution beyond these established properties is improved discrimination among plausible plans compared with simpler ranking rules. That hypothesis requires matched external cases and competing baselines. Neither adoption nor better operational outcomes have been demonstrated.

### 9.5 Theoretical significance

CSTRAT's value is that each step has an explicit input and output condition. It also allows the following sharper consequences. These are audit derivations from the registered results, outside the 25 Lean declarations and the original theorem count.

**A. Transition rules cannot change J1 at fixed state set under DEF-006.** For a fixed schedule,

$$
J_1=\min_{1\le t<N}\min_{F\in\mathcal F}k_t(F).
$$

Every trace uses a listed state, giving one inequality. A constant trace at the minimizing state attains the reverse inequality, including the all-infinite case. Thus a change to edges alone that preserves all constant traces cannot change J1. More generally it suffices that every relevant stage-state pair occurs on some complete trace. With all subsets of R of size at most b admitted and unrestricted residual queries, each inner minimum is $\max(0,k_t(\varnothing)-b)$, with infinity unchanged. Indeed an F followed by a feasible X costs at most $b+|X|$ from scratch. Conversely, choose up to b members of a least cut as F and the remainder as X. If the original event is unreachable, no such union can succeed. This shortcut need not hold for restricted initiating roots.

**B. Persistent and static worst cases coincide at matched state sets.** For a persistent trace, every $F_t$ is contained in its final state. Replacing the trace by the constant final state weakly decreases all stage cuts by THM-003 and weakly increases both exposure sums by nonnegativity. That constant trace is available statically. Conversely all static traces are persistent. Hence all three extrema coincide, even with a nonnegative acquisition cap on later steps. This argument uses unrestricted initial choice within the same catalog and no cost for failing early. A prescribed initial state or a cumulative resource cost can invalidate it.

**C. A shared maximizer can mask mobile behavior.** In the randomized fixtures both assets switch together from singleton settlement events to the conjunction of those same two components. Governance is common throughout. For each exposure coordinate separately, a constant state suffices even for the mobile maximum. Before the switch the local reward per hour is stationary, and afterwards the two assets share the same event. If some state triggers the post-switch threshold, that state also puts **both** earlier assets below threshold by event inclusion, attaining full exposure throughout. If none does, the later reward is always zero and a fixed pre-switch maximizer suffices. This proof uses the common governance and simultaneous switch in the generator. It says nothing about a rotating policy.

**D. Separating example.** In the [rotation study](examples/migration_sensitivity.py), positive dwell weights are 1, 2, 1 on successive distinct single-root policies a, b, c for one 100-satoshi lineage. At threshold one and budget one, the best static or persistent exposure is two hours by selecting b. A mobile adversary can occupy a, b, c successively for four hours. Accordingly J3 rises from 200 to 400 satoshi-hours, while J1 stays zero. This gives a testable distinction between a bottleneck and a cumulative quantity without changing the graph or nominal budget.

### 9.6 Cybersecurity and cryptographic migration significance

For a proposed migration, first specify the adverse act at each boundary. A different primitive can share a failure root with its predecessor. Conversely, adding a genuinely independent requirement changes the adverse target, so THM-003's fixed-event comparison cannot decide that design change on its own. The settlement ceiling applies only if direct settlement compromise is independently sufficient for the modeled adverse outcome.

For each plan report additional root count, hours, satoshi-hours and any terminal mismatch separately. A lower stock of pending replacements can coexist with greater exposure under a weaker confirmed policy. Threshold crossing is a modeling convention. A satoshi-hour under threshold is neither a theft probability nor a forecast of lost principal. The declared graph, clock, evidence coverage, authorization policy and transition constraints require separate validation. No operational conclusion about a particular wallet or a post-quantum protocol follows from a synthetic rank.

### 9.7 Formal and computational evidence

#### What the kernel checked

The [source](verification/lean/CRV.lean), [toolchain](verification/lean/lean-toolchain), [workflow](.github/workflows/lean.yml), [audit program](verification/lean/audit.py) and [original register](https://github.com/dfeen87/Cryptographic-Resilience-Validation/blob/ccf3a8a34a05accbe26d17ec1a547ae9101c3e07/verification/lean/proof_manifest.json) were unchanged between the successful 9E head and the audited 9F head. The original register's `candidate_pending_kernel_verification` was a registration-time label. The current register updates descriptive metadata only. The preserved 9F ledger is historical, including its pending assessment flags.

The audit compared the 25 declaration names, 25 print commands, manifest and reported keys, inspected their types and proofs, and reran the log parser on the printed axiom lines from [job 150750770421](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49011231635/job/150750770421) and [job 150752897352](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49011888088/job/150752897352). Both regenerated the archived JSON byte for byte. The [failed attempt](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49011140863/job/150750460560) actually reports a type mismatch at line 177 and `sorryAx` for two declarations. Neither appears in the corrected reports. The audited PR checkout was GitHub's test merge `dc939dcd8d78704b2953c95b9ac63ccd052223c4` against the 8F baseline. This is CI provenance, separate from merging the PR.

| Independently compared item | Observation |
|---|---|
| Lean version in both successful logs | 4.19.0, Linux x86-64, compiler commit 6caaee842e94 |
| Source SHA-256 recomputed | `22273b0aa69f9f99d7d09edcba97b1f08f5fd363e5d9958bf381cc1e32f655c3` |
| Report SHA-256 recomputed, including newline | `ff1bcce55bcc8a240e892aa7bb6cafdf304c27257a1fb9506dc9975f2a22f4d5` |
| Distribution SHA-256 observed in both logs | `6fe3ce97a58f44e2b3567d455b994eacec5bfe9ae7774f2a573444480ba813fe` |
| Disjoint dependency classes | 14 none, 7 propext with Quot.sound, 1 propext alone, 1 Quot.sound alone, 2 all three including Classical.choice. Zero outside the allowlist. |

**Full statements within a representation.** The five LEM-001 declarations prove the relational assertions once reachability is supplied. The single-target residual equivalence applies even to arbitrary X, with admissibility enforced by the family predicates. THM-009 is fully represented on a positive bounded horizon by functions restricted to in-range indices. The source profile supplies loops and typed endpoints. No loop premise on the destination is needed for that direction.

**Supporting components.** The table in 9E lists all declarations. Four translations merit particular care.

- `residual_cut_equiv` equates propositions at a proposed Option Nat value. It does not construct that value, enumerate cuts, or prove correspondence between Python tuples and all finite sets. `exact_cut_union` takes exact input cuts. The prior-failure witness deletion and settlement projection proofs remain on paper.
- `lineage_value_conservation` sums a mapped list and would still hold with duplicate representatives. `pending_le_tracked` masks a list by a Boolean. Neither proves that actual pending successors inject into live predecessors, or that the list is the live inventory.
- The extremum declarations take attainment as data. The fiber theorem works on tagged pairs and needs a written identification with prefixes or scenario traces. The exposure scaling lemma permits a zero multiplier on a natural score. It does not transport the feasible family or prove clock validity.
- The former wording “Explicit augmented candidate domain” overstated `timing_residual_order`. Its variables are a type X, two predicates, a cost and two exact cuts. It reuses `exact_cut_antitone`. Nothing in that type forces X to range over all additional sets. The instantiation and the lift through governance, thresholds and trajectories are substantive written steps. Similarly integer coordinates in the dominance declarations omit negative infinity, and natural completion scores omit positive infinity.

**Unformalized obligations.** THM-002, THM-005, LEM-003, full horizon induction, the schedule-level comparisons, the complete frontier algorithm and CSTRAT still require formalization. The workflow pins a version and records a download hash. Its text scanner checks current declaration spelling, forbidden tokens and reported names, without comparing elaborated propositions to a frozen specification. Name-preserving weakening could pass this check. No kernel was run locally in this review. The fresh compilations cited above were executed by GitHub Actions. There is no verified parser, executable refinement, authenticated architectural inventory or proof of deployed enforcement.

#### Computational reconciliation

The [qualification](reports/phase8f/verified_qualification.json) for `d294012ce12edea48a73002c1ad43a965d4c0af3` has recomputed SHA-256 `5c796fe401cd0981e6104ceabb4730ff09afcafae54cbd7e71985d4acff952a3`. The exact JSON, digest and four component report hashes matched all four logs in [run 49007641418](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49007641418), jobs 150738894279, 150738894071, 150738894371 and 150738894311. Each logged two runs of 130 tests. The [provenance](reports/phase8f/qualification_provenance.json) originally recorded seven 8F.4 archive entries. The listing at this audit contained all seven with matching metadata **plus** [Python 3.13 timing artifact 16629954623](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49007641418/artifacts/16629954623), reported archive SHA-256 `c5b17bf9881e6575185c0ff561b4c71502d5aa4c2e65ac5f7ef84b6b6898c379`. The original observation is retained. Archive metadata was checked separately from the file hashes. No ZIP bytes or timing samples were independently validated.

| Population and check | Reconciliation | Inference |
|---|---|---|
| Randomized cells | 5 seeds × 8 trials × 2 graphs × 2 timings × 4 profiles = 640. The [reference](examples/reference_validation.py) reuses the [generator's](examples/randomized_validation.py) cells. | A second implementation, with shared fixtures and assumptions. Only 40 base architectures. |
| Admissible trajectories | 160 static-zero, 1,132 static-one, 4,048 persistent-one, 216,028 mobile-one = 221,368 occurrences across cells. | Paths recur across schedules, graphs and nested families. No transformed or ancillary cases in this denominator. |
| Metamorphic comparisons | 40 base/early/mobile cells × 3 transformations = 120. | Value, dwell and renaming checks support THM-010 within the selected domain. |
| Sensitivity and frontiers | Budget study 6 × 3, rotation study 2 × 7 = 32 cells. One objective and one goal-aware check per scenario, plus two robust checks per study, give 2 × (3 + 7 + 2) = 24 fronts. | Frontier checks reuse the cells. Unresolved outcomes test status handling. These are not 24 additional schedules. |
| Edge controls | Seven rotation scenarios on the first strategy, plus empty state family and empty inventory with empty governance = 9. | The seven rotation controls revisit sensitivity cases with additional checks. Empty state family is unknown, empty targets can have infinite cut. |
| Structural scaling | 4, 8, 12, 16, 20, 24 disjoint roots yield [4,4], [8,8], [6,12], [4,16], [4,20], [3,24]. | Each optimum equals the root count. For these fixtures the first unfinished layer after 2,048 tests gives the lower bound, with exact small cases. |
| Migration and caps | 19 [closed-form cases](examples/scaling_validation.py) and four rejections covering nine roots, excessive state count, residual work and 56 strategy/scenario cells. | With n disjoint roots, budget b and N stages, J1 = n−b. Positive b yields N−1 hours and 100(N−1) satoshi-hours, otherwise both vanish. Rejections are contract checks. |

The registered harness detected **zero** reference disagreements. Its count is a successful completion indicator because a discrepancy raises an exception. It is not an estimated error rate. The reference uses Warshall reachability, all root subsets and full Cartesian trace enumeration, separate from production prefix optimization. Witness replay verifies reported scores. Neither test can validate an assumption shared by all implementations.

**Independent reconstruction.** From the repository root, run `python3 verification/phase9/replay.py` with Python 3.11 or later. The [standalone program](verification/phase9/replay.py) imports neither SDK nor archived reference. It regenerates the specified draws, propagates ancestors in the generator's topological order, builds inclusion-minimal transversals and scores every admitted path under each graph/timing pair. For monotone events a residual minimum equals the minimum number of missing roots among minimal true sets. Indeed the union of F and any successful augmentation contains such a set, and adding the missing members suffices. Here additional roots are unrestricted. The program reuses each profile's path list across four graph/timing cells and reproduces the entire canonical 8F.2 report digest `3e9e4bf7779666e4032b0e353091496e7fd93de39a3946985309a9537c907b90`, the 8F.3 randomized trace total and all six scaling intervals. It intentionally shares the sampler specification and serialization format. The remaining counts above were checked against source and CI records, without claiming a second independent rerun of every auxiliary suite.

| Matched intervention | Pairs | Strict J1 | Strict J2 | Strict J3 |
|---|---:|---:|---:|---:|
| Added governance incidence | 320 | 48 | 20 | 20 |
| Earlier confirmation | 320 | 48 | 10 | 10 |
| Static zero to static one | 160 | 160 | 57 | 57 |
| Static one to persistent one | 160 | 0 | 0 | 0 |
| Persistent one to mobile one | 160 | 0 | 0 | 0 |

These are 1,120 paired vectors and 3,360 coordinate comparisons on the same cells. The three nested rows sum to the archived 480 comparisons. **All strict changes in that pooled group came from the budget change.** The 27 strict governance reductions in 40 graph pairs use a separate boundary query. They do not imply 27 improvements in temporal outcomes. The fixed settlement projection explains the unchanged direct settlement cuts. Sections 9.5B–D explain why the two zero rows coexist with a strict mobility effect in the rotation study.

At the audited 9F head, [SDK](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49011888149), [computational validation](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49011888151), [Regtest](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49011888076) and [Lean](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49011888088) all passed. The first audit revision [dbb8ef2](https://github.com/dfeen87/Cryptographic-Resilience-Validation/commit/dbb8ef2a9c63506b0bd7a2deb16c36a64f563db3) passed the [Lean replay](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49014106058/job/150760043475) with identical report bytes. Its [integrity check](https://github.com/dfeen87/Cryptographic-Resilience-Validation/actions/runs/49014106235/job/150760043733) rejected a navigation link added to the indexed README. This revision restores the original README bytes and preserves the Phase 7F index. Follow the [compatibility note](MATHEMATICAL_PROOFS.md) or the [8F record](docs/PHASE8F_RESULTS.md) to this document. Check identities for the resulting head are recorded on [PR #27](https://github.com/dfeen87/Cryptographic-Resilience-Validation/pull/27).

### 9.8 Scientific limitations and open problems

- **Mathematics.** Characterize the weakest useful timing condition for cumulative objectives, Pareto sets of jointly attainable payoffs, and threshold bounds under partial cut certificates. Extend the ledger to fees, splits, merges, reversal and uncertain confirmation. Joint triggers need a richer predicate than singleton incidence.
- **Formal assurance.** Construct the cut witness from a finite enumeration, formalize causal lineage, induct over reachable prefixes, encode extended orders, and compose these results. Bind statement types to the manifest and prove refinement through input validation, numeric limits, outputs and rejection behavior.
- **Empirical discrimination.** Preregister rotating, asynchronous and nonnested scenarios, signed-off architecture descriptions and baseline methods. Compare to simple bottleneck ranking, fixed-state exposure and a dependency-priority scheduler [20] with the same available information. Report feasibility, rank reversals and held-out cases, including equal outcomes. Use base architectures as the sampling unit when making statistical claims.
- **Operational scope.** Test separate assumptions for independence, authorization completeness, recovery, settlement and liveness. The current aggregates support no population estimate, mainnet claim, migration deadline, or forecast of adversary capability. Runtime caps and synthetic timings provide no general scalability guarantee.

### 9.9 Final scholarly assessment

**Ready for author review as a conditional methods paper foundation.** The evidence supports an integrated specification, its written correctness theorem, sharp exclusions and reproducible synthetic comparisons. A credible paper should lead with the differences between bottleneck and cumulative exposure and with the conditions under which comparisons collapse to equality. The strongest unsupported claim would be that this is the first mathematical theory of cryptographic migration or that eleven general cybersecurity laws have been discovered. External review, comparisons on independent cases and any claim of scientific priority remain open.

| Candidate title and file | Precision, framing and publication judgment |
|---|---|
| Mathematical Proofs — Cryptographic Resilience Validation · MATHEMATICAL_PROOFS.md | Useful historical locator. Too generic for search and silent about time, asset accounting and conditionality. |
| Residual Cuts and Asset-Time Exposure in Cryptographic Migration · RESIDUAL_CUTS_AND_EXPOSURE.md | Searchable and concrete. Strong for a short applied paper, with less indication of the correctness and strategy results. |
| CSTRAT — A Conditional Correctness Theorem for Fixed Migration Schedules · CSTRAT.md | Accurate about proof scope. The unfamiliar acronym hides the cryptographic and dependency setting in search. Best as an internal theorem name. |
| Structural and Temporal Resilience in Cryptographic Migration — Residual Cuts, Asset Exposure, and Conditional Correctness · CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md | Selected. Names the domain, quantities and proof boundary. Its distinctive framing comes from the combination, without a priority claim. A subtitle or abstract can carry the partial Lean and computational evidence. |

The original filename remains a forwarding note for historical references. CSTRAT and all registered identifiers are stable.

### 9.10 References

1. R. M. Karp (1972). Reducibility Among Combinatorial Problems. In *Complexity of Computer Computations*, 85–103. Set covering and combinatorial complexity. [doi:10.1007/978-1-4684-2001-2_9](https://doi.org/10.1007/978-1-4684-2001-2_9)
2. R. Reiter (1987). A theory of diagnosis from first principles. *Artificial Intelligence* 32(1), 57–95. [doi:10.1016/0004-3702(87)90062-2](https://doi.org/10.1016/0004-3702(87)90062-2)
3. A. Gainer-Dewar and P. Vera-Licona (2017). The Minimal Hitting Set Generation Problem: Algorithms and Computation. *SIAM Journal on Discrete Mathematics* 31(1), 63–100. [doi:10.1137/15M1055024](https://doi.org/10.1137/15M1055024)
4. W. E. Vesely, F. F. Goldberg, N. H. Roberts and D. F. Haasl (1981). *Fault Tree Handbook*. U.S. Nuclear Regulatory Commission, NUREG-0492, January. [Source](https://www.nrc.gov/regulations-legislation/nureg-series-publications/publications-prepared-by-nrc-staff/sr0492)
5. R. Vaisman and Y. Sun (2021). Reliability and importance measure analysis of networks with shared risk link groups. *Reliability Engineering & System Safety*, 107578. [doi:10.1016/j.ress.2021.107578](https://doi.org/10.1016/j.ress.2021.107578)
6. S. Jha, O. Sheyner and J. M. Wing (2002). Two Formal Analyses of Attack Graphs. *IEEE Computer Security Foundations Workshop*. [doi:10.1109/CSFW.2002.1021806](https://doi.org/10.1109/CSFW.2002.1021806)
7. M. Abadi, M. Burrows, B. Lampson and G. Plotkin (1993). A Calculus for Access Control in Distributed Systems. *ACM Transactions on Programming Languages and Systems* 15(4), 706–734. [doi:10.1145/155183.155225](https://doi.org/10.1145/155183.155225)
8. T. Murata (1989). Petri nets: Properties, analysis and applications. *Proceedings of the IEEE* 77(4), 541–580. [doi:10.1109/5.24143](https://doi.org/10.1109/5.24143)
9. R. Bellman (1954). Some Applications of the Theory of Dynamic Programming—A Review. *Journal of the Operations Research Society of America* 2(3), 275–288. [doi:10.1287/opre.2.3.275](https://doi.org/10.1287/opre.2.3.275)
10. M. Mohri (2002). Semiring Frameworks and Algorithms for Shortest-Distance Problems. *Journal of Automata, Languages and Combinatorics* 7(3), 321–350. [doi:10.25596/JALC-2002-321](https://doi.org/10.25596/JALC-2002-321)
11. M. Lopuhaä-Zwakenberg and M. Stoelinga (2023). Attack Time Analysis in Dynamic Attack Trees via Integer Linear Programming. *SEFM 2023*, LNCS 14323, 165–183. [doi:10.1007/978-3-031-47115-5_10](https://doi.org/10.1007/978-3-031-47115-5_10)
12. H. Q. Ngo, M. Guo and H. X. Nguyen (2024). Catch Me if You Can: Effective Honeypot Placement in Dynamic AD Attack Graphs. *IEEE INFOCOM*. [doi:10.1109/INFOCOM52122.2024.10621210](https://doi.org/10.1109/INFOCOM52122.2024.10621210)
13. A. Gain and M. S. Barik (2026). Temporal Attack Graph Based Security Metrics. SSRN working paper 6864500, posted 1 June. [doi:10.2139/ssrn.6864500](https://doi.org/10.2139/ssrn.6864500)
14. K. A. Farris, A. Shah, S. Jajodia, R. Ganesan and G. Cybenko (2018). VULCON: A System for Vulnerability Prioritization, Mitigation, and Management. *ACM Transactions on Privacy and Security* 21(4). [doi:10.1145/3196884](https://doi.org/10.1145/3196884)
15. M. Ehrgott (2000). *Multicriteria Optimization*. First edition, Springer. [doi:10.1007/978-3-662-22199-0](https://doi.org/10.1007/978-3-662-22199-0)
16. Y. Zhou-Kangas and K. Miettinen (2019, online 2018). Decision making in multiobjective optimization problems under uncertainty: balancing between robustness and quality. *OR Spectrum* 41, 391–413. [doi:10.1007/s00291-018-0540-4](https://doi.org/10.1007/s00291-018-0540-4)
17. G. Bruns and P. Godefroid (2000). Generalized Model Checking: Reasoning about Partial State Spaces. *CONCUR 2000*. [doi:10.1007/3-540-44618-4_14](https://doi.org/10.1007/3-540-44618-4_14)
18. E. Barker et al. (2025, updated 29 June 2026). *Considerations for Achieving Crypto Agility: Strategies and Practices*. NIST CSWP 39 upd1. Technical white paper. [doi:10.6028/NIST.CSWP.39-upd1](https://doi.org/10.6028/NIST.CSWP.39-upd1)
19. D. Loebenberger, E. Hirsch, S.-L. Gazdag, D. Herzinger, C. Näther and J.-P. Steghöfer (2026). A Formal Model and Lower-Bound Intuition for Cryptographic Migration. *MAgiCS 2026*, CCIS 3002, 82–101. [doi:10.1007/978-3-032-28946-9_5](https://doi.org/10.1007/978-3-032-28946-9_5)
20. S. Sharma, K. Pappu, A. Parashar and N. Suvarna (2026). Dependency-Aware Post-Quantum Cryptography Migration Planning: Graph-Based Optimization for Enterprise Infrastructure. *IEEE ICAISET*. [doi:10.1109/ICAISET66439.2026.11541993](https://doi.org/10.1109/ICAISET66439.2026.11541993)
21. J. J. Pont, J. J. Kearney, J. Moyler and C. A. Perez-Delgado (2024). Downtime Required for Bitcoin Quantum-Safety. arXiv preprint 2410.16965. [Source](https://arxiv.org/abs/2410.16965)
22. K. Fukuda and S. Matsuo (2026). Formalizing PQC Signature Transition: Case of PoW Blockchain Against On-Spend Attack. Cryptology ePrint Archive, Paper 2026/952, preprint. [Source](https://eprint.iacr.org/2026/952)
23. H. Taherdoost (2026). Architecting Quantum-Resilient Blockchains: A Systems Framework for Post-Quantum Security, Governance, and Migration. *Cryptography* 10(4), 53. Review. [doi:10.3390/cryptography10040053](https://doi.org/10.3390/cryptography10040053)
24. I. M. Gershteyn and J. A. Alber (2026). Quantum Horizon: An evaluation of quantum computing as a threat to Bitcoin and Ethereum. arXiv preprint 2606.14484. [Source](https://arxiv.org/abs/2606.14484)
25. L. de Moura and S. Ullrich (2021). The Lean 4 Theorem Prover and Programming Language. *CADE 2021*, LNCS 12699, 625–635. [doi:10.1007/978-3-030-79876-5_37](https://doi.org/10.1007/978-3-030-79876-5_37)
26. G. Klein et al. (2014). Comprehensive Formal Verification of an OS Microkernel. *ACM Transactions on Computer Systems* 32(1), article 2. [doi:10.1145/2560537](https://doi.org/10.1145/2560537)
27. D. Feeney (2026). *Cryptographic Failure Resilience and Minimum Trust-Domain Cut Analysis for Post-Quantum Hybrid Bitcoin Wallet Governance* (Version 5). Zenodo. [https://doi.org/10.5281/zenodo.25109083](https://doi.org/10.5281/zenodo.25109083)
28. D. Feeney (2026). *Beyond Cryptographic Diversity* (Version 1). Zenodo. [https://doi.org/10.5281/zenodo.25114601](https://doi.org/10.5281/zenodo.25114601)

### AI-Assistance Disclosure and Acknowledgments

The author used OpenAI ChatGPT and associated reasoning models to assist with conceptual investigation, mathematical development, computational implementation, formal verification, scholarly literature review and editorial refinement. Microsoft Copilot assisted with document formatting, mathematical presentation and editorial clarity.

The research was directed by the author, with mathematical statements, computational results and scientific interpretations subjected to iterative examination, verification and critical review.

The author acknowledges the contributions of the researchers and engineers whose development of artificial intelligence technologies has enabled new opportunities for independent scientific investigation, mathematical exploration and reproducible computational research.

The author assumes full responsibility for the mathematical arguments, research methodology, scientific conclusions and final manuscript. AI-assisted mathematical and computational review does not constitute independent human peer review or institutional endorsement.
