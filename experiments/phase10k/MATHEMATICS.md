# Which histories must a cryptographic migration audit cover?

**Phase 10H–10K · Mathematical research candidate for PR 30**

A model can agree with another model on every pair of active chain views and still understate worst-case exposure across three views. The missing fact is whether **one** explanation of the evidence, asset allocation and adversarial history can realize all three exposures. With unit dwell and one tagged unit, the two maxima can be 2 and 3. This discrepancy has no fixed upper bound if the number of tested views stays fixed as the horizon grows.

The central result below connects two computations. First find the minimum number of persistent domain failures required to make specified exposures coexist. Then use the sets that exceed the budget to determine exactly which local tests suffice and the smallest multiplier that bounds a missed exposure. The entire argument is conditional on a finite family of possible systems and declared semantics. A support is the set of coordinates where a binary vector equals one. Deployment assurance remains **unknown**.

[Verification plan](PROTOCOL.md) · [Results, reproduction and limitations](EVIDENCE.md) · [Prior work](RELATED_WORK.md) · [Phase 10H](../phase10h/MATHEMATICS.md) · [CSTRAT](../../CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md) · [CSTDAF](../../DEPLOYMENT_ASSURANCE.md)

Labels H1 through K5 below are local to this note. The original CSTRAT hypotheses and theorem identifiers retain their previous meanings.

## 1. What survives the Phase 10H audit?

For a finite monotone adverse predicate given by root clauses $C$, the additional-root cut at prior $F$ is

$$
\kappa_C(F)=\min_{c\in C}|c\setminus F|,\qquad \min\varnothing=\infty .
$$

Clauses are conjunctive and the family is disjunctive. An empty clause is true, even though an empty family is false. The additional query permits every root. The budget for actual persistent or mobile failures below does not restrict this counterfactual query.

**H1.** Under a total root map $p$, the following are equivalent for a pair of events.

1. Each concrete clause $c$ contains a witness after mapping, meaning some abstract clause $a$ satisfies $a\subseteq p[c]$.
2. For every prior $F$, concrete truth implies abstract truth at $p[F]$.
3. For every prior $F$, $\kappa_M(p[F])\le\kappa_D(F)$.

**Proof.** Apply 2 to $F=c$ to obtain 1. For a minimizing finite concrete clause, $a\setminus p[F]\subseteq p[c\setminus F]$, whose cardinality is at most $|c\setminus F|$. This proves 1 implies 3, including collisions. An infinite right side needs no witness. A zero cut is equivalent to truth, so 3 implies 2. This checks the direction used in 10H. Testing implication only on reachable mobile states would miss residual augmentations. At the single state $\varnothing$, clauses $\{a\}$ and $\{a,b\}$ are both false but their cuts differ.

**H2.** Under 10H's all-initial and self-loop hypotheses, with fixed stage predicates,

$$
J_1=\min_{1\le t<N}\min_{F\in\mathcal F}k_t(F).
$$

Every state occurs on its constant trace. Conversely each complete trace visits only listed states. Thus a change to switching edges alone cannot affect this coordinate. It can change both cumulative objectives. With alternating required roots $a,b,a$, a static singleton can match two stages and a mobile singleton all three. The 10H example with 100 units gives 200 versus 300 unit-hours. Removing extendability also invalidates H2. The single complete path $b,a,b$ misses every alarm. Edge checks alone are consequently a poor test of structural sensitivity in the older model. The original zero strict $J_1$ count is a fact about the sampled pairs, not a universal equality between different models.

The 10H edge and event certificate remains sufficient under matched clocks, assets and thresholds. It need not be necessary for a given numerical claim. For example, a missing switch between two states cannot alter any of the three extrema if all stage rewards and cuts are constant across states. CSTRAT's confirmation-order comparison still needs its augmented-set hypothesis. Earlier confirmation alone supplies none of the correspondence conditions below.

## 2. Phase 10I · Stock, attribution and reversal

### I1. Conservation and identifiability

Fix a finite rooted tree of ledger prefixes, with an empty virtual origin. Each node applies one transfer to its parent's inventory. Each output has a branch-local fresh identity and an integer pair $(g,z)$, gross value and the amount tagged as belonging to a specified cohort, with $0\le z\le g$. Inputs are distinct live outputs. A transfer consumes exactly those inputs, adds its named outputs and satisfies the **componentwise** equality

