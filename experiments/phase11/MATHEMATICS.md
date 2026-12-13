# Containment after classical signature failure

**Don Michael Feeney Jr. · Phase 11 · Finite-model results**

[Research guide](README.md) · [Information and correlation](INFORMATION.md) · [Architecture](ARCHITECTURE.md) · [Verification](EVIDENCE.md) · [Prior work](RELATED_WORK.md)

What survives if an adversary can already produce the classical signatures? The decisive object is the family of **complete histories that enable an unauthorized action at the final verifier**. A count of cryptographic algorithms, a wallet decision and a branch height are each insufficient to identify this family.

Sections 1–3 give an exact test for a finite model. Sections 4–6 specialize it to obtain closed forms and optimal schedules. The [information model](INFORMATION.md) challenges the assumption that different token names represent separate unknowns. The results are conditional. Their labels do not modify [CSTRAT](../../CRYPTOGRAPHIC_MIGRATION_RESILIENCE.md), [CSTDAF](../../DEPLOYMENT_ASSURANCE.md) or [Phases 10H–10K](../phase10k/MATHEMATICS.md).

## 1. Specify the failure before computing resilience

Fix a public design or a public causal design policy. Fix a finite family of candidate worlds with times $0,\ldots,N-1$. A world fixes the observed views, tagged balances, eligibility of actions, accepted authorizations, observation discrepancies and resource windows. Include the initial state, transition intervals, recovery, aborted changes and reversals that are in scope. The timing of a step is public observation, policy choice, acquisition, then decision. Take a separate family for a different policy unless the observation and response rules are already parameterized.

* $Q$ grants the ability to satisfy every specified broken classical signature check on the target statements. Public keys and required public data are assumed available in those cases. Multiple copies of that same failure are free. This is a counterfactual capability, with no estimate of time to quantum computation. A hidden public key, unsatisfied maturity condition, missing hash preimage or inaccessible physical interface requires its own treatment. Grant any other predicates assumed defeated too.
* $K$ contains $Q$ and any other initially known capabilities. A persistent set $B\subseteq R$ of unit-cost domains is chosen once. It must intersect each discrepancy scope in $\mathcal D$ under the [10J discrepancy convention](../phase10k/MATHEMATICS.md). Reports can share roots. Affected sources may also report truthfully. If a prior failure is allowed to explain a discrepancy, discharge that scope explicitly. Mere knowledge of a signature does not imply a failed auditor.
* Each token $i$ has suppliers $D_i\subseteq R$ and acquisition times $A_i$. A hit on $D_i$ grants that capability when required, including future versions if the domain persists. This models a standing power. A time-limited compromise instead consumes one mobile opportunity to learn one eligible token. At time $s$ at most $c_s$ such tokens may be acquired, including zero. Windows and capacities are exogenous. Acquiring one token cannot silently issue another.
* Let $X_s$ be the acquired subset. Knowledge by $t$ is $K_t=K\cup\{i:D_i\cap B\ne\varnothing\}\cup\bigcup_{s\le t}X_s$. It grows monotonically. Which tokens confer **authority** depends on the active verifier. A renewed identifier with a publicly derivable successor is represented by the same effective capability when earlier capture suffices. A disjoint new label alone is no evidence of renewal.
* A probe $j$ at time $t_j$ has nonnegative weight $w_j$ and alternative routes $\mathcal P_j$. Each route is a conjunction of pairs $(i,d)$ with $0\le d\le t_j$. It is enabled exactly when $i\in K_d$ for all pairs. An empty route is unconditional. An empty family is impossible. An early controller appointment that can still authorize today is a route with early deadlines. Revoking that route removes it from the current predicate. Eligibility outside the capability model must be checked separately or incorporated in the worlds.

A history is one world, one admissible $B$ and **all** acquisition choices to the horizon. Here every prefix of acquisitions can be extended by idling. A probe tests an opportunity without consuming inventory. Joint truth means the opportunities coexist on that history, even if exercising one would remove another. Counting completed transfers, concurrent state changes, feedback from exercising powers or mutually exclusive controller installations requires a state-transition model enforcing those effects. A compilation into worlds must preserve legal complete histories in both directions for an exact claim. An overapproximation supports one-sided certification only.

The deterministic definition excludes guessing unobserved tokens. Section 1 of [the separate information analysis](INFORMATION.md) shows why this distinction matters.

