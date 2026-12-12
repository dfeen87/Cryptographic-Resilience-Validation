# Mathematical Proofs — Cryptographic Resilience Validation

**Author:** Don Michael Feeney Jr.  
**Affiliation:** Member of Information Physics Institute  
**Status:** Phase 9C — foundational, structural and temporal deductive proofs complete (CRV-LEM-001–004, CRV-THM-001–007); optimization and unified-theorem obligations remain registered.  
**Computational baseline:** SDK v1.2.0 development source, Phase 8F closure commit d294012ce12edea48a73002c1ad43a965d4c0af3. The published v1.2.0 tag predates Phase 8F.

## Research purpose and proof discipline

The working objective is a **Conditional Structural-Temporal Resilience Assessment Theorem (CSTRAT)**. This document develops a deductive account of the finite declared model, its abstract assessment algorithms, and their exact/bounded outputs. It is not a proof of the security of Bitcoin, post-quantum cryptography, a deployed wallet, or every behavior of the Python package. Scientific novelty is a separate literature question.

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
| 9D | Adversarial monotonicity, invariance and Pareto correctness | Registered |
| 9E | Machine-checked formalization | Planned |
| 9F | Unified theorem, mathematical laws and proof boundary | Registered; six proved laws, five candidates |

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

### CRV-DEF-004 — Hitting-set representation (proof target)

For any target $T\in\mathcal T$, define $T_F=T\setminus B(F)$ and

$$
H_F(c;A)=\{r\in A\setminus F:c\in B(\{r\})\}.
$$

The proposed dual query minimizes the number of selected roots that intersect every $H_F(c;A)$ for $c\in T_F$, then takes the minimum over T. The minimum over zero constraints is zero; an empty required hit set makes that target unreachable. The correspondence is not assumed: Section 9A.1 proves it using union-preserving reduction closure.

### CRV-DEF-005 — Fixed schedules and value-preserving lineage

Let $N\ge2$ be a finite number of stages indexed by $t=0,\ldots,N-1$, with nonnegative integer dwell times $h_t$ and $\sum_t h_t>0$. Stage zero is included in time/value exposure, but excluded from the minimum transition-stage cut objective.

Let U be a finite set of declared asset identities and $U_0^{\mathrm{init}}\subseteq U$ its initial cohort. Every noninitial asset has exactly one distinct predecessor; a predecessor has at most one successor. Each successor has an authorization index a and either a confirmation index q with $a<q<N$, or no confirmation. Initial assets enter at stage zero; confirmed successors enter at q. Authorization requires a live predecessor and cannot precede its entry. An unconfirmed successor cannot itself serve as a predecessor.

Values $v:U\to\mathbb N_0$ are integer satoshis. Every transition preserves its predecessor's value. No splits, merges, fees, additions to the initial cohort, actual chain reorgs or exogenous value changes are modeled.

Let $\ell(u)$ be zero for initial assets, q for confirmed successors, and N otherwise. Let $e(u)$ be its successor's confirmation index if one exists, N otherwise. The live inventory, tracked value, pending value and confirmed flow are:

$$
U_t=\{u:\ell(u)\le t<e(u)\},\qquad V_t=\sum_{u\in U_t}v(u),
$$

$$
P_t=\sum_{\text{successors }w:\ a(w)\le t<\ell(w)}v(w),
\qquad Q_t=\sum_{\text{confirmed successors }w:\ \ell(w)=t}v(w).
$$

Here $\ell(w)=N$ denotes a pending successor. $Q_t$ is a flow, not additional stock; successive transitions can count the same lineage's value repeatedly. Conservation, acyclicity and $P_t\le V_t$ are proved in 9C, not stipulated consequences.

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

Static: $F'=F$. Persistent: $F\subseteq F'$. Mobile: removal is permitted subject to the declared irreversibility flag and optional acquisition rate. Remediated: $F\setminus F'\subseteq L_t$, where $L_t$ is a declared allowed-removal set of infrastructure/authority roots. This is an assumption, not verified recovery.