$$
\sum_{\rm inputs}(g,z)+I=\sum_{\rm outputs}(g,z)+E+F .
$$

$I,E,F$ are declared inflow, exit and fee pairs. Fees leave this accounting boundary. A subsequent return requires an explicit inflow. A change output remains live. Zero-value bins are allowed. Unconfirmed authorizations create no additional stock. This model scores observed inventories and does not implement pending reservations or an authorization protocol.

**Theorem.** At every node $v$, live balance plus cumulative fees and exits equals cumulative inflow along its unique ancestry. Each named output is live exactly when created and still unspent on that path. Given the transfers including their tags, this inventory is unique. Given only gross amounts and total tagged input $T$, a bin of gross capacity $c_j$ among output, exit and fee bins of total capacity $C$ has the sharp range

$$
\max(0,T-C+c_j)\ \le z_j\le\ \min(c_j,T),\qquad 0\le T\le C .
$$

**Proof.** Start with zero. Retained outputs cancel when the transaction equality is added to the prefix invariant. Freshness and removal of precisely the live inputs imply the set characterization and uniqueness by induction. For the range, the other bins hold at most $C-c_j$. For any integer in the displayed range, place the remaining tag greedily in the other bins up to capacity. Remaining capacity suffices at each step. Because the tag is fungible, assigning those bins to individual incoming tagged and untagged units in any order realizes the routing. The proof gives a local range before downstream observations. Simultaneous endpoint choices need not sum to $T$.

One tagged and one untagged unit splitting into two unit outputs already give two possible tagged states. If only the first is exposed, the ledger can support either zero or one exposed unit. A deterministic attribution convention selects a scenario. It cannot establish ownership from these totals. A world below fixes one assignment at each node, including common prefixes shared by sibling views.

### I2. Two clocks

Let $P(v)$ be the path to tip $v$. Replaying it from the origin gives the stored snapshot by I1. When switching from $u$ to $v$, restore the last common ancestor and apply only the new suffix. The resulting state equals full replay because both evaluate the same deterministic transfers from the same prefix. Alternative siblings may spend the same predecessor. They cannot both contribute stock to the current tip.

For **branch-recomputed** additive scores with identical contributions on the common prefix, replace the old suffix by the new one. If the prefix and suffix scores are $p,x,y$, this gives $(p+x)-x+y=p+y$. For **operational** reporting the observations are an ordered list of active views $(v_t,h_t)$ with nonnegative integer dwells, at least two observations and positive total dwell. Views can repeat. Prior elapsed contributions remain on the record. A new observation invalidates the earlier current-view handle even on a return to the same tip.

These identities concern realized contributions. Subtracting separately optimized suffix scores is generally invalid. For two trajectories with (prefix, old suffix, new suffix) equal to $(5,0,5)$ and $(0,5,0)$, the full old and new maxima are 5 and 10. Subtracting and adding the suffix maxima gives $5-5+5=5$, missing half the new optimum. Reuse a sufficient prefix state or recompute. If later evidence changes which worlds are possible, distinguish a retrospective reappraisal from an append-only log of previously issued reports.

### I3. How much exposure can unmatched assets hide?

Fix a pair of snapshots and priors. Give each tagged unit the cut of its output. Write $A_D(r)$ and $A_M(r)$ for tagged mass of **finite** cut at most $r$ in the two models. A comparison unit can cover one demand unit when its cut is no larger. Ignore infinite-cut demand for finite thresholds.

**Theorem.** The minimum unmatched demand under this rule is

$$
\delta=\max\left(0,\max_{r\in\mathbb N_0}\{A_D(r)-A_M(r)\}\right).
$$

It is also the least nonnegative additive correction valid simultaneously at all positive integer thresholds for these two snapshots.

**Proof.** Demand of cut at most $r$ must use supply from that prefix. For sufficiency process increasing cuts, adding new supply before matching new demand. Any surplus supply remains eligible forever. With $u$ unmatched so far, the next cumulative unmatched count is $\max(u,A_D(r)-A_M(r))$, since prior matches used exactly the previous demand less $u$. Induct from zero. Taking threshold $r+1$ realizes a positive maximum. Equal total value alone is insufficient. Two units of cut zero against even nine units of cut one leave two unmatched at threshold one.

