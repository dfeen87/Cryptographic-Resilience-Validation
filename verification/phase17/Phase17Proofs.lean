import Std

namespace Phase17

-- =========================================================================
-- 1. Two-Strand Authorization, Settlement Correspondence & Separations
-- =========================================================================

structure Intent where
  txidTag : Nat
  context : Nat
  deriving DecidableEq

structure WitnessPair (SigA SigB : Type) where
  sigA : SigA
  sigB : SigB

/-- Institutional authorization predicate V1 at logical time t and state s. -/
def V1 {InstState : Type}
    (L_A : Intent → InstState → Prop)
    (W_B : Intent → Nat → InstState → Prop)
    (C_AB : Intent → Nat → InstState → Prop)
    (F : Intent → Nat → InstState → Prop)
    (R : Intent → Nat → InstState → Prop)
    (x : Intent) (t : Nat) (s : InstState) : Prop :=
  L_A x s ∧ W_B x t s ∧ C_AB x t s ∧ F x t s ∧ ¬ R x t s

/-- Positive soundness result for Initiation-Time Correspondence:
    If V2 enforces unavoidable conjunctive verification of canonical intent
    over both strands, and neither strand's witness can be forged within budget b
    without an earlier honest Type-1 authorization, then V2 acceptance implies
    prior V1 authorization. -/
theorem complementary_initiation_soundness
    {History Tx InstState ChainState SigA SigB : Type}
    (canon : Tx → ChainState → Intent)
    (V1Pred : Intent → Nat → InstState → Prop)
    (instStateAt : History → Nat → InstState)
    (chainStateAt : History → Nat → ChainState)
    (accept2 : History → Nat → Tx → Prop)
    (verifyA : Intent → SigA → Prop)
    (verifyB : Intent → SigB → Prop)
    (unavoidableConj : ∀ h t_s T, accept2 h t_s T →
      ∃ w : WitnessPair SigA SigB,
        verifyA (canon T (chainStateAt h t_s)) w.sigA ∧
        verifyB (canon T (chainStateAt h t_s)) w.sigB)
    (pqUnforgeable : ∀ h t_s x wA wB,
      verifyA x wA → verifyB x wB →
      ∃ t_a, t_a ≤ t_s ∧ V1Pred x t_a (instStateAt h t_a)) :
    ∀ h t_s T, accept2 h t_s T →
      ∃ t_a, t_a ≤ t_s ∧ V1Pred (canon T (chainStateAt h t_s)) t_a (instStateAt h t_a) := by
  intro h t_s T hacc
  obtain ⟨w, hA, hB⟩ := unavoidableConj h t_s T hacc
  exact pqUnforgeable h t_s (canon T (chainStateAt h t_s)) w.sigA w.sigB hA hB

/-- Classical-route bypass theorem: if V2 permits any classical-only route that
    requires only granted broken capabilities Q, V2 acceptance occurs even when
    V1 is identically false, refuting settlement correspondence. -/
theorem classical_route_bypass_refutes_correspondence
    {History Tx Route Cap : Type}
    (known : History → Cap → Prop)
    (req : Route → Cap → Prop)
    (classicalRoute : Route)
    (brokenQ : ∀ h c, req classicalRoute c → known h c)
    (acceptRoute : History → Tx → Route → Prop)
    (routeSound : ∀ h T r, (∀ c, req r c → known h c) → acceptRoute h T r)
    (V1Auth : History → Tx → Prop)
    (noAuth : ∀ h T, ¬ V1Auth h T) :
    ∀ h T, (∃ r, acceptRoute h T r) ∧ ¬ V1Auth h T := by
  intro h T
  exact ⟨⟨classicalRoute, routeSound h T classicalRoute (brokenQ h)⟩, noAuth h T⟩

/-- Unilateral-strand decoupling theorem: if V2 checks only Strand B (omitting
    Strand A), a compromised/rogue Strand B yields V2 acceptance while L_A is false. -/
theorem unilateral_strand_decoupling_refutation
    {Tx : Type}
    (verifyBOnly : Tx → Prop)
    (L_A : Tx → Prop)
    (rogueTx : Tx)
    (hB : verifyBOnly rogueTx)
    (hNotA : ¬ L_A rogueTx) :
    ∃ T, verifyBOnly T ∧ ¬ L_A T :=
  ⟨rogueTx, hB, hNotA⟩