## 2. A joint cost from time conflicts and evidence

For a set $S$ of requested probes, choose **one** world and one route for each $j\in S$. Drop already granted tokens in $K$ and keep the earliest required deadline $d_i$ for each remaining distinct token. Let $T$ be this set of tokens. Define

$$
W_i=A_i\cap[0,d_i],\qquad
C(U)=\sum_{s\in\bigcup_{i\in U}W_i}c_s,\qquad U\subseteq T.
$$

Call $U$ deficient if $|U|>C(U)$. Write $\mathcal C$ for the inclusion-minimal deficient sets. Their supplier unions $H_U=\bigcup_{i\in U}D_i$ are persistent obligations. Let $\tau$ be minimum hitting-set cardinality with $\tau(\varnothing)=0$ and $\tau(\{\varnothing\}\cup F)=\infty$.

**Theorem 1.** The least total persistent budget that explains the evidence and enables every requested opportunity is

$$
\rho_Q(S)=\min_{\text{world, routes}}\tau\left(\mathcal D\cup\{H_U:U\in\mathcal C\}\right).
$$

A minimum over no possibilities is infinite. This includes a requested probe with no accepted route in any world.

**Proof.** Expand each time $s$ to $c_s$ distinguishable slots. Connect token $i$ to all slots at times in $W_i$. Each token still missing after $B$ must be assigned one slot and distinct tokens need distinct slots. Earliest use suffices because knowledge persists. A schedule gives this matching by taking first acquisitions. A matching gives a complete schedule by leaving all remaining slots idle.

By Hall's theorem the unsupplied tokens can be matched exactly when they contain no deficient subset. Every deficient subset contains a minimal one by finiteness. A minimal one survives intact exactly when $B$ misses its supplier union. Thus $B$ must and need only hit all those unions and all discrepancies. Minimize over the common choices. This proves both directions. Disjoint time components can be processed separately because their capacities and token counts add, so a minimal deficiency cannot straddle them. ∎

[The solver](containment.py) retains minimal root sets, which can be more useful than their sizes. Removing supersets of an obligation preserves the hitting predicate. An empty supplier union for a deficient set rules out that route. An empty discrepancy scope rules out the world. The algorithm enumerates route products, minimal obstructions, transversals and probe subsets. There is no polynomial-time claim. Even with no acquisition slots the construction contains general hitting set.

**Example.** Two probes require $x$ and $y$ with separate persistent suppliers $a,b$ and just one shared early slot. Both singleton costs are zero. Their joint cost is one because the deficient pair requires a hit on $\{a,b\}$. With weights 5 and 6, budget zero permits at most 6. Budget one permits 11. Two discrepant reports both scoped to $\{a\}$ already require that same root and the total remains one. Adding independently minimized evidence and event costs would count it twice. An *additional* cost relative to a known failed set instead contracts the obligations it already hits.

## 3. Complete histories and model-to-deployment correspondence

**Theorem 2.** Require $\rho_Q(\varnothing)\le b$ first. Otherwise the admissible family is empty and the result is **inconsistent or unknown**. Conditional on this check, universal containment of the listed bad outcomes is equivalent to

$$
\min_j \rho_Q(\{j\})> b.
$$

For common nonnegative weights and aligned probe identities, the largest weighted exposure on one complete history is

$$
E_Q(b;w)=\max_{S:\rho_Q(S)\le b}\sum_{j\in S}w_j .
$$

**Proof.** A single realized bad probe refutes universal containment, and a finite minimizing singleton witness is a full history by Theorem 1. Every history realizes its own enabled set. Conversely, a feasible request has a realizing history whose enabled set includes it. Extra probes cannot reduce a nonnegative score. ∎

Use **zero mobile opportunities**, no other grants and $b=0$ to ask about the broken primitive alone. A zero persistent cut with positive mobile capacity may still use several captures. Zero exposure does not prove containment when a bad event has zero weight. One reachable route entirely in $Q$ suffices to refute containment at any budget admitting that world. Adding checks to a different route cannot change this witness. Adding that route to a previously safe model is a strict counterexample to lifting external governance safety to settlement.

For each world with its own valuations compute the maximum with its own weights and take the largest such result. Pairing the cheapest route from one world with the asset weight from another is generally unsound. For example, one world can have a free exposed unit and the other 100 protected units. The worst exposure is one. An existential history is sufficient to refute a universal claim. It does not prove the existence of one online strategy that wins in every hidden world.