For any whole-history assignment $\alpha\mapsto\beta$ between two nonempty models with aligned views and clocks, this gives

$$
J_3(D)\le J_3(M)+\max_\alpha\sum_t h_t\delta_t(\alpha,\beta).
$$

Sum the stage inequalities along the assigned history and maximize. The correction may be loose because different stages can require different maximizing thresholds. Zero defect suffices without matching output names. A separate stage-wide cut comparison is needed for governance and $J_1,J_2$. The matching concerns risk mass only and supplies no causal lineage evidence. It must be applied to histories that already satisfy I1–I2.

## 3. Phase 10J · One history, one explanation

### J1. Admissibility

Fix a finite list of candidate worlds. Each gives a ledger with fixed attribution, an interpretation of the observations, a nonempty finite root universe $R$, an adverse clause family per stage for governance and every live output, a nonempty set of mobile states $F\subseteq R$ and stage edges. All mobile states can start. A history must follow edges to the end. The edges can forbid a dead prefix from completing. They do not depend on the persistent set chosen below.

For a candidate world, each observed report that contradicts the world's prediction has a scope $D_j\subseteq R$. Under the declared observation rule a discrepancy is possible exactly when at least one root in that scope has failed persistently. An affected source can still report accurately. An empty scope for a discrepancy rules out the world. Correlations are explicit through shared roots. No likelihood, statistical independence or authentication semantics are implicit. This is a stipulated model of possible disagreement. It could fail, for example, if one faulty source cannot consistently produce several required outputs.

One persistent set $B$ hits every discrepancy scope and satisfies $|B|\le b$. One complete mobile path $\alpha$ supplies $F_t$. For each observation the prior is $B\cup F_t$. Overlap counts once in this union. Only $B$ explains report discrepancies in this model. Mobility is restricted by the declared states and edges, separately from $b$. Quantification is over full tuples $(\text{world},B,\alpha)$. Inference here is retrospective and existential, with no online strategy, stochastic transition or probability of failure.

For an event $C$ and fixed prior $F$, the additional persistent cost of **both** explaining all discrepancies and making the event true, allowing $F$ itself to explain discrepancies in this particular joint query, is

$$
\min_{c\in C}\left(|c\setminus F|+
  \operatorname{hit}\{D_j:D_j\cap(F\cup c)=\varnothing\}\right).
$$

Here $\operatorname{hit}$ is minimum transversal cardinality, zero for no constraints and infinity for an empty constraint. To realize clause $c$ one must pay its missing roots. Only still-disjoint discrepancies need extra hits, and a minimum transversal suffices. Separate minima can double count the same root. With the event and two reports all requiring $a$, the joint cost is one. Changing the event to $b$ gives two. In the history query the prior for evidence is persistent only.

Let $k_t$ be the minimum of the governance and all live output cuts. Let $X_t$ sum the tagged amounts of outputs with cut strictly below a common integer $\tau>0$. For complete histories in a nonempty family $\mathcal H_b$ compute

$$
J_1=\min_{\eta\in\mathcal H_b}\min_{t>0}k_t,\quad
J_2=\max_{\eta\in\mathcal H_b}\sum_t h_t\,\mathbf 1[k_t<\tau],\quad
J_3=\max_{\eta\in\mathcal H_b}\sum_t h_tX_t .
$$

A stage with zero dwell can affect $J_1$. A zero-value asset can still trigger the stage alarm. Only exposure of the specified cohort contributes to $J_3$. Each coordinate may have a different witness. An empty family is an inconsistency or missing model, never an assurance result.

**Forward recurrence.** At a fixed world, persistent set and current mobile state, retain prefixes of $(k_t,X_t)$ undominated under componentwise smaller cuts and larger amounts. Append local values along incoming edges, prune at the same state, and union across terminal states and worlds before final pruning. At the initial layer every allowed state receives its one-stage row. By induction any dropped prefix has a dominating representative admitting every same suffix. The local order survives appending this suffix. Conversely every retained row extends an actual prefix. Final rows therefore preserve all the stated adverse extrema, including arbitrary nonnegative repricings of the recorded alarms and amounts. They do not preserve the full set of projected patterns. Use unpruned enumeration to assert equality of those sets.