/-- Symmetric non-unilateralism: under conjunctive domain-separated witness
    checking with distinct unforgeable strand sets, neither Strand A compromise
    alone nor Strand B compromise alone can produce an accepted witness pair. -/
theorem symmetric_non_unilateralism
    {Tx SigA SigB : Type}
    (verifyA : Tx → SigA → Prop)
    (verifyB : Tx → SigB → Prop)
    (forgedFromA : Tx → SigA → Prop)
    (forgedFromB : Tx → SigB → Prop)
    (unforgeableB_by_A : ∀ T wB, verifyB T wB → ¬ forgedFromB T wB → False)
    (unforgeableA_by_B : ∀ T wA, verifyA T wA → ¬ forgedFromA T wA → False) :
    ((∀ T wB, ¬ forgedFromB T wB) → ∀ T wA wB, ¬ (verifyA T wA ∧ verifyB T wB)) ∧
    ((∀ T wA, ¬ forgedFromA T wA) → ∀ T wA wB, ¬ (verifyA T wA ∧ verifyB T wB)) := by
  constructor
  · intro onlyA_compromised T wA wB ⟨_, hB⟩
    exact unforgeableB_by_A T wB hB (onlyA_compromised T wB)
  · intro onlyB_compromised T wA wB ⟨hA, _⟩
    exact unforgeableA_by_B T wA hA (onlyB_compromised T wA)

/-- Non-injective canonicalization allows transaction substitution: if two
    distinct transactions T1 != T2 project to the same signed intent, authorizing
    T1 permits V2 acceptance of unauthorized T2. -/
theorem canonical_intent_ambiguity_refutation
    {Tx Proj : Type}
    (proj : Tx → Proj)
    (authorizedProj : Proj → Prop)
    (authorizedTx : Tx → Prop)
    (T1 T2 : Tx)
    (hEq : proj T1 = proj T2)
    (hAuth1 : authorizedProj (proj T1))
    (hUnauth2 : ¬ authorizedTx T2) :
    ∃ T, authorizedProj (proj T) ∧ ¬ authorizedTx T := by
  refine ⟨T2, ?_, hUnauth2⟩
  rw [← hEq]
  exact hAuth1

/-- Separation between Initiation-Time Correspondence and Settlement-Time
    Correspondence under stateless V2: an unrevoked transaction authorized at
    t_a < t_s remains accepted at t_s even after institutional revocation at t_s. -/
theorem stateless_post_revocation_separation :
    ∃ (accept2 : Nat → Nat → Prop) (V1_at : Nat → Nat → Prop),
      (∀ t_s sig_t, accept2 t_s sig_t → ∃ t_a, t_a ≤ t_s ∧ V1_at t_a sig_t) ∧
      (∃ t_s sig_t, accept2 t_s sig_t ∧ ¬ V1_at t_s sig_t) := by
  let accept2 : Nat → Nat → Prop := fun t_s sig_t => sig_t ≤ t_s ∧ sig_t = 0
  let V1_at : Nat → Nat → Prop := fun t _ => t = 0
  refine ⟨accept2, V1_at, ?_, ?_⟩
  · intro t_s sig_t ⟨hle, heq⟩
    exact ⟨0, Nat.zero_le t_s, rfl⟩
  · refine ⟨1, 0, ⟨Nat.zero_le 1, rfl⟩, ?_⟩
    omega

/-- Bounded-delay vault with clawback restores Settlement-Time non-revocation:
    if V2_vault requires trigger time t_trig, delay Δ ≤ t_s - t_trig, and no
    clawback by t_s, and every revocation by t_s sweeps before t_trig + Δ,
    then settlement acceptance implies not revoked at t_s. -/
theorem vault_clawback_restores_settlement_correspondence
    (t_trig delta t_s : Nat)
    (delayElapsed : t_trig + delta ≤ t_s)
    (noClawbackBefore : ∀ t_c, t_c ≤ t_s → ¬ (t_c < t_trig + delta))
    (revokedAtSettle : Bool)
    (clawbackDone : revokedAtSettle = true → ∃ t_c, t_c < t_trig + delta) :
    revokedAtSettle = false := by
  cases h : revokedAtSettle
  · rfl
  · obtain ⟨t_c, hlt⟩ := clawbackDone h
    have hle : t_c ≤ t_s := Nat.le_trans (Nat.le_of_lt hlt) delayElapsed
    exact absurd hlt (noClawbackBefore t_c hle)

