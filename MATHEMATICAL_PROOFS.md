# Mathematical Proofs — Cryptographic Resilience Validation

**Author:** Don Michael Feeney Jr.  
**Affiliation:** Member of Information Physics Institute  
**Status:** Phase 9A — specification and foundational deductive proofs (CRV-LEM-001, CRV-LEM-002, CRV-THM-001); remaining obligations registered.  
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
| 9B | Structural and residual-cut correspondence | Foundational results proved in 9A.1; remaining obligations registered |
| 9C | Migration conservation and recurrence correctness | Registered |
| 9D | Adversarial monotonicity, invariance and Pareto correctness | Registered |
| 9E | Machine-checked formalization | Planned |
| 9F | Unified theorem, mathematical laws and proof boundary | Registered; initial proved-law register established |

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

Here $\ell(w)=N$ denotes a pending successor. $Q_t$ is a flow, not additional stock; successive transitions can count the same lineage's value repeatedly. Conservation, acyclicity and $P_t\le V_t$ are proof obligations in 9C, not stipulated consequences.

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

### CRV-DEF-008 — Recurrence to be proved correct

For each reachable state f at stage zero set $L_0(f)=+\infty$, $H_0(f)=d_0(f)$ and $W_0(f)=w_0(f)$. Let $\operatorname{Pred}_t(f)$ be reachable previous states g satisfying $(g,f)\in E_t$. If this set is empty, omit f from the next reachable layer. Otherwise

$$
L_t(f)=\min_{g\in\operatorname{Pred}_t(f)}\min(L_{t-1}(g),k_t(f)),
$$

$$
H_t(f)=d_t(f)+\max_{g\in\operatorname{Pred}_t(f)}H_{t-1}(g),
\quad
W_t(f)=w_t(f)+\max_{g\in\operatorname{Pred}_t(f)}W_{t-1}(g).
$$

The abstract algorithm returns the minimum of the final L layer and maxima of final H and W layers, with an independently attaining predecessor chain for each objective. Phase 9C must prove this by induction on prefixes and show why one extremal value per reachable state suffices. The argument requires stage-local rewards and a sufficient transition state; hidden path-dependent resources invalidate the recurrence unless included in the state.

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

## 9B — Structural proof obligations and status

| Permanent ID | Statement to prove | Hypotheses / dependencies |
|---|---|---|
| CRV-LEM-001 | Reduction closure is extensive, monotone, idempotent and distributes over arbitrary unions; B distributes over unions. | DEF-001, H1 |
| CRV-LEM-002 | A target is compromised after additional X iff X intersects every residual hit set of DEF-004. | LEM-001, DEF-002–004 |
| CRV-THM-001 | Residual minimum-cut cardinality equals the minimum hitting-set cardinality over alternative targets, with zero/infinity conventions. | LEM-002 |
| CRV-THM-002 | Cardinality-layer enumeration, with irrelevant roots omitted, returns exact cut and feasible minimum witness; exhaustive failure means infinity. | THM-001, H6 |
| CRV-THM-003 | Adding incidence or reduction edges with fixed R,C,F,A,targets cannot increase the cut; enlarging A cannot increase it; adding prior failures cannot increase the additional-root cut. | LEM-001, DEF-003 |
| CRV-THM-004 | Disjunction cut is the minimum of constituent cuts. Governance-only changes preserving settlement footprints leave direct settlement cut unchanged. | DEF-002–003 |
| CRV-THM-005 | For the bounded search procedure, completed cardinality layers give a sound lower bound and a feasible upper witness gives a sound upper bound; conditional family extrema inherit componentwise bounds. | THM-001–002, explicit search and family hypotheses |

Proof status: CRV-LEM-001, CRV-LEM-002 and CRV-THM-001 are deductively proved in Section 9A.1 above. CRV-THM-002–005 remain registered for 9B. The equivalence applies to the specified residual initiating-root model, not arbitrary graph cuts.

## 9C — Registered migration proof obligations

| Permanent ID | Statement to prove | Hypotheses / dependencies |
|---|---|---|
| CRV-LEM-003 | Valid successor chains are acyclic and every initial lineage has exactly one live representative per stage. | DEF-005, H3 |
| CRV-THM-006 | For every stage V_t equals initial tracked value, 0 <= P_t <= V_t; Q_t is transition flow. | LEM-003 |
| CRV-LEM-004 | Every reachable recurrence state has a feasible prefix; the stored values are exact extrema over such prefixes and each has an attaining witness. | DEF-006–008, H4, exact stage cut |
| CRV-THM-007 | Final recurrence extrema equal J1,J2,J3 and witness chains attain their respective objectives. | LEM-004, THM-002, H5–H6 |

Proofs: reserved for 9C. In particular, a recurrence that maximizes an aggregate or shares one witness across all three objectives is not the specified algorithm.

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

## Mathematical Laws of the Declared CRV Model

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

### Candidate law register — not established by this section

The following labels reserve a place for later mathematical consolidation. The precise statements, hypotheses, and any revisions must follow the cited theorem proofs before promotion into the proved register.

| Stable ID | Candidate relationship | Required theorem(s) | Status |
|---|---|---|---|
| CRV-LAW-003 | Dependency and residual-cut monotonicity | THM-003 | Registered |
| CRV-LAW-004 | Disjunctive boundary minimum and settlement invariance | THM-004 | Registered |
| CRV-LAW-005 | Modeled lineage value conservation | LEM-003, THM-006 | Registered |
| CRV-LAW-006 | Exact structural-temporal recurrence | LEM-004, THM-007 | Registered |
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

Phase 9A.1 establishes CRV-LEM-001, CRV-LEM-002 and CRV-THM-001 deductively under their explicit hypotheses. None of these is yet machine-checked. Other Phase 9 obligations, including CSTRAT, remain registered. Existing formal/computational results are preserved as evidence for their specific earlier statements, not transferred automatically to these theorem formulations.

**Design Top-Down. Verify Bottom-Up. Iterate Across.**