**Failure of stagewise maximization.** With one tag fixed in one of three columns at a common split and one different column exposed in each sibling, each stage separately can expose one unit. The maximum coherent sum is one, while independently choosing the allocation three times gives three. The same failure arises with persistent domain explanations. Conversely a model that wrongly separates a shared root can *understate* exposure. The direction depends on which feasible family has been changed.

### J2. Inverse recurrence for a joint claim

Fix a nonempty finite list of probes. Probe $(t,0)$ means $k_t<\tau$. Probe $(t,q)$ with integer $q>0$ means $X_t\ge q$. For a subset $S$ of probes define

$$
\rho(S)=\min\{|B|:\text{some complete history with this }B
             \text{ satisfies every probe in } S\}.
$$

This minimum is over all candidate worlds and mobile paths before imposing $b$. Use infinity for impossibility. $\rho$ is monotone under inclusion of requests. Even $\rho(\varnothing)$ may be positive because the reports still need explaining.

**Theorem.** For a fixed world, path, stage and clause $c$, reducing the number of missing roots below the threshold using persistent set $B$ is equivalent to hitting every $\tau$-element subset of $c\setminus F_t$ with $B$. Consequently one may compute $\rho(S)$ by a dynamic program of inclusion-minimal persistent sets, without enumerating complete mobile paths.

**Proof.** The threshold fails exactly when at least $\tau$ members of $c$ lie outside $B\cup F_t$. Any $\tau$ of them form a disjoint subset. The converse follows by reading the witness backwards. When the remainder has fewer than $\tau$ elements there is no constraint.

Represent an upward-closed family by its minimal generators. An empty collection represents impossibility and the singleton collection containing the empty set represents no restriction. Write $\min_{\subseteq}$ for removal of strict supersets. For two collections use

$$
L\lor R=\min_{\subseteq}(L\cup R),\qquad
L\land R=\min_{\subseteq}\{l\cup r:l\in L,r\in R\}.
$$

A set extends a generator on both sides precisely when it contains their union. This proves the conjunction rule. Disjunction follows from membership on either side. Apply disjunction to alternative event clauses and to alternatives among incoming edges. For a positive amount probe use disjunction over subsets of live assets whose tags sum to at least $q$, with conjunction of their threshold events. The implementation accumulates guaranteed tag totals capped at $q$, with each asset either skipped or counted once. Stage alarms also allow governance. An amount probe implies the alarm at the same stage.

Initialize each mobile state with the minimal transversals of the world's discrepancy scopes. At each step intersect incoming alternatives with requirements at that state. Preserve the world index. Induction gives exactly the upward closure of persistent sets enabling a path to that state with all probes so far. Process through the end even when the last requested probe was earlier. Take minimum generator size over all terminal states and worlds. This is $\rho(S)$. The proof depends on upward closure before the budget filter. A larger persistent set disabling an edge, invalidating a matching report, or changing a tag can invalidate this reduction.

**Why two computations?** The forward model enumerates actual feasible persistent sets including supersets. Only retaining minimal evidence explanations in that model could miss a harmful extra fault. The inverse calculation retains minimal generators of all requirements including exposure, so its pruning has a different justification. Both methods can require exponential space.

## 4. Phase 10K · From missing histories to a sharp audit

### K1. Exact price-independent transfer

Let $D,M$ now denote nonempty finite sets of aligned nonnegative exposure vectors. Examples include tagged amounts per observation, binary stage alarms or a specified list of binary probes from J2. Fix the population, comparison coordinates and semantics before computing the vectors. Nonnegative prices $p$ can represent dwell or priorities, with any required unit conversions specified. Repricing keeps the model and its attainable vectors fixed. Changes to schedules, eligibility or evidence require recomputation.