For nonstatic profiles, when mathematical irreversibility is selected, $(F\setminus F')\cap R_{\rm math}=\varnothing$. When an acquisition limit q is present, $|F'\setminus F|\le q$. Although the SDK documentation describes rates for mobile trajectories, the current implementation applies a supplied rate to any nonstatic mode; the specification follows that behavior. Static mode rejects a rate. All modeled states have self-loops at every transition stage.

$$
\mathscr A=\{(F_0,\ldots,F_{N-1})\in\mathcal F^N:
\forall t\ge1,\ (F_{t-1},F_t)\in E_t\}.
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

Let S be a finite family of fixed schedules with matched root graph, initial asset identities, values and policies, initial stage governance, scope, assumptions, threshold and dwell clock. For ordinary strategy comparison the adversary is also fixed. Specify one terminal goal (governance and settlement target families) per initial lineage. Compare the final live representative's normalized target families by exact set equality, not logical equivalence or verified operational authorization.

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

**Evidence status:** Deductively proved within the abstract model of DEF-001–004 and H1. These results precede the remaining Phase 9B structural obligations. They are not machine-checked and do not prove Python implementation refinement or operational security.

#### CRV-LEM-001 — Union-preserving reduction closure and blast radius

**Hypotheses.** Let R, C, I, D be as in DEF-001. Let $D^*$ be reflexive-transitive reachability; no acyclicity assumption is needed.

**Statement.** The closure operator is extensive, monotone and idempotent. For every indexed family $(F_j)_{j\in J}$ of subsets of R, including the empty family,

$
\operatorname{cl}_D\left(\bigcup_{j\in J}F_j\right)
=\bigcup_{j\in J}\operatorname{cl}_D(F_j),
\qquad
B\left(\bigcup_{j\in J}F_j\right)=\bigcup_{j\in J}B(F_j).
$

**Proof.** Reflexivity of $D^*$ gives $F\subseteq\operatorname{cl}_D(F)$. If $F\subseteq G$, every reachability witness originating in F also originates in G, proving monotonicity. If $r\in\operatorname{cl}_D(\operatorname{cl}_D(F))$, there are $f\in F$ and $s\in R$ with $fD^*s$ and $sD^*r$. Transitivity yields $fD^*r$, so $r\in\operatorname{cl}_D(F)$. Extensivity gives the reverse inclusion, proving idempotence.

For arbitrary unions, membership of r in the left-hand closure is equivalent to existence of some $f\in\bigcup_jF_j$ with $fD^*r$. Such an f belongs to at least one $F_j$, and conversely any reachability witness from an $F_j$ is a witness from the union. This proves the closure equality, including the empty case, for which no witness exists.

For a component c, membership in the blast radius of the union is equivalent to

$
I(c)\cap\bigcup_{j\in J}\operatorname{cl}_D(F_j)\ne\varnothing.
$

This holds iff there exists j with $I(c)\cap\operatorname{cl}_D(F_j)\ne\varnothing$, exactly membership in the union of blast radii. Hence both equalities hold. In particular,

$
B(F\cup X)=B(F)\cup\bigcup_{r\in X}B(\{r\}).
$

The proof uses the binary reachability relation and OR-incidence definition; it does not require or imply transitivity of shared dependencies. $\square$

#### CRV-LEM-002 — Residual hitting-set feasibility correspondence

**Hypotheses.** DEF-001–004 and CRV-LEM-001. Fix prior failures $F\subseteq R$, allowed additional roots $A\subseteq R$, a target $T\in\mathcal T$, and candidate initiators $X\subseteq A\setminus F$.

**Statement.**

$
T\subseteq B(F\cup X)
\iff
\forall c\in T\setminus B(F): X\cap H_F(c;A)\ne\varnothing.
$

**Proof.** Suppose $T\subseteq B(F\cup X)$. Take any $c\in T\setminus B(F)$. By CRV-LEM-001, c must belong to $B(\{r\})$ for some $r\in X$, since c is not in $B(F)$. Because $X\subseteq A\setminus F$, this r lies in $H_F(c;A)$, and thus the required intersection is nonempty.

Conversely, suppose every required intersection is nonempty. Each c in $T\setminus B(F)$ therefore lies in $B(\{r\})$ for some $r\in X$. CRV-LEM-001 places every such c in $B(F\cup X)$. The remaining components of T lie in $B(F)$ and hence also in $B(F\cup X)$. Together these give $T\subseteq B(F\cup X)$.

When $T\setminus B(F)=\varnothing$, the universal condition is vacuously true, including for $X=\varnothing$. If a required hit set is empty, neither side is satisfiable for any allowed X. $\square$

#### CRV-THM-001 — Residual minimum-cut / minimum hitting-set equivalence

**Hypotheses.** DEF-001–004, H1 and CRV-LEM-002. All initiating roots have unit cardinality cost. The family $\mathcal T$ may be empty.

For each target define the extended hitting-set minimum

$
m_T(F;A)=\min\left\{
|X|: X\subseteq A\setminus F,\ 
\forall c\in T\setminus B(F),\ X\cap H_F(c;A)\ne\varnothing
\right\}.
$

The minimum of an empty feasible family is $+\infty$.

**Theorem.**

$
\boxed{\kappa_{\mathcal T}(F;A)=\min_{T\in\mathcal T}m_T(F;A).}
$

Moreover, if the cut is finite, an additional-root set of that minimum size is feasible for the original compromise predicate. The minimum witnesses of the two formulations, considered across all alternative targets, coincide.

**Proof.** For each target T let $\mathcal X_T$ be the family of allowed additional-root sets satisfying the residual hitting-set constraints, and let

$
\mathcal X=\{X\subseteq A\setminus F:\psi_{\mathcal T}(F\cup X)=1\}.
$

DEF-002 and CRV-LEM-002 give, for every allowed X,

$
X\in\mathcal X
\iff\exists T\in\mathcal T:\ T\subseteq B(F\cup X)
\iff\exists T\in\mathcal T:\ X\in\mathcal X_T.
$

Therefore $\mathcal X=\bigcup_{T\in\mathcal T}\mathcal X_T$.

If $\mathcal X$ is empty, every $\mathcal X_T$ is empty (or there are no targets), and both sides of the asserted equality are infinity. Otherwise, finiteness of R implies finiteness of the nonempty feasible family. Choose $X^*\in\mathcal X$ with minimum cardinality k. Some target $T^*$ satisfies $X^*\in\mathcal X_{T^*}$, so $m_{T^*}(F;A)\le k$. Conversely, every member of every $\mathcal X_T$ belongs to $\mathcal X$, and therefore every finite $m_T(F;A)$ is at least k. The minimum over targets is exactly k.

The same feasible-family equality proves the witness assertion: the cardinality-k members of $\mathcal X$ are exactly the cardinality-k members of the union of the hitting-set families. No larger set can be a minimum witness in the original problem. This establishes the theorem. $\square$

**Boundary checks.** If some target is already compromised, its residual constraint family is empty and $X=\varnothing$ attains cut zero. If no target is reachable with the allowed roots, the cut is infinity, not a numerical measurement of physical security. An empty target family is a distinct instance of infinity. Unknown model coverage is not one of these mathematical infinity cases; the theorem is about the specified graph and target family.

**Why the binary/OR hypotheses matter.** As a countermodel outside DEF-001, take roots a, b, z; a single component c depending on z; no prior failures; allowed initiators $\{a,b\}$; target $\{c\}$. Replace binary reduction closure with a joint-trigger rule in which z fails only when both a and b initiate. Neither singleton compromises c, but the pair does. The original minimum is 2 while the singleton-derived hit set is empty and the dual minimum is infinity. Thus the theorem cannot be extended to arbitrary synergistic compromise rules by merely retaining the same singleton hitting-set construction.

**Implementation correspondence.** The definitions correspond to [HypergraphSpec and solve_min_cut_id_mhs](appendix_bcd_validation_engine.py), including residual candidate roots, single-root footprints and disjunctive target handling. The proof establishes mathematical equivalence of the two optimization formulations. It does not yet prove the cardinality-layer enumeration, pruning, bounded search or implementation refinement; those remain in 9B. The underlying closure and hitting-set principles are established mathematics, not a claim of novel general combinatorial theory.

## 9B — Structural resilience laws and proofs

**Status:** All registered structural obligations LEM-001–002 and THM-001–005 have written deductive proofs (the first three in 9A.1). These concern the defined abstract model and the specified search procedures; machine-checking and independent mathematical review remain pending.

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

**Boundary.** The comparison cannot be carried over unchanged when the target changes. For instance, with $I(c_1)=\{a\}, I(c_2)=\{b\}, I(c_3)=\{d\}$, a target $\{c_1\}$ has cut one. With the root universe $R=\{a,b,d,e\}$ held fixed and e initially unused, add e to $I(c_3)$ and replace the adverse target by $\{c_1,c_2\}$: the new cut is two despite added incidence. The fixed-event assumption is essential. Nor does this theorem compare availability, costs with changing weights, or actual compromise probability.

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

**Counterexamples to stronger claims.** If two distinct root-dependent components form separate singleton governance and settlement targets, both individual cuts are one. Their OR cut is one, whereas requiring both compromises is cut two. The union operation cannot represent that conjunctive adverse event. Also, a change described as governance hardening may alter a shared root or mathematical reduction reaching settlement components. For a settlement target consisting of two components with separate mathematical roots a,b, adding the reduction a to b lowers its cut from two to one. Thus a governance label is not sufficient to guarantee the settlement projection hypothesis.

### CRV-THM-005 — Sound bounded cut and conditional completion-family intervals

**Hypotheses.** DEF-001–004, H1, LEM-001–002 and THM-001–002. A finite fixed graph and query with exact set operations, and a cardinality-layer search whose early return is governed by a finite combination budget. For completion-family results, the nonempty explicitly declared family contains individually valid models with sound extended-real cut bounds for the same specified outcome. No assumption of actual architecture membership is made.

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

The four new proofs complete the written structural obligations. None has yet been externally reviewed or machine-checked. No new algorithm or runtime behavior is introduced by this documentation increment. The two associated mathematical laws (LAW-003 and LAW-004) are promoted in the cumulative register. The structural results support the migration proofs in 9C; CSTRAT still depends on the optimization proofs, machine-checking scope review and final synthesis.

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

**Sufficient-state boundary.** Storing one optimal prefix per state works because all prefixes ending in the same state admit the same next-state options. Consider an abstract three-stage system with stage-zero states a and b, both reaching state c at stage one. Give the a-prefix accumulated reward 1 and the b-prefix reward 0. Suppose a hidden history-dependent rule allows an extension to d with reward 10 only from the b-prefix, and otherwise the only allowed continuation has reward zero. Keeping just the best prefix at c can discard the true optimum 10; treating d as allowed from c without recording history could instead produce the infeasible score 11. The failure is the omitted state variable, not a contradiction to the theorem. A cumulative acquisition budget, history-dependent response or adaptive migration policy would require an adequate enlarged state or a different proof. The current SDK's simultaneous budget and optional per-transition rate are not such a hidden cumulative budget.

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

**Complexity of the abstract recurrence.** For M admissible states and N stages, given precomputed rewards and constant-time transition predicates, the straightforward three-coordinate recurrence checks at most $3(N-1)M^2$ predecessor-state pairs, plus $O(NM)$ initialization/finalization work. This is a polynomial bound in N and M for the recurrence only, not in the number of initiating roots used to generate M. Exact residual-cut computations can require exponentially many root subsets. A predecessor-pointer implementation can store $O(NM)$ witness links and use $O(M)$ rolling objective-value storage, excluding stage reward tables and the input model. The present Python implementation stores/copies explicit prefix traces and has other overheads; the pointer bound is not asserted as its memory bound. The Phase 8F.4 exploratory timings and caps remain implementation-specific.

**Source correspondence and limits.** The frozen [migration implementation](src/crv/_migration.py) constructs half-open live intervals, checks value equality, builds the fixed state relation, uses an infinity reward at stage zero only for J1, and separately applies min or max to each coordinate's predecessor options. At stage zero its empty prefix initialization over all states yields the same values as DEF-008. The reporting [ledger and witness replay](src/crv/migration.py) independently check stock and pending accounting and attainment of reported witnesses. The [Phase 8F.3 exhaustive reference](examples/reference_validation.py) independently enumerated complete traces, corroborating the mathematical recurrence in the recorded finite campaign. Witness replay alone is not global optimality verification. The deduction above proves the specified abstract recurrence; it does not prove a formal refinement relation for all Python operations, schemas, external libraries or accepted implementation branches.

### 9C temporal proof audit

| Obligation | Deductive status | Boundary |
|---|---|---|
| CRV-LEM-003 | Proved above | Finite one-to-one causal lineage |
| CRV-THM-006 | Proved above | Nonnegative, value-preserving modeled assets |
| CRV-LEM-004 | Proved above | Sufficient Markov state, fixed stage-local rewards |
| CRV-THM-007 | Proved above | Nonempty complete trace family, exact cuts and valid arithmetic |

The four written proofs complete the registered 9C obligations. LAW-005 and LAW-006 are promoted in the cumulative register. The pending ledger identity and exposure envelope are derived corollaries of the proved results, not separately counted theorem obligations. No new algorithms, contract fields, schema changes or execution capabilities are introduced. External review and machine verification remain pending; CSTRAT is still registered, awaiting the optimization proofs and final synthesis.

## 9D — Registered adversarial and optimization proof obligations

| Permanent ID | Statement to prove | Hypotheses / dependencies |
|---|---|---|
| CRV-THM-008 | With fixed rewards and nonempty nested trace sets A subset B, J1(B) <= J1(A), J2(B) >= J2(A), J3(B) >= J3(A). | DEF-007, H7 |
| CRV-THM-009 | With every state initial and self-loops at every incoming stage, trace inclusion iff state inclusion and edge inclusion at each stage, for nonempty profiles of identical horizon. | DEF-006, H4 |
| CRV-THM-010 | Positive integer value scaling multiplies J3 alone; positive integer clock scaling multiplies J2 and J3; typed bijective renaming preserves all objectives when incidence, policies, trajectories and reductions are transported consistently. | DEF-001–007, H3–H7; scaling within valid arithmetic domain |
| CRV-THM-011 | In matched schedules, if every early live asset is paired by lineage with a late live asset of equal value and its compromise predicate implies the late predicate at each stage/state, and stage governance is unchanged, early objectives are no worse. | H7, DEF-005–007; not a theorem about arbitrary faster migration |
| CRV-THM-012 | Strict coordinate dominance yields exactly the finite nondominated set; ties remain distinct; a complete numeric robust envelope requires evaluability in every declared scenario. | DEF-009 |
| CRV-THM-013 | A nonempty nested finite completion family has nondecreasing minimum and nonincreasing maximum when refined to a subset, with the same outcome function. | DEF-003, fixed outcome and admissibility; actual membership unestablished |

Proofs: reserved for 9D. Include counterexamples to unconstrained timing monotonicity, ordering by budget across nonnested profiles, and conflating robust frontier with intersection.

## 9E — Machine-checked formalization

Reserved. Select theorem statements from the proved deductive sections; formalize with explicit finite types and extended cut codomain. Record Lean version, dependencies, exact build command, source paths, theorem names, proof status and axioms. No sorry, admit or custom axioms that encode the desired result may be counted as proofs. Disclose standard logical axioms and distinguish theorem formalization from verification of the Python code.

## 9F — Registered unified theorem (CSTRAT, CRV-THM-014)

**Proposed statement, not proved.** For every finite model satisfying the applicable H1–H7, with nonempty feasible trajectory family and exact completed residual-cut queries, the abstract cut-and-recurrence algorithm returns the specified residual minima and the three independent migration extrema with attaining witnesses when finite (and an attaining trajectory for infinite J1). The associated finite-family comparison algorithm returns the nondominated identities on its evaluable domain; a robust envelope is computed only for strategies with known metrics under every declared scenario. The specified lineage, monotonicity and invariance properties follow under their respective additional hypotheses. A bounded structural result is certified only as an interval, not an exact cut unless the endpoints coincide.

Proof structure: THM-001–002 supply exact cuts; THM-006 supplies stage accounting; THM-007 supplies dynamic-programming correspondence; THM-008–013 supply scoped corollaries; THM-005 supplies bounded reporting separately. No implication to physical security or complete Python refinement is included. Later proof review must check that the unified statement actually follows from the proved lemmas, narrowing it explicitly if necessary.

## Foundational Mathematical Laws of Structural and Temporal Cybersecurity Resilience

This section is the cumulative, theorem-backed summary of the mathematical relationships established in Phase 9. "Law" denotes a conditional mathematical identity, inequality or invariant in this document's explicitly defined model. It does not denote a new empirical law of nature, a universally valid security principle, a priority claim, or a guarantee about deployed systems. The underlying mathematics may be established in earlier literature; nomenclature here organizes this research programme, not ownership of mathematical ideas.

A law is admitted to the proved register only when its exact statement follows from a complete written proof identified below. Machine-checking and external review are separate evidence statuses. A candidate is not an established law. Stable law and theorem identifiers, hypotheses and excluded cases must be retained across revisions. If a result is narrowed or refuted, record the original statement and reason rather than silently deleting it.

### CRV-LAW-001 — Reduction and blast-radius superposition

**Status:** Deductively proved; machine verification pending.

For the binary reduction and OR-incidence model, any family of initiating sets $(F_j)_{j\in J}$ satisfies

$
\operatorname{cl}_D\left(\bigcup_{j\in J} F_j\right)
=\bigcup_{j\in J}\operatorname{cl}_D(F_j),
\qquad
B\left(\bigcup_{j\in J} F_j\right)
=\bigcup_{j\in J}B(F_j).
$

**Foundation:** [CRV-LEM-001](#crv-lem-001--union-preserving-reduction-closure-and-blast-radius), DEF-001, H1. Valid for directed cycles and empty unions. Joint-trigger reductions and non-OR component failure predicates are not covered. This is set-union superposition, not linear additivity of cardinality or physical independence.

### CRV-LAW-002 — Residual-cut equivalence

**Status:** Deductively proved; machine verification pending.

$
\boxed{\kappa_{\mathcal T}(F;A)=\min_{T\in\mathcal T}m_T(F;A).}
$

**Foundation:** [CRV-THM-001](#crv-thm-001--residual-minimum-cut--minimum-hitting-set-equivalence), CRV-LEM-001–002, DEF-001–004, H1. The two formulations have identical feasible initiating sets across the alternative targets and therefore identical finite minimum witnesses. Zero and positive infinity are included under the stated conventions. Unknown coverage is not infinity. The joint-trigger countermodel in 9A.1 demonstrates the boundary of the claim. The result does not establish correctness of every solver implementation.

### CRV-LAW-003 — Structural and residual-cut monotonicity

**Status:** Deductively proved; machine verification pending.

For fixed root and component sets, prior failures, additional-root admissibility and adverse targets, adding incidence or binary reduction edges cannot increase the modeled residual cut:

$
I\subseteq I',\ D\subseteq D'
\ \Longrightarrow\
\kappa_{I',D',\mathcal T}(F;A)\le\kappa_{I,D,\mathcal T}(F;A).
$

Likewise $A\subseteq A'$ implies $\kappa(F;A')\le\kappa(F;A)$, and $F\subseteq F'$ implies $\kappa(F';A)\le\kappa(F;A)$.

**Foundation:** [CRV-THM-003](#crv-thm-003--structural-and-residual-cut-monotonicity), LEM-001, DEF-001–004, H1, H7. Equality is permitted. The prior-failure proof removes already failed roots from an old witness; it does not assume the additional candidate universe expands. These are unit-cost conditional cut inequalities, not probabilities or availability guarantees.

### CRV-LAW-004 — Disjunctive boundary minimum and settlement invariance

**Status:** Deductively proved; machine verification pending.

$
\kappa_{\mathcal T_g\cup\mathcal T_s}(F;A)
=\min\{\kappa_{\mathcal T_g}(F;A),\kappa_{\mathcal T_s}(F;A)\}.
$

With fixed F, A, settlement targets and settlement blast-radius projection for every allowed additional-root set, $\kappa'_{\mathcal T_s}=\kappa_{\mathcal T_s}$. The composite disjunctive cut cannot exceed the settlement cut.

**Foundation:** [CRV-THM-004](#crv-thm-004--disjunctive-boundary-minimum-and-settlement-invariance), DEF-001–003, H1–H2. The equality for the composite is an OR-event relationship, not an AND-event relationship. A governance-only label does not establish that the settlement projection is fixed. A shared reduction or dependency reaching settlement can invalidate the invariance condition.

### CRV-LAW-005 — Modeled lineage value conservation

**Status:** Deductively proved; machine verification pending.

For valid finite, causal, value-preserving one-to-one lineage, every initial asset has exactly one live representative at every stage. Thus

$
\boxed{V_t=V_*,\qquad 0\le P_t\le V_*}.
$

With authorization flow $A_t$ and confirmed flow $Q_t$, the derived pending-stock identity is $P_t=P_{t-1}+A_t-Q_t$, with $P_{-1}=0$. Pending value is included in tracked stock; cumulative confirmed flow counts transitions and may exceed the stock.

**Foundation:** [CRV-LEM-003](#crv-lem-003--acyclic-lineage-and-unique-live-representation), [CRV-THM-006](#crv-thm-006--conservation-of-modeled-lineage-value-and-pending-stock-accounting), DEF-005, H3. Applies to the declared initial cohort, not unresolved balances or network-wide value. Fees, splits, merges, reorgs and external value flows require additional accounting.

### CRV-LAW-006 — Exact structural-temporal recurrence

**Status:** Deductively proved; machine verification pending.

With exact residual cuts and a finite nonempty admissible trajectory family over sufficient states, the recurrence extrema satisfy

$
\boxed{
(J_1,J_2,J_3)=
\left(\min_f L_{N-1}(f),\max_f H_{N-1}(f),\max_f W_{N-1}(f)\right).
}
$

The extrema range over reachable final states and have independently attaining trajectories. With $H_*=\sum_t h_t$ and conserved tracked value $V_*$, a derived exposure envelope is

$
0\le J_2\le H_*,\qquad 0\le J_3\le V_*J_2\le V_*H_*.
$

**Foundation:** [CRV-LEM-004](#crv-lem-004--exact-reachable-prefix-extrema-with-independent-witnesses), [CRV-THM-007](#crv-thm-007--exact-structural-temporal-objective-computation-and-attainment), THM-002, THM-004, THM-006, DEF-006–008, H1–H6. J1 excludes stage zero; cumulative exposure includes it. Separate extrema need not share a witness. The envelope concerns modeled vulnerability, not expected loss or confirmed spendability. Missing coverage, hidden path-dependent constraints and adaptive schedules fall outside the exact claim.

### Candidate law register — not established by this section

The following labels reserve a place for later mathematical consolidation. The precise statements, hypotheses, and any revisions must follow the cited theorem proofs before promotion into the proved register.

| Stable ID | Candidate relationship | Required theorem(s) | Status |
|---|---|---|---|
| CRV-LAW-007 | Adversarial feasible-family monotonicity | THM-008, THM-009 | Registered |
| CRV-LAW-008 | Value/time scaling and identity invariance | THM-010 | Registered |
| CRV-LAW-009 | Conditional confirmation-timing dominance | THM-011 | Registered |
| CRV-LAW-010 | Finite-family Pareto and robust-envelope characterization | THM-012 | Registered |
| CRV-LAW-011 | Conditional completion-family refinement | THM-013 | Registered |

Algorithm-correctness and bounded-search guarantees (THM-002, THM-005), though necessary to the overall theorem, are not automatically separate laws. The unified CSTRAT statement (THM-014) remains the culminating theorem, not a proved law at this stage.

### Phase 9 closure criteria

Develop 9A–9F on a single review branch and PR #27, preserving incremental commits. Do not merge any intermediate phase. At final closure, reconcile all proof and law statuses; verify theorem dependencies, boundary cases, counterexamples, computational provenance, formal statements and machine-checking results; disclose any unresolved obligations and deviations from the initial scope. Only then request final review and explicit merge approval. A completed PR or a green software workflow alone is not a proof certificate.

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

Phases 9A.1–9C establish CRV-LEM-001–004 and CRV-THM-001–007 deductively under their explicit hypotheses. Six conditional mathematical laws are now supported by written proofs. None of these is yet machine-checked or externally reviewed. The optimization and CSTRAT obligations remain registered. Existing formal/computational results are preserved as evidence for their specific earlier statements, not transferred automatically to these theorem formulations.

**Design Top-Down. Verify Bottom-Up. Iterate Across.**