**Connection to earlier coordinates.** Use the [branch ledger](../phase10k/ledger.py) with a single tag allocation per prefix. Each active output contributes its live tag times dwell to one probe at that observation, with routes combined by disjunction to avoid double counting. Fees and exits leave the accounting boundary. Operational exposure retains previous observations. Current stock uses only the selected branch. Discrepant evidence, capability retention and accepted versions need their own rollback rules.

At threshold one, an enabled route corresponds to zero additional root cost at the realized knowledge state. Theorem 2 then scores the operational analogue of $J_3$. For $J_2$ combine all in-scope governance and output alarms into **one** disjunction per stage and use dwell alone. The gate-only experiment restricts this list to governance. For a structural query at a given history, hit the missing tokens' supplier sets with additional roots, allowing those roots to supply the required deadlines counterfactually. Minimize over routes, outcomes, complete admitted histories and **post-initial** stages for the analogue of $J_1$. This is a different question from $\rho_Q$, which jointly pays for persistent causes and evidence from the outset. The all-stage minimum in the design frontier includes stage zero. Higher alarm thresholds require compiling near-misses as well as exact authority. No numerical equality with arbitrary earlier mobility graphs is claimed.

**Corollary 2a (transfer).** For two nonempty aligned systems $D,M$, model $M$ bounds every nonnegative weighted exposure in $D$ at every budget where both are defined, provided $\rho_M(S)\le\rho_D(S)$ for all requests. Conversely, if $M$ is feasible whenever $D$ is and the bounds hold for all such budgets and weights, the cost order follows.

**Proof.** The order gives inclusion of the downward-closed feasible families. For a finite cost in $D$, choose that budget and unit weights on $S$, zero elsewhere. To attain $|S|$ the model must realize every member. The empty request uses the feasibility hypothesis. ∎