Write $V_D(p)=\max_{d\in D}p\cdot d$. Define $\Gamma(D\mid M)$ as the least $\gamma\ge0$ satisfying $V_D(p)\le\gamma V_M(p)$ for **every** $p\ge0$. If no finite factor exists it is infinity. This is a worst-case ratio in the indicated direction. A zero demand family gives zero even if the comparison also scores zero.

**Theorem.** With comparison vectors $m_j$,

$$
\Gamma(D\mid M)=\max_{d\in D}
\min_{\lambda\ge0}\left\{\sum_j\lambda_j:
             \sum_j\lambda_jm_j\ge d\right\}
=\max_{d\in D}\sup_{\substack{p\ge0\\p\cdot m_j\le1\ \forall j}} p\cdot d .
$$

**Proof.** A cover gives $p\cdot d\le\sum_j\lambda_j(p\cdot m_j)\le(\sum_j\lambda_j)V_M(p)$. A feasible dual price attaining the same value rules out every smaller factor. For each demand, if a positive coordinate receives no comparison supply, its unit price gives a ray and no finite cover exists. Otherwise a finite cover exists by scaling one supplier per needed coordinate. Finite linear programming duality gives equal attained optima. Finally maximize over demands. For rational inputs rational witnesses suffice. Clearing denominators gives the natural-number inequalities in the Lean file. Integer repricings yield the same factor by homogeneity.

This test may be much weaker than trace correspondence. The amount vector $(1,1)$ is covered by half of each of $(2,0),(0,2)$, with factor one and no single dominating comparison history. Cover coefficients are mathematical certificates. They do not describe a mixed physical ledger or an adversary choosing fractions of histories.

**Binary exception.** If both families are binary, $\Gamma\le1$ exactly when every demand support is contained in one comparison support. A positive demand coordinate forces total cover mass at least one, and when the mass is exactly one every positive-weight row must contain every required coordinate. For empty support take any comparison row. The converse uses one row. For integer tagged amounts one can ask the stronger question by expanding observations into all positive level probes. Summing their indicators recovers the amount. Independent prices on these levels test more than prices tied across levels.

**Composition.** For finite factors, $\Gamma(D\mid M)\le \Gamma(D\mid L)\Gamma(L\mid M)$ by applying the two inequalities to the same prices. Never multiply an infinite factor by zero. A sharp example appears in K4.

### K2. The audit criterion

For comparison model $M$ and budget $b\ge\rho_M(\varnothing)$ finite, let $\mathcal B_b$ contain the **inclusion-minimal** sets of probes $S$ with $\rho_M(S)>b$. Call such a set an obstruction. It is a set of exposures that cannot coexist within the budget even though every proper subset can. Feasibility of $S$ means some history contains all of $S$. It need not realize exactly $S$ and no other alarms.

**Theorem (joint exposure and local tests).** Suppose audits on windows $W\in\mathcal W$ check, for every demand history with support $S$, that some comparison history covers $S\cap W$. Different windows may use different witnesses.

1. A support is feasible exactly when it contains no element of $\mathcal B_b$ as a subset. Thus unit-factor transfer for binary probes is equivalent to no demand containing an obstruction.
2. The window checks imply that transfer for **every possible demand family** if and only if every obstruction is contained whole in at least one window. Testing all subsets up to size $k$ suffices universally exactly when $k$ is at least the largest obstruction size, with default zero.
3. For an obstruction of size $r>1$, the least factor on those coordinates for the all-ones demand is exactly $r/(r-1)$. A singleton obstruction forces infinity. If a demand contains the obstruction, the same number is a lower bound on the full factor.
4. For any demand support $S$, its factor is the fractional covering number of $S$ by subsets containing no obstruction. Equivalently this is the fractional chromatic number of the obstruction hypergraph induced on $S$, with infinity for an uncovered vertex. Maximize this number over demand supports for $\Gamma$.

**Proof.** Infeasibility is upward closed and the probe set is finite, giving part 1 by K1. If a demand contains an obstruction, a window containing it rejects that demand. Conversely a missed obstruction is itself a candidate demand support. Each tested projection is a proper subset and therefore feasible, although the entire support fails. This also proves the lower bound on universal test order. For part 3, every comparison history covers at most $r-1$ coordinates of the obstruction. Uniform prices give the lower bound. Each of the $r$ single-deletion subsets is feasible, so weight their witnesses by $1/(r-1)$ each. A singleton lacks any supplier. For part 4, each feasible subset can be extended to a comparison support. Conversely intersecting any comparison support with $S$ gives an obstruction-free subset. Replacing rows by those intersections, or allowing their subsets, leaves the minimum cover mass unchanged. Apply K1.