-- =========================================================================
-- 2. Root Independence, Transitive Closure & Cut Superadditivity / Collapse
-- =========================================================================

/-- Nominal root disjointness R_A ∩ R_B = ∅ is insufficient under transitive
    closure: a shared infrastructure root r in cl(R_A) ∩ cl(R_B) collapses the
    conjunctive cut to 1. -/
theorem nominal_disjointness_insufficient_on_closure :
    ∃ (R_A R_B : Nat → Prop) (dep : Nat → Nat → Prop),
      (∀ x, ¬ (R_A x ∧ R_B x)) ∧
      (∃ r, (∃ a, R_A a ∧ dep a r) ∧ (∃ b, R_B b ∧ dep b r)) := by
  let R_A : Nat → Prop := fun x => x = 1
  let R_B : Nat → Prop := fun x => x = 2
  let dep : Nat → Nat → Prop := fun src dst => (src = 1 ∧ dst = 99) ∨ (src = 2 ∧ dst = 99)
  refine ⟨R_A, R_B, dep, ?_, 99, ⟨1, rfl, Or.inl ⟨rfl, rfl⟩⟩, ⟨2, rfl, Or.inr ⟨rfl, rfl⟩⟩⟩
  intro x ⟨h1, h2⟩
  have hx1 : x = 1 := h1
  have hx2 : x = 2 := h2
  omega

/-- Partition additivity of hitting costs on disjoint dependency closures:
    if hitting A requires at least k_A elements from partition A (elements < split)
    and hitting B requires at least k_B elements from partition B (elements ≥ split),
    then any set hitting both A and B has size at least k_A + k_B. -/
theorem filter_partition_eq (S : List Nat) (split : Nat) :
    (S.filter (fun x => decide (x < split))).length +
    (S.filter (fun x => decide (split ≤ x))).length = S.length := by
  induction S with
  | nil => simp
  | cons x xs ih =>
    simp only [List.filter_cons]
    by_cases h : x < split
    · have hnot : ¬ (split ≤ x) := by omega
      simp [h, hnot, ih]
      omega
    · have hle : split ≤ x := by omega
      simp [h, hle, ih]
      omega

theorem disjoint_closure_additive_cut (S : List Nat) (split kA kB : Nat)
    (hitA : (S.filter (fun x => decide (x < split))).length ≥ kA)
    (hitB : (S.filter (fun x => decide (split ≤ x))).length ≥ kB) :
    S.length ≥ kA + kB := by
  have hpart := filter_partition_eq S split
  omega

-- =========================================================================
-- 3. Threshold Authorization Feasibility Across Operational Regimes
-- =========================================================================

/-- Nominal benign-outage quorum feasibility: g + P < q ≤ n - f. -/
theorem quorum_nominal_feasibility_iff (n g P f : Nat) :
    (∃ q : Nat, g + P < q ∧ q + f ≤ n) ↔ g + P + f < n := by
  constructor
  · rintro ⟨q, h1, h2⟩; omega
  · intro h; exact ⟨g + P + 1, by omega, by omega⟩

/-- Byzantine withholding feasibility: when g + P compromised lanes also
    withhold signatures alongside f_benign outages, safety (g + P < q) and
    liveness (q ≤ n - (g + P) - f_benign) hold iff 2*(g + P) + f_benign < n. -/
theorem quorum_withholding_feasibility_iff (n g P f_benign : Nat) :
    (∃ q : Nat, g + P < q ∧ q + (g + P) + f_benign ≤ n) ↔
      2 * (g + P) + f_benign < n := by
  constructor
  · rintro ⟨q, h1, h2⟩; omega
  · intro h; exact ⟨g + P + 1, by omega, by omega⟩

/-- Concrete counterexample showing g + P < q ≤ n - f passes nominal check
    while failing liveness under adversarial withholding (n=5, g=1, P=1, f=1, q=3). -/
