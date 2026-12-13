# When does counting missing authorizations overstate security?

**Don Michael Feeney Jr. · Phase 11 · Exploratory analysis**

[History model](MATHEMATICS.md) · [Rank and matching solver](information.py) · [Independent decision tree](test_information.py) · [Sharpness test](dual.py) · [Results](DUAL.json) · [Prior work](RELATED_WORK.md)

A token cut counts powers needed for certain success in a symbolic model. A guessing probability needs an observation law. Here is one experiment in which the two quantities can be related exactly. It also gives a sharp audit of how much correlation can change the answer.

## 1. A single terminal attempt

Fix one world and one admissible persistent set $B$. Contract the granted and persistently supplied tokens. Include their disclosed information in the adversary's observations. Let $E$ be **all** remaining tokens, including those outside the target route. Require one final classical submission naming one accepted route and giving all requested answers. All deadlines coincide at the last time. There are no earlier verdicts, secret-dependent windows, superposition queries, additional side information, unmodeled correlated observations or opportunities to submit a list. The verifier is trusted to compare privately. An unsatisfied non-guessable prerequisite rules out its route.

Write $M$ for the transversal matroid whose independent sets are token sets matchable to eligible mobile slots. Its rank $m(S)$ is the largest number matchable in $S$. First let each token be one independent uniform bit, with a capture revealing it exactly. The minimum missing bits for route $S$ are

$$
d_0(S)=|S|-m(S)=\max_{U\subseteq S} (|U|-C(U)).
$$

Every subset has at most $C(U)$ accessible slots. Conversely add as many universal slots as the displayed maximum. Hall now holds, so deleting these extra slots from a covering matching leaves at most that many unmatched tokens. This is the classical König–Ore deficiency formula.

The optimal success probability is $2^{-d_0(S)}$. Any observed values leave every unobserved bit uniform and independent. Matching as many as possible attains equality. Independent uniform strings of length $\ell$ per token multiply the exponent by $\ell$. Minimizing the exponent over feasible $B$ of cost at most $b$ and route alternatives gives zero exactly when the terminal probe in [Theorem 1](MATHEMATICS.md) costs at most $b$. The empty route succeeds with certainty. No route means probability zero. No admissible $B$ leaves the question undefined.

## 2. Linear correlations and adaptive observation

Let $Z$ be uniform on a finite binary vector space. Each token is a named parity $a_i Z$. Rows $P$ of public and prior observations include the grants already contracted. All coefficient vectors are public. Write $R$ for the linear matroid of the remaining rows modulo the span of $P$, with rank

$$
r(U)=\operatorname{rank}\begin{bmatrix}P\\ A_U\end{bmatrix}-\operatorname{rank}(P).
$$

A row can be zero, repeated or dependent on several others.

**Theorem 6.** The optimal success probability, allowing adaptive mobile choices, is $2^{-d_R(S)}$ where

$$
d_R(S)=\min_{I\text{ independent in } M} [r(S\cup I)-r(I)] .
$$

For a family of routes minimize also over the declared route. For the strongest admissible persistent set minimize again over $B$, recomputing the contraction and the available rows each time.

**Proof.** Fix private random coins of a strategy. At a reachable observation leaf, every source vector yielding those observations follows the same choices by induction. The leaf is exactly the corresponding affine fiber. Its uniform distribution projects to a uniform affine space of answers of dimension $r(S\cup I)-r(I)$, since the image of the observation kernel under the answer map has this dimension. Thus even selecting a route at the leaf cannot exceed the best displayed success probability. Randomizing cannot improve the bound. Choose a minimizing feasible set and route in advance, realize it by matching and submit one consistent solution. Every leaf then attains the bound. ∎

For instance, let $a,b$ be independent bits. Suppose the public data contain $a\oplus b$ and a mobile opportunity discloses $c=a$. Neither $a$ nor $b$ has its own slot. The syntactic residual exponent for $\{a,b\}$ is 2. The true exponent is zero. A test confined to tokens on the declared route misses this failure.

## 3. A sharp uniform correction