The criterion tests which concurrent exposures are possible. It says nothing about exact probabilities or agreement on the absence of extra alarms. For a fixed set of demand histories a smaller audit can suffice. Finding the obstruction family may itself be expensive. The result does not allow an auditor to infer its largest size from successful pairwise tests.

### K3. Sharp limit of local agreement

Let a family of nonempty windows $\mathcal W$ cover $n$ observation coordinates. Write $c^*(\mathcal W)$ for the minimum total weight of a fractional window cover, with covering weight at least one per coordinate. If unit-factor comparison holds for all nonnegative prices supported on each individual window, then

$$
V_D(p)\le c^*(\mathcal W)V_M(p).
$$

Indeed, for any window cover $\lambda$ and demand row $d$,

$$
p\cdot d\le\sum_W\lambda_W(p|_W\cdot d)
\le\sum_W\lambda_W V_M(p|_W)
\le\left(\sum_W\lambda_W\right)V_M(p),
$$

where $p|_W$ is zero off $W$. Minimize the last expression. The proof also works with window-specific factors as costs in a fractional cover. The bound is attained even when both models have **identical sets of projected binary patterns** on each tested window.

**Realization with evidence and branch switches.** At a common split retain one tagged unit and a separate untagged marker of value two. Each sibling spends that same marker into a unit of change and a unit fee. The tagged output remains live. Visit each sibling once, with unit dwell. All reports say clear. For every subset $S$ admit a candidate whose true adverse event for that unit occurs exactly at the views of $S$. Use the always-true clause there, the empty family elsewhere and no mobile failures. The reported all-clear conflicts with the candidate exactly on $S$.

In $D$, one common domain can explain any set of discrepancies. In $M$, one domain corresponds to each window and affects exactly its reports. Budget one then allows precisely the subsets of individual windows. Every pattern on any tested window is available in both models. The full demand support in $D$ has factor $c^*(\mathcal W)$ by K1. All probes refer to the same conserved unit in successive operational intervals. There is no summation of sibling balances. This is an existence construction with stipulated observations, not an inference of a common dependency in a deployed system.

For all $k$-subsets, $1\le k\le n$, the sharp factor is **$n/k$**. Uniform weights $1/\binom{n-1}{k-1}$ cover each coordinate once. Summing the $n$ cover constraints proves the reverse bound. Equal dwell attains it. The three-view case has possible supports on the comparison side contained in $110,101,011$. Half a copy of each covers $111$, and prices $(1/2,1/2,1/2)$ prove optimality. With unit dwell $J_2,J_3$ are both 3 against 2, while both $J_1$ values are zero. No fixed finite-order audit alone can bound the ratio independently of horizon. At $k=n-1$ every proper projection can agree while a full-history certificate still fails.

### K4. Two mechanisms can multiply

Arrange $ab$ sibling observations in $a$ rows and $b$ columns, with $a,b\ge2$. At the common split create $b$ unit outputs, a reserve of capacity $b-1$ and the two-unit marker. Total gross is $2b+1$ and exactly $b$ units are tagged. At view $(i,j)$ only output $j$ can be exposed, by the failure of the root governing row $i$. Use threshold one, one persistent failure, unit dwell and no mobile changes. The same assignments persist across all views.

| Root representation | Tag assignment at split | Largest exposed support | Maximum tagged unit-hours |
|---|---|---|---:|
| One shared root | All columns tagged | Entire grid | $ab$ |
| One root per row | All columns tagged | One row | $b$ |
| One shared root | One tagged column, remaining tag in reserve | One column | $a$ |
| One root per row | One tagged column, remaining tag in reserve | One cell | $1$ |