theorem quorum_withholding_counterexample :
    let n := 5; let g := 1; let P := 1; let f := 1; let q := 3
    (g + P < q ∧ q + f ≤ n) ∧ ¬ (q + (g + P) + f ≤ n) := by
  omega

/-- Benign honest-intersection feasibility: safety (g + P < q), benign liveness
    (q + f ≤ n), and honest quorum intersection (2*q > n + g + P) hold iff
    g + P + 2*f < n. -/
theorem quorum_honest_intersection_benign_iff (n g P f : Nat) :
    (∃ q : Nat, g + P < q ∧ q + f ≤ n ∧ n + g + P < 2 * q) ↔
      g + P + 2 * f < n := by
  constructor
  · rintro ⟨q, _, h2, h3⟩; omega
  · intro h; exact ⟨n - f, by omega, by omega, by omega⟩

/-- Byzantine honest-intersection feasibility: safety (g + P < q), Byzantine
    liveness (q + (g + P) + f_b ≤ n), and honest quorum intersection (2*q > n + g + P)
    hold iff 3*(g + P) + 2*f_b < n (recovering 3t + 1 when f_b = 0). -/
theorem quorum_honest_intersection_byzantine_iff (n g P f_b : Nat) :
    (∃ q : Nat, g + P < q ∧ q + (g + P) + f_b ≤ n ∧ n + g + P < 2 * q) ↔
      3 * (g + P) + 2 * f_b < n := by
  constructor
  · rintro ⟨q, _, h2, h3⟩; omega
  · intro h; exact ⟨n - (g + P) - f_b, by omega, by omega, by omega⟩

/-- Cross-epoch credential accumulation without epoch separation: if an
    adversary captures a < q lanes in epoch 1 and b < q lanes in epoch 2 with
    a + b ≥ q, unseparated cross-epoch share aggregation meets threshold q. -/
theorem cross_epoch_accumulation_split_horizon :
    ∃ (q a b : Nat), a < q ∧ b < q ∧ q ≤ a + b := by
  exact ⟨3, 2, 1, by omega, by omega, by omega⟩

/-- Epoch-separated threshold verification blocks cross-epoch accumulation:
    if every epoch e requires ≥ q shares tagged strictly with e, having < q
    shares for every single epoch e prevents reaching threshold q in any epoch. -/
theorem epoch_separation_prevents_accumulation
    (q : Nat) (sharesInEpoch : Nat → Nat)
    (hBound : ∀ e, sharesInEpoch e < q) :
    ∀ e, ¬ (q ≤ sharesInEpoch e) := by
  intro e hge
  exact Nat.not_lt_of_le hge (hBound e)

/-- Domain-separated complementary binding prevents cross-strand substitution:
    a valid witness bound to tagA cannot satisfy a verifier requiring tagB ≠ tagA
    when witness verification enforces exact tag equality. -/
theorem domain_separation_prevents_cross_strand_replay
    {Tag Digest Sig : Type}
    (verifyTagged : Tag → Digest → Sig → Prop)
    (witnessTag : Sig → Tag)
    (tagSound : ∀ t d s, verifyTagged t d s → witnessTag s = t)
    (tagA tagB : Tag) (hNe : tagA ≠ tagB) (d : Digest) (s : Sig)
    (hIsA : witnessTag s = tagA) :
    ¬ verifyTagged tagB d s := by
  intro hB
  exact hNe (hIsA.symm.trans (tagSound tagB d s hB))

-- =========================================================================
-- 4. Asset Conservation & Accounting-Authorization Orthogonality
-- =========================================================================

/-- Single-step branch-local asset conservation invariant:
    Y_t + Z_t + e_t = Y_0 + G_t is preserved under any transition with
    vin + dg = vout_live + dz + de and vin ≤ Y_t. -/
theorem branch_conservation_step
    (Y0 Y_t Z_t e_t G_t vin dg vout_live dz de : Nat)
    (hInv : Y_t + Z_t + e_t = Y0 + G_t)
    (hVin : vin ≤ Y_t)
    (hTx : vin + dg = vout_live + dz + de) :
    (Y_t - vin + vout_live) + (Z_t + dz) + (e_t + de) = Y0 + (G_t + dg) := by
  omega

/-- Reorg replay vs sibling-sum defect: branch b alone preserves conservation,
    whereas retaining a sibling exit dz_a > 0 overstates cumulative exits by dz_a. -/