Fix $B$ and the public rows as above. For $U\subseteq E$, let $h(U)$ be the largest size of a subset of $U$ independent in **both** $M$ and $R$. Equivalently it is the largest linear rank of a matchable subset, by taking a basis within that subset. Define the simultaneous deletion number

$$
\Delta=\max\{|D|:D\subseteq E,\ m(E\setminus D)=m(E),\ r(E\setminus D)=r(E)\}.
$$

**Theorem 7.** Over all possible terminal requests, the largest overstatement of the guessing exponent by the independent-token model is exactly

$$
0\le d_0(S)-d_R(S)\le
\underbrace{|E|-m(E)-r(E)+h(E)}_{\displaystyle\Delta}
=d_0(E)-d_R(E).
$$

In particular the full request attains the maximum. The corresponding worst ratio of true success probability to the independent estimate is $2^\Delta$. The underlying rank identities are classical. The application here is to the uniform error of an authorization estimate under both timed capture and information constraints.

**Proof.**

1. Match a maximum subset of $S$. Every remaining row can raise rank by at most one, so $d_R(S)\le d_0(S)$.
2. For any allowed capture set $I$, put $U=S\cup I$. Adding elements cannot decrease nullity $|S|-m(S)$, and $r(I)\le h(U)$. Hence
   $$
   d_0(S)-[r(U)-r(I)]\le |U|-m(U)-r(U)+h(U).
   $$
3. The right side is nondecreasing on adding one element. If at most one rank rises, the cardinality increase suffices and $h$ cannot decrease. If both ranks rise, the new element extends every independent subset of the old set in each matroid. In particular it extends a common maximizer, raising $h$ by at least one. Iterate to $E$ and take the best $I$. For $S=E$, minimizing the residual rank gives $r(E)-h(E)$, proving equality.
4. A deletion preserves both ranks exactly when its complement contains a basis of each matroid. The minimum size of a union of such bases is $m(E)+r(E)-h(E)$. Indeed their intersection is common independent, and a maximum common independent set can be extended separately to two bases. Their intersection cannot be larger than the starting set. Taking the complement proves the claimed formula for $\Delta$. ∎

Thus $\Delta$ is also the maximum common independent size in the **dual** matroids. This yields a simple necessary and sufficient zero-error test. Each token must be indispensable to at least one full rank (a coloop of $M$ or $R$). If a token is dispensable to both, deleting it witnesses positive error. Conversely any nonempty simultaneous deletion contains such a token. Correlation alone need not affect the answer. Two identical bits both freely capturable give zero gap because all requests are already certain.

The maximum can be much larger than local tests suggest. With no slots, take $n-1$ independent bits and let the last be their parity, $n\ge2$. Every proper subset has exactly the independent exponent, while the full demand loses one bit. Disjoint copies multiply the probability ratio. With all $n$ tokens identical and no slots the gap is $n-1$.

**Scope.** For a fixed collection of route alternatives, taking minima preserves the bound. Across feasible persistent sets the maximum of their individual corrections is an upper bound if the same options are used in both models. Joint attainment after these extra minimizations is not asserted. A full mathematical request may be absent from an actual authorization policy. The proof uses a common terminal deadline, unit-sized binary rows and the stated linear observation law. Nonlinear leakage, quantum side information, adaptive verification feedback, hidden challenges, real signature security and secret provisioning lie outside it. No bit count here measures the computational strength of ML-DSA or SLH-DSA.

**Checks.** [The direct oracle](test_information.py) partitions actual source vectors by the next observations, chooses the best action separately at each prefix, and counts the largest consistent answer class at the terminal node. It uses neither rank nor matching. [The audit](dual.py) independently maximizes feasible deletions by testing both ranks. On all 64 three-token/two-slot graphs crossed with all 64 binary three-row/two-column matrices, the maximum error over eight demands equaled both the deletion number and the full-request error. [The Lean lemma](../../verification/phase11/Containment.lean) checks the increment argument in steps 2–3 given the stated inequalities. The matroid representation, probability argument, extreme request and basis duality are paper proofs.