The single-column alternatives range over all columns. Under each variation every individual cell still has maximum exposure one. Uniform prices give factors $a$ and $b$ from the first to second and second to fourth rows of the table. Covering the grid by rows and each row by its cells proves the matching upper bounds for arbitrary nonnegative prices. Thus K1's product bound is attained. The separate changes preserve gross outputs, total cohort stock and branch fees. This is a comparison of scenario assumptions. It does not establish that a given wallet has two independent sources of error.

### K5. Almost identical worst-case scores can conceal a large structural difference

Allow a budget $b\ge1$ in K3. Let $H$ be the collection of report sets covered by one domain. Assuming their union covers all views, the feasible supports are subsets of unions of at most $b$ sets of $H$. Against a common-domain demand model the factor $\Gamma_b$ is the fractional covering number by such unions. The smallest budget achieving $\Gamma_b=1$ is the **integral** cover number of $H$, by the binary exception. Put $f=c^*(H)$. Then

$$
\max(1,f/b)\ \le\ \Gamma_b\ \le\
\frac{1}{1-(1-1/f)^b}.
$$

For the lower bound expand each weighted union cover into its at most $b$ constituents. For the upper bound normalize an optimal fractional cover to a probability distribution, draw $b$ times with replacement and use the resulting union. Each view has inclusion probability at least $1-(1-1/f)^b$. Scaling the distribution by its reciprocal gives a fractional cover. This randomized proof constructs deterministic LP weights. It introduces no failure probabilities.

**Separation.** Take $m$ domains and one view for every $r$-subset of them, affected by precisely that subset. For $1\le r,b\le m$ one has

$$
\rho(\text{all views})=m-r+1,\qquad
\Gamma_b=\frac{\binom mr}{\binom mr-\binom{m-b}r},
$$

with a zero binomial for an insufficient upper argument. A domain selection misses exactly the views lying in its complement. A uniform choice of $b$ distinct domains covers each view with the same fraction, and uniform view prices give the reverse bound. For $m=6,r=3,b=3$, every reweighting is bounded by $20/19$, yet the full support requires four domains. More strongly, with $m=4s,r=2s,b=s$, the missed fraction is at most $2^{-s}$ by multiplying the successive conditional miss probabilities of sampling $s$ domains without replacement. Thus $\Gamma_b\to1$ while the additional budget needed for full exposure grows as $s+1$. No tolerance above one certifies a bounded additive error in persistent-domain count across this family.

## 5. Reading the result as a conditional assurance argument

For a specified deployment candidate, first freeze the claim, cohort, active views, dwell convention, adverse events, residual unit, mobile transitions and persistence budget. For every possible concrete history, a single comparison history with no larger stage-wide cuts and zero I3 defect at each stage suffices for the three 10H inequalities. This follows by transporting each history's stage alarms and exposure and then taking the three extrema separately. A mapped root witness and compatible evidence can supply such a comparison. In particular, if each mapped persistent set hits every required comparison discrepancy, mapped mobile paths are admissible, and H1 applies to stage-wide events, the root-count and structural conditions follow. The asset comparison must still be justified. Matching a different world at each stage is inadequate.

Alternatively J2–K2 give a necessary and sufficient test for universal binary exposure dominance on the chosen probes. Including stage-wide probes for all positive thresholds through one above the largest finite cut in either model also orders the corresponding stage cuts, including infinity, when one comparison history covers the joint support. Including every positive integer amount level up to the largest attainable tagged stock recovers amount order for the specified threshold. The executable inverse recurrence treats **one common threshold at a time**. Separate runs at different thresholds need not have the same witness. A joint claim requires preserving the common persistent set and path across all its probes.

For CSTDAF, this supplies conditional mathematical tests for the M component. Architectural evidence must still justify the world list, domain scopes, permitted correlations and membership of the real system. Protocol evidence must justify observation and spend semantics. Implementation evidence must link the executed code, inputs and snapshots to those semantics. Operations must substantiate clocks, durable recovery and actual administrative separation. Deleting a possible world from the demand side can only reduce its worst-case exposure. Deleting one from the comparison side can increase the transfer factor or make it infinite. Neither move establishes physical security. A supported contradiction can still defeat a claim even with perfect model-to-model transfer.

[Reproduce the computations and inspect open obligations](EVIDENCE.md) · [Scope of the contribution against prior work](RELATED_WORK.md)