For a stronger prior-sensitive check, compile Theorem 1 to the minimal persistent causes $C(S)$. Allow a prior set $F$ of **already failed roots**, including their explanatory powers. The additional cost is $\min_{c\in C(S)}|c\setminus F|$. Thus [Phase 10H's root-map argument](../phase10h/MATHEMATICS.md) applies to joint requests *after* compiling time and discrepancy constraints. Every concrete cause $c$ must contain a model cause after mapping, $a\subseteq p[c]$, for cut order under all such priors. Necessity takes $F=c$, and sufficiency uses $a\setminus p[F]\subseteq p[c\setminus F]$. In a disjoint union of worlds use an explicitly aligned root universe or compare witnesses world by world. Unaligned inventories require the separate [10I transport argument](../phase10k/MATHEMATICS.md). Correspondence of modeled histories to deployed histories is an evidence obligation under CSTDAF.

**Public evolution limit.** Suppose the adversary can copy all state relevant to generating authorized messages, see the same inputs and run every transition and message generator. Assume the final receiver has no other way to distinguish origin and that legitimate execution can produce the target transcript. A copied deterministic state evolves identically by induction. Even fresh local coins sampled by a simulator give the same transcript distribution when no surviving check binds an unavailable secret, channel or physical event to the legitimate source. Any verifier that accepts this honest transcript distribution with probability $p$ accepts its exact simulation with probability $p$. This is an indistinguishability statement under an explicit simulation hypothesis. Public coordination can change which powers are needed. It cannot create a distinguishing fact from completely reproducible inputs. There is no need for a hidden topology in the positive results below.

## 4. Placement, recovery and effective versions

Use $n$ authorization lanes with one vote per lane, threshold $1\le q\le n$ and no alternative accepted path. The effective version at $t$ is $v_t$. Votes from other versions are unusable. Tokens of a returning version work again. No token for a different version is derivable or usable early. Persistent domain $r$ controls the same set $L_r$ of lanes for every version. A mobile opportunity can capture any one current lane. There is no evidence conflict in this specialization, or the optimization is restricted to a common nonempty family of admissible $B$. Separately at most $a_f$ lanes may be unavailable under an omission envelope, with the maximum attainable. Available honest lanes can serve.

$$
g_b=\max_{|B|\le b}\left|\bigcup_{r\in B}L_r\right|,\qquad
L(t)=\sum_{s\le t:\ v_s=v_t}c_s,\qquad P=\max_t L(t).
$$

**Theorem 3.** For a fixed public version sequence the maximum controlled votes at every stage are simultaneously $\min(n,g_b+L(t))$. Containment across the entire horizon and service under the separate omission envelope hold exactly when

$$
g_b+P<q\le n-a_f.
$$

A feasible threshold exists exactly when $g_b+P+a_f<n$.

**Proof.** A persistent set controls at most $g_b$ lanes and each visit contributes at most its mobile capacity. Fix an attaining set once. On each visit take previously uncaptured lanes of the current version outside that set until capacity or lanes run out. This online rule attains every bound, including nonconsecutive returns, by induction on visits to that version. The largest omission removes $a_f$ votes. Combining both inequalities proves the claim, with least feasible threshold $g_b+P+1$. ∎

This simultaneous attainment is special. Section 2's two-probe example refutes it in general. The separate service requirement is weaker than simultaneous Byzantine safety and liveness. If compromised lanes can also withhold votes during other outages, recompute maximum joint unavailability. If a controller can install a permanent key or a settlement route remains classical, use Theorems 1–2 with those alternatives. A single common operator controlling all lanes gives $g_1=n$ and makes every threshold infeasible.

[The placement search](design.py) computes the maximum union for each budget by retaining the least root count for each reachable lane union. Processing the next root either leaves a union unchanged or adds all its lanes. Induction gives exact minima. Budgets above $n$ need no more steps in the coverage vector because a witnessing root for each controlled lane suffices. Each candidate includes a site, operator and failure family. Their independence is a modeling choice to be challenged, never an inference from their names.

## 5. A sharp cost of reusing authority

Keep Theorem 3's hypotheses, set $c_t=1$, allow at most $d\ge1$ effective versions and let $r=\max(0,q-g_b-1)$. A version receives exactly its first $\min(r,n_v)$ safe uses under the attaining strategy if visited $n_v$ times. Thus

$$
N=\sum_v\min(r,n_v)+\sum_v(n_v-r)_+,\qquad
\#\text{exposed uses}=\sum_v(n_v-r)_+\ge (N-dr)_+ .
$$

An effective version is defined by what its credentials still authorize. Rotating a display label, reverting a watermark, or restoring a still-valid backup can return the same version. A finite stock of reusable versions cannot support an indefinitely long safe history with recurring unit captures at fixed $q,g_b$. This counts effective uses, with no identification between versions and bits of physical entropy.

**Theorem 4 (weighted optimum).** Suppose the version at each use can be chosen freely with full knowledge of the nonnegative weights. Set $h=(N-dr)_+$. The minimum over designs of the maximum weighted exposure equals the sum of the $h$ smallest weights among positions $r,\ldots,N-1$ with zero-based indexing. An empty sum is zero.

**Proof.** No exposure is possible in the first $r$ positions because the current version cannot yet have been used more than $r$ times. At least $h$ positions must be exposed and the strategy of Theorem 3 realizes them together. This gives the lower bound. For $r=0$ every position is exposed. For $N\le r$ use a single version. Otherwise assign version zero to the first $r$ uses and precisely the chosen $h$ cheap positions. Distribute the remaining $N-r-h\le(d-1)r$ uses among the other labels, at most $r$ each. The only exposed positions are the chosen ones. ∎

Example with $q=3,g_b=1,d=2$ and weights $(1,4,1,9)$ gives $r=1,h=2$. The optimum is 5 using $(0,0,0,1)$. Summing the two smallest weights overall gives the false answer 2. The first position cannot be made vulnerable to save a later one. The optimizing schedule knowingly permits exposure, so a hard containment requirement rejects every schedule in this instance. The lower bound holds on each realized sequence even if version choices are concealed, since the attaining rule needs only the current version. The attaining design assumes a known weight sequence and free reuse. This is a diagnostic bound, not advice to restore retired keys.

## 6. Fresh authority, timing and public information

Now impose genuine irreversible global renewal. A boundary $j\in\{1,\ldots,N-1\}$ takes effect before acquisition $j$. All *mobile* progress against the previous version becomes ineffective, with no reinstatement, derived credentials, pending delegated authority or cross-version overlap. Persistent controls continue. Within a period let danger at $t$ mean that the sum of capacities since the last boundary, inclusive of $t$, reaches residual requirement $k_t$. For uniform lanes take $k_t=\max(0,q-g_b)$. More generally this is an explicit per-world suffix assumption. A timing plan cannot alter the loads or thresholds used to assess that plan.

**Theorem 5.** In each world and at each time with a dangerous suffix let

$$
s_t=\max\left\{s\le t:\sum_{u=s}^t c_u\ge k_t\right\}.
$$

A fixed plan is safe for all worlds exactly when it intersects every integer interval $[s_t+1,t]$ across those worlds. No dangerous suffix gives no constraint. An empty interval makes universal containment impossible.

**Proof.** The actual last start, including sentinel 0, must be greater than $s_t$. Earlier starts include the same dangerous suffix by nonnegativity. A later start is safe by maximality. This is precisely the stated intersection condition. The argument works for any suffix danger predicate closed under extending the suffix to the left. If $s_t=t$ even immediate renewal fails. ∎

For unit prices, process by increasing right endpoint. Select the right endpoint of each as yet unhit interval. The intervals that force selections are pairwise disjoint because each next left endpoint exceeds the previous selected point. They certify an equal lower bound. This is the classical interval transversal argument. For nonnegative boundary prices, [the optimizer](renewal.py) builds a directed acyclic graph with sentinels $0,N$. Permit $i\to j$ for $i<j$ exactly when no obligation lies strictly between them. Charge the price of entering $j$, with terminal price zero. A missed interval lies strictly inside one gap between consecutive selections, and conversely. Hence shortest path is optimal. Reject empty intervals before this construction.

**Causal refinement.** Let $I$ be the worlds consistent with the public signal prefix observed before choice $t$, and let $s$ be the previous start. Permitted actions wait or renew, with renewal excluded at 0. Their resulting start $s_a$ is $s$ or $t$ respectively. Disallow any action for which a world in $I$ reaches its threshold now. With terminal continuation value zero, the exact minimum worst cost is

$$
V_t(I,s)=\min_{a\ {\rm permitted}}\left[p_t(a)+
\max_{I'\ {\rm next\ signal\ child\ of}\ I} V_{t+1}(I',s_a)\right].
$$

An empty minimum means infeasibility. At the last stage use zero in place of the child maximum. Initially maximize over possible initial signals. Every causal policy must choose the same current action throughout $I$. Future child policies may be chosen independently because distinct prefixes never merge in the information tree. Backward induction proves necessity and constructs the minimizer. Signals and worlds are exogenous here. A hostile report must be included among possible signal sequences, with the same persistent explanation throughout. There is no guarantee of observing a private compromise.

**Strict separation.** Consider two public load profiles $A=(1,0,0,1,1)$ and $B=(1,0,1,1,0)$ with requirement 2 and prices $(2,3,1,2)$ at boundaries 1–4. In $A$ one needs boundary 4 and a hit in $[1,3]$. In $B$ one needs boundary 3 and a hit in $[1,2]$. Each known world alone costs 3. A fixed schedule needs 3, 4 and a hit in $[1,2]$, costing 5. With current load publicly observed before each choice, renew at 1, then at 4 in $A$ or 3 in $B$ for worst cost 4. Waiting at 1 forces 2 and 3 in $B$, also costing 4. Renewing at 1 already forces cost at least 4 in $A$. Thus $3<4<5$. This is the value of information for defense even when every decision is public.

The returned sequence $(0,1,0,2)$ at $g_b=1,q=3$ looks like a reset at every boundary. The interval rule applied without its retirement premise would claim safety, while two visits to zero suffice at time 2. Permanent recovery appointments and a classical final route likewise invalidate the reset premise. These are tests of the abstraction, not exceptions to be discarded.

## 7. When only part of the committee renews

[Optimizer](selective.py) · [Independent exhaustive search](test_selective.py)

Global replacement may waste resources. Consider a fixed $q$-of-$n$ committee, where the adversary may retain any $b$ distinct permanent lanes and additionally learn up to $c_t$ distinct current credentials per time. Each renewed lane receives a fresh, nonreturning credential. Other lanes retain their old authority. Renewals commit before the current capture and have no downtime. There are no alternative routes or common failures. A plan is deterministic and public. Assume each lane has a time-independent nonnegative replacement price, unrestricted simultaneous replacement, and free initialization at 0. Require safety at **every** decision. A separate omission constraint such as $q\le n-a_f$ still applies.

Set $k=q-b$. If $k\le0$ the problem is infeasible. Otherwise, for each $t$ let $s_i(t)$ be the latest installation time of lane $i$ (initially 0), and write $C(j,t)=\sum_{u=j}^t c_u$, including $C(t+1,t)=0$.

**Lemma 8a.** Maximum mobile coverage of current credentials at $t$, before granting permanent lanes, is

$$
m_t=\min_{0\le j\le t+1}\left(\#\{i:s_i(t)<j\}+C(j,t)\right).
$$

**Proof.** Each current credential has acquisition window $[s_i(t),t]$. The windows are nested. Any nonempty subset's union starts at its earliest installation time. For fixed earliest time, including all lanes installed at or after that time maximizes the matching deficiency. Hence the deficiency is the maximum of $\#\{i:s_i(t)\ge j\}-C(j,t)$, with $j=t+1$ covering the empty subset. A non-installation time cannot increase that maximum, since advancing to the next installation preserves the count and can only reduce capacity. Subtract from $n$ by the [deficiency formula](INFORMATION.md). ∎

Permanent lanes can be chosen outside a maximizing matching until the universe is exhausted. Thus $\min(n,b+m_t)$ is the exact worst count at $t$. The maximizing set may depend on $t$, which suffices for universal containment. It does not justify summing these maxima to compute joint exposure.

**Theorem 8 (optimal selective renewal).** Let $P(z)$ sum the $z$ cheapest distinct lane prices. The minimum total price is the minimum over partitions into consecutive nonempty segments $[j,t]$ with $C(j,t)<k$. The segment starting at zero is free. Every other segment costs

$$
P\big(n-k+1+C(j,t)\big).
$$

No such partition means no safe plan. For a minimizing partition, renew exactly those cheapest lanes at the start of each paid segment.

**Proof.** A safe final time $t$ has $m_t\le k-1$. By Lemma 8a, some $j\le t$ has $C(j,t)<k$ and at least $n-k+1+C(j,t)$ distinct lanes installed in $[j,t]$. For $j>0$ these are all paid renewals, so their total cost is at least the segment charge. Recurse on the safe prefix ending at $j-1$ until the free initial segment. These disjoint segments cannot charge the same renewal twice. This supplies a lower bound for every safe plan.

Conversely, in each paid segment renew the specified cheapest lanes immediately at $j$. At any time in the segment, at most $k-1-C(j,t)$ old lanes remain and the renewed lanes together have had at most $C(j,t)$ mobile opportunities. The sum is at most $k-1$. The free initial segment is safe by its load bound. The plan attains the partition price. ∎

After sorting prices, minimize prefix cost by trying every final segment, adding its charge to the optimum for the preceding prefix. This takes $O(N^2+n\log n)$ arithmetic comparisons and additions with prefix sums and backpointers. The small executable also copies explicit witness tuples, so its total copying cost may be higher. No enumeration of lane subsets is needed by the optimizer.

**Corollary.** For unit prices and one mobile acquisition at every step put $r=k-1$. If $r=0$ safety is impossible. Otherwise define $L=(N-r)_+$. Minimum paid lane replacements are exactly

$$
L+(n-r)\left\lceil L/r\right\rceil .
$$

Indeed the initial segment covers at most $r$ steps. Every paid segment of length $u\le r$ costs $n-r+u$. Taking a longest initial segment and as few paid segments as possible attains both lower bounds. A truncated final segment can save renewals even at equal prices.

**Matched cost separation.** For six unit-load decisions, $n=5,q=4,b=1$ and prices $(1,1,1,1,100)$, one honest lane can be offline in the separate service test. Global renewal must occur at least twice, optimally at 2 and 4, for cost 208. Selectively replacing the four cheap lanes at times 2, 3, 4 and 5 costs 16. At most one unrenewed lane plus one fresh mobile capture plus one permanent lane can authorize from time 2 onward. Theorem 8 gives optimality. Raising the expensive price makes the ratio unbounded with the same mobile, persistent and quorum parameters.

This example says nothing about safe neglect of a real device. A common administrator, mobile capture of a provisioning authority, delayed activation, scarce replacement capacity, simultaneous downtime, hostile changes in prices or a policy allowing an old approval to survive requires a new model. The proof needs free choice of any $b$ permanent lanes, or a separate demonstration that its worst counts are attainable. For a restricted fixed incidence map the same upper count can be conservative.