theorem reorg_sibling_sum_overstatement
    (Y0 Y_b Z_b e_b G_b dz_a : Nat)
    (hBranchB : Y_b + Z_b + e_b = Y0 + G_b)
    (hPosA : 0 < dz_a) :
    Y_b + (Z_b + dz_a) + e_b > Y0 + G_b := by
  omega

/-- Accounting-authorization orthogonality: asset conservation holds identically
    even for an unauthorized transaction (Authorized = false). -/
theorem conservation_without_authorization :
    ∃ (Y0 G_t Y_t Z_t e_t : Nat) (authorized : Bool),
      Y_t + Z_t + e_t = Y0 + G_t ∧ authorized = false := by
  exact ⟨100, 0, 0, 99, 1, false, by omega, rfl⟩

-- =========================================================================
-- 5. Residual Containment Boundary & Vacuous Empty-History Trap
-- =========================================================================

/-- Under nonempty admissible history set (rhoEmpty ≤ b), universal singleton
    containment holds iff every probe j has cut strictly exceeding b. -/
theorem residual_containment_iff {Probe : Type}
    (rho : Probe → Nat) (b : Nat)
    (enabled : Probe → Nat → Prop)
    (spec : ∀ j budget, enabled j budget ↔ rho j ≤ budget) :
    (∀ j, ¬ enabled j b) ↔ (∀ j, b < rho j) := by
  constructor
  · intro h j
    have hnot : ¬ (rho j ≤ b) := fun le => h j ((spec j b).mpr le)
    omega
  · intro h j hena
    have hle : rho j ≤ b := (spec j b).mp hena
    exact Nat.not_lt_of_le hle (h j)

/-- Vacuous empty-history trap: if observation consistency fails (b < rhoEmpty),
    quantifying over admissible histories H_b = {h | rhoEmpty ≤ b} proves every
    claim vacuously even when an unauthorized spend route has zero cost. -/
theorem vacuous_empty_history_trap (rhoEmpty b : Nat) (hInconsistent : b < rhoEmpty) :
    ∀ (badSpend : Prop), (rhoEmpty ≤ b → badSpend → False) := by
  intro _ hAdm _
  omega

-- =========================================================================
-- 6. Freshness, Same-Block Concurrency & Lexicographic Watermark
-- =========================================================================

/-- Strict external watermark monotonicity (w_{t+1} > w_t) deadlocks two
    concurrent transactions within the same external block height. -/
theorem strict_same_block_watermark_deadlock (w1 w2 : Nat)
    (sameBlock : w1 = w2) : ¬ (w1 < w2) := by
  omega

/-- Composite lexicographic watermark (w_ext, nu) strictly advances both
    within a block (via sequence nu1 < nu2) and across blocks (w_ext1 < w_ext2),
    while strictly rejecting replay (w_ext1 = w_ext2 ∧ nu1 = nu2). -/
def LexLt (p1 p2 : Nat × Nat) : Prop :=
  p1.1 < p2.1 ∨ (p1.1 = p2.1 ∧ p1.2 < p2.2)

theorem lexicographic_watermark_allows_concurrency (w nu1 nu2 : Nat)
    (hSeq : nu1 < nu2) : LexLt (w, nu1) (w, nu2) := by
  exact Or.inr ⟨rfl, hSeq⟩

theorem lexicographic_watermark_rejects_replay (p : Nat × Nat) :
    ¬ LexLt p p := by
  rintro (hlt | ⟨_, hlt⟩) <;> omega

theorem lexicographic_watermark_strict_transitive (p1 p2 p3 : Nat × Nat)
    (h12 : LexLt p1 p2) (h23 : LexLt p2 p3) : LexLt p1 p3 := by
  rcases h12 with h12_1 | ⟨e12, h12_2⟩
  · rcases h23 with h23_1 | ⟨e23, _⟩
    · exact Or.inl (Nat.lt_trans h12_1 h23_1)
    · exact Or.inl (by omega)
  · rcases h23 with h23_1 | ⟨e23, h23_2⟩
    · exact Or.inl (by omega)
    · exact Or.inr ⟨by omega, Nat.lt_trans h12_2 h23_2⟩

end Phase17
