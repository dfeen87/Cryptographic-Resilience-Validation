/-
  Phase 15B — Final Mathematical Strengthening Formal Proofs (Lean 4.19.0)
  Clean-room formalization using only `import Std` and standard core axioms.
-/
import Std

namespace Phase15B

-- =========================================================================
-- 1. Greedy Renewal Dominance: Concrete List Nat, Cap Losslessness & Scope
-- =========================================================================

def sufCount (ages : List Nat) (j : Nat) : Nat :=
  (ages.filter (fun age => decide (j ≤ age))).length

theorem sufCount_le_length (ages : List Nat) (j : Nat) :
    sufCount ages j ≤ ages.length :=
  List.length_filter_le _ _

theorem sufCount_antitone (ages : List Nat) {j1 j2 : Nat} (hle : j1 ≤ j2) :
    sufCount ages j2 ≤ sufCount ages j1 := by
  induction ages with
  | nil => simp [sufCount]
  | cons a as ih =>
    simp only [sufCount, List.filter]
    by_cases h2 : j2 ≤ a
    · have h1 : j1 ≤ a := Nat.le_trans hle h2
      simp only [decide_eq_true h2, decide_eq_true h1, List.length_cons]
      exact Nat.succ_le_succ ih
    · simp only [decide_eq_false h2]
      by_cases h1 : j1 ≤ a
      · simp only [decide_eq_true h1, List.length_cons]
        exact Nat.le_trans ih (Nat.le_succ _)
      · simp only [decide_eq_false h1]
        exact ih

/-- Non-increasing lane age invariant (oldest lane at head). -/
def IsDesc : List Nat → Prop
  | []      => True
  | x :: xs => (∀ y ∈ xs, y ≤ x) ∧ IsDesc xs

theorem sufCount_zero_of_lt {ages : List Nat} {j : Nat}
    (hdesc : IsDesc ages) (hlt : ∀ x ∈ ages, x < j) :
    sufCount ages j = 0 := by
  induction ages with
  | nil => simp [sufCount]
  | cons a as ih =>
    have ha : a < j := hlt a (List.Mem.head as)
    have hnot : ¬ (j ≤ a) := by omega
    simp only [sufCount, List.filter, decide_eq_false hnot]
    exact ih hdesc.2 (fun y hy => hlt y (List.Mem.tail a hy))

theorem sufCount_drop_eq (ages : List Nat) (w j : Nat) (hdesc : IsDesc ages) :
    sufCount (ages.drop w) j = sufCount ages j - w := by
  induction w generalizing ages with
  | zero => simp
  | succ w ih =>
    cases ages with
    | nil => simp [sufCount]
    | cons a as =>
      rw [List.drop_succ_cons]
      have hsub := ih as hdesc.2
      by_cases hja : j ≤ a
      · have hfilt : sufCount (a :: as) j = 1 + sufCount as j := by
          simp [sufCount, List.filter, decide_eq_true hja, Nat.add_comm]
        rw [hfilt, hsub]
        omega
      · have hzero : sufCount (a :: as) j = 0 := by
          apply sufCount_zero_of_lt hdesc
          intro x hx
          rcases List.mem_cons.mp hx with rfl | htail
          · omega
          · have hle := hdesc.1 x htail
            omega
        have hzero_as : sufCount as j = 0 := by
          apply sufCount_zero_of_lt hdesc.2
          intro x hx
          have hle := hdesc.1 x hx
          omega
        rw [hsub, hzero_as, hzero]
        simp

def stepAges (ages : List Nat) (w : Nat) : List Nat :=
  (ages.drop w).map (· + 1) ++ List.replicate w 1

theorem stepAges_length (ages : List Nat) (w : Nat) (hw : w ≤ ages.length) :
    (stepAges ages w).length = ages.length := by
  simp [stepAges, List.length_append, List.length_map, List.length_drop, List.length_replicate]
  omega

theorem stepAges_ge_one (ages : List Nat) (w : Nat) :
    ∀ y ∈ stepAges ages w, 1 ≤ y := by
  intro y hy
  rcases List.mem_append.mp hy with h1 | h2
  · rcases List.mem_map.mp h1 with ⟨x, _, rfl⟩
    omega
  · rw [(List.mem_replicate.mp h2).2]
    omega

theorem stepAges_isDesc (ages : List Nat) (w : Nat) (hdesc : IsDesc ages) :
    IsDesc (stepAges ages w) := by
  have isDesc_drop : ∀ k (xs : List Nat), IsDesc xs → IsDesc (xs.drop k) := by
    intro k
    induction k with
    | zero => intro xs h; simpa using h
    | succ k ihk =>
      intro xs h
      cases xs with
      | nil => simp [IsDesc]
      | cons a as => exact ihk as h.2
  have isDesc_map_succ : ∀ xs : List Nat, IsDesc xs → IsDesc (xs.map (· + 1)) := by
    intro xs h
    induction xs with
    | nil => simp [IsDesc]
    | cons a as iha =>
      refine ⟨?_, iha h.2⟩
      intro y hy
      rcases List.mem_map.mp hy with ⟨z, hz, rfl⟩
      exact Nat.succ_le_succ (h.1 z hz)
  have isDesc_append_ones : ∀ xs : List Nat, IsDesc xs → (∀ y ∈ xs, 1 ≤ y) →
      ∀ m, IsDesc (xs ++ List.replicate m 1) := by
    intro xs hxs hge1 m
    induction xs with
    | nil =>
      simp only [List.nil_append]
      induction m with
      | zero => simp [IsDesc]
      | succ k ihk =>
        simp only [List.replicate_succ, IsDesc]
        refine ⟨?_, ihk⟩
        intro y hy
        rw [(List.mem_replicate.mp hy).2]
        omega
    | cons a as iha =>
      simp only [List.cons_append, IsDesc]
      refine ⟨?_, iha hxs.2 (fun y hy => hge1 y (List.Mem.tail a hy))⟩
      intro y hy
      rcases List.mem_append.mp hy with hy1 | hy2
      · exact hxs.1 y hy1
      · have h1 := (List.mem_replicate.mp hy2).2
        have ha1 := hge1 a (List.Mem.head as)
        omega
  apply isDesc_append_ones ((ages.drop w).map (· + 1))
  · exact isDesc_map_succ (ages.drop w) (isDesc_drop w ages hdesc)
  · intro y hy
    rcases List.mem_map.mp hy with ⟨x, _, rfl⟩
    omega

theorem sufCount_append (xs ys : List Nat) (j : Nat) :
    sufCount (xs ++ ys) j = sufCount xs j + sufCount ys j := by
  simp [sufCount, List.filter_append, List.length_append]

theorem sufCount_map_succ (xs : List Nat) (j : Nat) :
    sufCount (xs.map (· + 1)) (j + 1) = sufCount xs j := by
  induction xs with
  | nil => simp [sufCount]
  | cons a as ih =>
    simp only [sufCount, List.map_cons, List.filter]
    by_cases hja : j ≤ a
    · have hj1 : j + 1 ≤ a + 1 := by omega
      simp only [decide_eq_true hj1, decide_eq_true hja, List.length_cons]
      have := ih
      simp only [sufCount] at this
      omega
    · have hj1 : ¬ (j + 1 ≤ a + 1) := by omega
      simp only [decide_eq_false hj1, decide_eq_false hja]
      exact ih

theorem sufCount_stepAges_succ (ages : List Nat) (w j : Nat) (hdesc : IsDesc ages) (hj : 1 ≤ j) :
    sufCount (stepAges ages w) (j + 1) = sufCount ages j - w := by
  rw [stepAges, sufCount_append, sufCount_map_succ (ages.drop w) j, sufCount_drop_eq ages w j hdesc]
  have hrep : sufCount (List.replicate w 1) (j + 1) = 0 := by
    apply sufCount_zero_of_lt
    · induction w with
      | zero => simp [IsDesc]
      | succ m ihm =>
        simp only [List.replicate_succ, IsDesc]
        refine ⟨?_, ihm⟩
        intro y hy
        rw [(List.mem_replicate.mp hy).2]
        omega
    · intro x hx
      rw [(List.mem_replicate.mp hx).2]
      omega
  omega

def matchLe (bound : Nat) (s : Nat → Nat) (B : Nat) : Prop :=
  bound ≤ B ∨ ∃ j, 1 ≤ j ∧ s j + (j - 1) ≤ B

def capS (K : Nat) (s : Nat → Nat) (j : Nat) : Nat :=
  if j ≤ K then s j else 0

/-- Lossless age truncation equivalence: capping suffix counts beyond `K > B`
    preserves every Hall matching threshold test `m <= B` identically. -/
theorem capS_matchLe_iff (bound K : Nat) (s : Nat → Nat) (B : Nat) (hBK : B < K) :
    matchLe bound s B ↔ matchLe bound (capS K s) B := by
  constructor
  · rintro (hb | ⟨j, hj1, hle⟩)
    · exact Or.inl hb
    · right
      have hjK : j ≤ K := by omega
      refine ⟨j, hj1, ?_⟩
      simpa [capS, hjK] using hle
  · rintro (hb | ⟨j, hj1, hle⟩)
    · exact Or.inl hb
    · right
      by_cases hjK : j ≤ K
      · refine ⟨j, hj1, ?_⟩
        simpa [capS, hjK] using hle
      · exfalso
        have hcap : capS K s j = 0 := by simp [capS, hjK]
        rw [hcap] at hle
        omega

def nextS (n : Nat) (s : Nat → Nat) (w : Nat) : Nat → Nat
  | 0     => n
  | j + 1 => if j = 0 then n else s j - w

theorem matchLe_mono_state (bound1 bound2 : Nat) (s1 s2 : Nat → Nat) (B : Nat)
    (hb : bound1 ≤ bound2) (hs : ∀ j, s1 j ≤ s2 j) :
    matchLe bound2 s2 B → matchLe bound1 s1 B := by
  rintro (h | ⟨j, hj1, hle⟩)
  · exact Or.inl (Nat.le_trans hb h)
  · exact Or.inr ⟨j, hj1, Nat.le_trans (Nat.add_le_add_right (hs j) _) hle⟩

theorem avail_downward_closed (n : Nat) (s : Nat → Nat) (S w' w : Nat)
    (hw_lt : w' ≤ w) (hw_n : w ≤ n) (hw_avail : w + 1 ≤ S)
    (hmatch : matchLe (n - w) (fun j => s j - w) (S - w)) :
    matchLe (n - w') (fun j => s j - w') (S - w') := by
  rcases hmatch with hb | ⟨j, hj1, hle⟩
  · exact Or.inl (by omega)
  · right
    refine ⟨j, hj1, ?_⟩
    dsimp only at hle ⊢
    by_cases h1 : w ≤ s j
    · omega
    · have hs_le : s j < w := Nat.lt_of_not_le h1
      have hzero : s j - w = 0 := Nat.sub_eq_zero_of_le (Nat.le_of_lt hs_le)
      rw [hzero] at hle
      omega

def legalBatch (n : Nat) (overlap : Bool) (R S : Nat) (s : Nat → Nat) (w : Nat) : Prop :=
  w ≤ n ∧ w + 1 ≤ S ∧
  matchLe (n - w) (fun j => s j - w) (S - w) ∧
  (if overlap then matchLe n s R else matchLe (n - w) (fun j => s j - w) R)

theorem legalBatch_mono_state (n : Nat) (overlap : Bool) (R S : Nat) (s1 s2 : Nat → Nat) (w : Nat)
    (hs : ∀ j, s1 j ≤ s2 j) :
    legalBatch n overlap R S s2 w → legalBatch n overlap R S s1 w := by
  rintro ⟨hwn, hwS, hav, hsaf⟩
  refine ⟨hwn, hwS, ?_, ?_⟩
  · exact matchLe_mono_state (n - w) (n - w) _ _ (S - w) (Nat.le_refl _) (fun j => Nat.sub_le_sub_right (hs j) w) hav
  · cases overlap with
    | true => exact matchLe_mono_state n n s1 s2 R (Nat.le_refl _) hs hsaf
    | false => exact matchLe_mono_state (n - w) (n - w) _ _ R (Nat.le_refl _) (fun j => Nat.sub_le_sub_right (hs j) w) hsaf

def legalBatchDec (n : Nat) (overlap : Bool) (R S : Nat) (s : Nat → Nat) (w : Nat) : Bool :=
  let mLim (b : Nat) (bound : Nat) (f : Nat → Nat) : Bool :=
    decide (bound ≤ b) || (List.range (b + 2)).any (fun j => decide (1 ≤ j) && decide (f j + (j - 1) ≤ b))
  decide (w ≤ n) && decide (w + 1 ≤ S) &&
  mLim (S - w) (n - w) (fun j => s j - w) &&
  (if overlap then mLim R n s else mLim R (n - w) (fun j => s j - w))

theorem mLim_eq_true_iff (b bound : Nat) (f : Nat → Nat) :
    (decide (bound ≤ b) || (List.range (b + 2)).any (fun j => decide (1 ≤ j) && decide (f j + (j - 1) ≤ b))) = true ↔
    matchLe bound f b := by
  simp only [Bool.or_eq_true, decide_eq_true_eq, List.any_eq_true, List.mem_range, Bool.and_eq_true]
  constructor
  · rintro (hb | ⟨j, _, hj1, hle⟩)
    · exact Or.inl hb
    · exact Or.inr ⟨j, hj1, hle⟩
  · rintro (hb | ⟨j, hj1, hle⟩)
    · exact Or.inl hb
    · right
      exact ⟨j, by omega, hj1, hle⟩

theorem legalBatchDec_eq_true_iff (n : Nat) (overlap : Bool) (R S : Nat) (s : Nat → Nat) (w : Nat) :
    legalBatchDec n overlap R S s w = true ↔ legalBatch n overlap R S s w := by
  simp only [legalBatchDec, legalBatch, Bool.and_eq_true, decide_eq_true_eq]
  have h1 := mLim_eq_true_iff (S - w) (n - w) (fun j => s j - w)
  have h2 := mLim_eq_true_iff R n s
  have h3 := mLim_eq_true_iff R (n - w) (fun j => s j - w)
  cases overlap
  · simp only [Bool.false_eq_true, ↓reduceIte, h1, h3]
  · simp only [↓reduceIte, h1, h2]

def isMaxLegal (n : Nat) (overlap : Bool) (R S : Nat) (s : Nat → Nat) (w_star : Nat) : Prop :=
  legalBatch n overlap R S s w_star ∧ ∀ w, legalBatch n overlap R S s w → w ≤ w_star

def maxLegalSearch (n : Nat) (overlap : Bool) (R S : Nat) (s : Nat → Nat) : Nat → Option Nat
  | 0     => if legalBatchDec n overlap R S s 0 then some 0 else none
  | m + 1 => if legalBatchDec n overlap R S s (m + 1) then some (m + 1) else maxLegalSearch n overlap R S s m

theorem maxLegalSearch_spec (n : Nat) (overlap : Bool) (R S : Nat) (s : Nat → Nat) (m : Nat) :
    (∀ w_star, maxLegalSearch n overlap R S s m = some w_star →
      w_star ≤ m ∧ legalBatch n overlap R S s w_star ∧ ∀ w, w ≤ m → legalBatch n overlap R S s w → w ≤ w_star) ∧
    (maxLegalSearch n overlap R S s m = none → ∀ w, w ≤ m → ¬ legalBatch n overlap R S s w) := by
  induction m with
  | zero =>
    simp only [maxLegalSearch]
    by_cases h0 : legalBatchDec n overlap R S s 0 = true
    · simp only [h0, ↓reduceIte]
      have hleg := (legalBatchDec_eq_true_iff n overlap R S s 0).mp h0
      refine ⟨?_, ?_⟩
      · intro ws hws
        cases hws
        exact ⟨Nat.le_refl 0, hleg, fun w hw _ => hw⟩
      · intro hnone
        cases hnone
    · have hf : legalBatchDec n overlap R S s 0 = false := Bool.eq_false_iff.mpr h0
      simp only [hf, Bool.false_eq_true, ↓reduceIte]
      refine ⟨?_, ?_⟩
      · intro ws hws
        cases hws
      · intro _ w hw hleg
        have htz : w = 0 := by omega
        subst htz
        exact h0 ((legalBatchDec_eq_true_iff n overlap R S s 0).mpr hleg)
  | succ k ih =>
    simp only [maxLegalSearch]
    by_cases hk : legalBatchDec n overlap R S s (k + 1) = true
    · simp only [hk, ↓reduceIte]
      have hleg := (legalBatchDec_eq_true_iff n overlap R S s (k + 1)).mp hk
      refine ⟨?_, fun hnone => by cases hnone⟩
      intro ws hws
      cases hws
      exact ⟨Nat.le_refl _, hleg, fun w hw _ => hw⟩
    · have hf : legalBatchDec n overlap R S s (k + 1) = false := Bool.eq_false_iff.mpr hk
      simp only [hf, Bool.false_eq_true, ↓reduceIte]
      rcases ih with ⟨ih_some, ih_none⟩
      refine ⟨?_, ?_⟩
      · intro ws hws
        rcases ih_some ws hws with ⟨hle_k, hleg_ws, hmax⟩
        refine ⟨by omega, hleg_ws, ?_⟩
        intro w hw hleg_w
        by_cases hweq : w = k + 1
        · subst hweq
          exact False.elim (hk ((legalBatchDec_eq_true_iff n overlap R S s (k + 1)).mpr hleg_w))
        · exact hmax w (by omega) hleg_w
      · intro hnone w hw hleg_w
        by_cases hweq : w = k + 1
        · subst hweq
          exact hk ((legalBatchDec_eq_true_iff n overlap R S s (k + 1)).mpr hleg_w)
        · exact ih_none hnone w (by omega) hleg_w

/-- Constructive existence of a maximal legal batch size whenever any legal batch exists. -/
theorem exists_max_legal_batch (n : Nat) (overlap : Bool) (R S : Nat) (s : Nat → Nat)
    (hex : ∃ w, legalBatch n overlap R S s w) :
    ∃ w_star, isMaxLegal n overlap R S s w_star := by
  have ⟨h_some, h_none⟩ := maxLegalSearch_spec n overlap R S s n
  cases hres : maxLegalSearch n overlap R S s n with
  | none =>
    exfalso
    rcases hex with ⟨w, hw⟩
    exact h_none hres w hw.1 hw
  | some ws =>
    rcases h_some ws hres with ⟨_, hleg, hmax⟩
    exact ⟨ws, hleg, fun w hw => hmax w hw.1 hw⟩

theorem nextS_monotone (n : Nat) (s1 s2 : Nat → Nat) (w1 w2 : Nat)
    (hs : ∀ j, s1 j ≤ s2 j) (hw : w2 ≤ w1) :
    ∀ j, nextS n s1 w1 j ≤ nextS n s2 w2 j := by
  intro j
  cases j with
  | zero => simp [nextS]
  | succ k =>
    cases k with
    | zero => simp [nextS]
    | succ m =>
      simp only [nextS, Nat.succ_ne_zero, ↓reduceIte]
      have h1 := hs (m + 1)
      omega

/-- One-step greedy dominance under time-varying capacities `(R_t, S_t)`. -/
theorem greedy_dominates_step_tv (n : Nat) (overlap : Bool) (R_t S_t : Nat)
    (sG sA : Nat → Nat) (wG wA : Nat)
    (hdom : ∀ j, sG j ≤ sA j)
    (hmax : isMaxLegal n overlap R_t S_t sG wG)
    (hA : legalBatch n overlap R_t S_t sA wA) :
    wA ≤ wG ∧ (∀ j, nextS n sG wG j ≤ nextS n sA wA j) := by
  have hA_on_G : legalBatch n overlap R_t S_t sG wA :=
    legalBatch_mono_state n overlap R_t S_t sG sA wA hdom hA
  have hw : wA ≤ wG := hmax.2 wA hA_on_G
  exact ⟨hw, nextS_monotone n sG sA wG wA hdom hw⟩

/-- Full finite-horizon greedy oldest-first dominance over time-varying capacities `(R t, S t)`
    from any shared monotone or arbitrary initial suffix state `s0`. -/
theorem greedy_dominates_horizon_tv (n : Nat) (overlap : Bool) (R S : Nat → Nat)
    (s0 : Nat → Nat) (wG wA : Nat → Nat)
    (sG sA : Nat → Nat → Nat)
    (hsG0 : sG 0 = s0) (hsA0 : sA 0 = s0)
    (hstepG : ∀ t, sG (t + 1) = nextS n (sG t) (wG t))
    (hstepA : ∀ t, sA (t + 1) = nextS n (sA t) (wA t))
    (hmaxG : ∀ t, isMaxLegal n overlap (R t) (S t) (sG t) (wG t))
    (hlegA : ∀ t, legalBatch n overlap (R t) (S t) (sA t) (wA t)) :
    ∀ t, (wA t ≤ wG t) ∧ (∀ j, sG t j ≤ sA t j) := by
  have hstate : ∀ t, ∀ j, sG t j ≤ sA t j := by
    intro t
    induction t with
    | zero =>
      rw [hsG0, hsA0]
      intro j
      exact Nat.le_refl _
    | succ k ih =>
      rw [hstepG k, hstepA k]
      exact (greedy_dominates_step_tv n overlap (R k) (S k) (sG k) (sA k) (wG k) (wA k)
        ih (hmaxG k) (hlegA k)).2
  intro t
  have hst := hstate t
  exact ⟨(greedy_dominates_step_tv n overlap (R t) (S t) (sG t) (sA t) (wG t) (wA t)
    hst (hmaxG t) (hlegA t)).1, hst⟩

theorem unit_cost_nonoptimal_d1 :
    5 + 4 + 4 > 4 + 4 + 4 ∧ 5 + 1 ≤ 6 ∧ 4 + 2 ≤ 6 := by
  decide

theorem greedy_fails_d2_witness :
    let n := 16; let q := 4; let b := 1; let a := 1
    let S := n - q - b - a
    let w0Greedy := S - 1
    (n - w0Greedy - b - a - 2 < q) ∧ (8 + 8 = n) ∧ (8 + 2 ≤ S) := by
  decide

-- =========================================================================
-- 2. Exact Two-Sided Reactive Optimality: Constructive Policies & Forcing
-- =========================================================================

theorem cstatic_ge_iff (N k target : Nat) (hk : 2 ≤ k) (hN : 1 ≤ N) :
    target ≤ (N - 1) / (k - 1) ↔ (k - 1) * target + 1 ≤ N := by
  have hpos : 0 < k - 1 := by omega
  constructor
  · intro h
    have hmul : (k - 1) * target ≤ (k - 1) * ((N - 1) / (k - 1)) :=
      Nat.mul_le_mul_left (k - 1) h
    have hdiv : (k - 1) * ((N - 1) / (k - 1)) ≤ N - 1 := by
      rw [Nat.mul_comm]
      exact Nat.div_mul_le_self (N - 1) (k - 1)
    omega
  · intro h
    have hle : target * (k - 1) ≤ N - 1 := by
      rw [Nat.mul_comm]
      omega
    exact (Nat.le_div_iff_mul_le hpos).mpr hle

def CausalPolicy := List Bool → Bool

def countTrue : List Bool → Nat
  | []      => 0
  | b :: bs => (if b then 1 else 0) + countTrue bs

def totalResets (pi : CausalPolicy) : List Bool → Nat
  | []           => 0
  | [_]          => 0
  | _ :: y :: ys => (if pi (y :: ys) then 1 else 0) + totalResets pi (y :: ys)

theorem totalResets_cons_le (pi : CausalPolicy) (b : Bool) (hist : List Bool) :
    totalResets pi hist ≤ totalResets pi (b :: hist) := by
  cases hist with
  | nil => simp [totalResets]
  | cons y ys =>
    simp only [totalResets]
    omega

theorem totalResets_cons_reset (pi : CausalPolicy) (b : Bool) (hist : List Bool)
    (hne : hist ≠ []) (hpi : pi hist = true) :
    totalResets pi hist + 1 ≤ totalResets pi (b :: hist) := by
  cases hist with
  | nil => contradiction
  | cons y ys =>
    simp only [totalResets, hpi, ↓reduceIte]
    omega

inductive Reachable (pi : CausalPolicy) (A mu phi : Nat) :
    List Bool → Nat → Nat → Nat → Nat → Prop where
  | start : Reachable pi A mu phi [] 0 0 0 0
  | step_true_fp (h : List Bool) (u a fn fp : Nat) :
      fp + 1 ≤ phi →
      Reachable pi A mu phi h u a fn fp →
      Reachable pi A mu phi (true :: h) (if h != [] && pi h then 0 else u) a fn (fp + 1)
  | step_true_real (h : List Bool) (u a fn fp : Nat) :
      a + 1 ≤ A →
      Reachable pi A mu phi h u a fn fp →
      Reachable pi A mu phi (true :: h) ((if h != [] && pi h then 0 else u) + 1) (a + 1) fn fp
  | step_false_keep (h : List Bool) (u a fn fp : Nat) :
      Reachable pi A mu phi h u a fn fp →
      Reachable pi A mu phi (false :: h) (if h != [] && pi h then 0 else u) a fn fp
  | step_false_fn (h : List Bool) (u a fn fp : Nat) :
      a + 1 ≤ A → fn + 1 ≤ mu →
      Reachable pi A mu phi h u a fn fp →
      Reachable pi A mu phi (false :: h) ((if h != [] && pi h then 0 else u) + 1) (a + 1) (fn + 1) fp

def PolicySafe (pi : CausalPolicy) (N k A mu phi : Nat) : Prop :=
  ∀ h u a fn fp, h.length ≤ N → Reachable pi A mu phi h u a fn fp → u < k

def neverResetPi : CausalPolicy := fun _ => false

theorem neverResetPi_safe_lt_k (N k A mu phi : Nat) (hAk : A < k) :
    PolicySafe neverResetPi N k A mu phi ∧
    (∀ h, totalResets neverResetPi h = 0) := by
  have hreach_bnd : ∀ h u a fn fp, Reachable neverResetPi A mu phi h u a fn fp → u ≤ a ∧ a ≤ A := by
    intro h u a fn fp hr
    induction hr with
    | start => exact ⟨Nat.le_refl 0, Nat.zero_le _⟩
    | step_true_fp h u a fn fp _ _ ih =>
      simp only [neverResetPi, Bool.and_false, Bool.false_eq_true, ↓reduceIte]
      exact ih
    | step_true_real h u a fn fp ha _ ih =>
      simp only [neverResetPi, Bool.and_false, Bool.false_eq_true, ↓reduceIte]
      omega
    | step_false_keep h u a fn fp _ ih =>
      simp only [neverResetPi, Bool.and_false, Bool.false_eq_true, ↓reduceIte]
      exact ih
    | step_false_fn h u a fn fp ha _ _ ih =>
      simp only [neverResetPi, Bool.and_false, Bool.false_eq_true, ↓reduceIte]
      omega
  have hzero : ∀ h, totalResets neverResetPi h = 0 := by
    intro h
    induction h with
    | nil => rfl
    | cons x xs ih =>
      cases xs with
      | nil => rfl
      | cons y ys => simp [totalResets, neverResetPi] at ih ⊢; exact ih
  exact ⟨fun h u a fn fp _ hr => by have := hreach_bnd h u a fn fp hr; omega, hzero⟩

theorem staticPi_step_aux (L m : Nat) (hm : 0 < m) (hL : 0 < L) :
    (L % m = 0 → ((L - 1) % m + 1 = m ∧ 1 + (L - 1) / m = L / m)) ∧
    (L % m ≠ 0 → ((L - 1) % m + 1 = L % m ∧ (L - 1) % m + 1 < m ∧ (L - 1) / m = L / m)) := by
  have hdiv : m * ((L - 1) / m) + (L - 1) % m = L - 1 := Nat.div_add_mod (L - 1) m
  have hlt : (L - 1) % m < m := Nat.mod_lt (L - 1) hm
  have hL_eq : L = m * ((L - 1) / m) + ((L - 1) % m + 1) := by omega
  by_cases heq : (L - 1) % m + 1 = m
  · have hLm : L = m * ((L - 1) / m + 1) := by rw [hL_eq, heq, Nat.mul_succ]
    have hm0 : L % m = 0 := by rw [hLm]; exact Nat.mul_mod_right m _
    have hqd : L / m = (L - 1) / m + 1 := by rw [hLm]; exact Nat.mul_div_right _ hm
    exact ⟨fun _ => ⟨heq, by omega⟩, fun hne => absurd hm0 hne⟩
  · have hlt2 : (L - 1) % m + 1 < m := by omega
    have hm_eq : L % m = (L - 1) % m + 1 := by
      conv_lhs => rw [hL_eq]
      rw [Nat.mul_add_mod]
      exact Nat.mod_eq_of_lt hlt2
    have hqd : L / m = (L - 1) / m := by
      conv_lhs => rw [hL_eq]
      rw [Nat.mul_add_div hm, Nat.div_eq_of_lt hlt2, Nat.add_zero]
    exact ⟨fun h0 => by omega, fun _ => ⟨hm_eq.symm, hlt2, hqd.symm⟩⟩

theorem staticPi_safe (N k A mu phi : Nat) (hk : 2 ≤ k) :
    PolicySafe (staticPi k) N k A mu phi := by
  have hinv : ∀ h u a fn fp, Reachable (staticPi k) A mu phi h u a fn fp →
      if h = [] then u = 0 else u ≤ (h.length - 1) % (k - 1) + 1 := by
    intro h u a fn fp hr
    have hkpos : 0 < k - 1 := by omega
    induction hr with
    | start => simp
    | step_true_fp h u a fn fp _ _ ih =>
      simp only [List.cons_ne_self, ↓reduceIte, List.length_cons]
      cases h with
      | nil => simp at ih ⊢; omega
      | cons y ys =>
        simp only [List.cons_ne_self, ↓reduceIte, List.length_cons] at ih
        have ⟨h0, hne0⟩ := staticPi_step_aux (ys.length + 1) (k - 1) hkpos (by simp)
        by_cases hdiv : (y :: ys).length % (k - 1) = 0
        · have hpi : staticPi k (y :: ys) = true := by simp [staticPi, hdiv]
          simp [hpi]
        · have hpi : staticPi k (y :: ys) = false := by simp [staticPi, hdiv]
          have hdiv' : (ys.length + 1) % (k - 1) ≠ 0 := by simpa using hdiv
          have ⟨hmod_eq, hlt2, _⟩ := hne0 hdiv'
          simp only [List.isEmpty_iff, bne_iff_ne, ne_eq, reduceCtorEq, not_false_eq_true, hpi,
            Bool.and_false, Bool.false_eq_true, ↓reduceIte]
          simp only [List.length_cons, Nat.add_sub_cancel] at ih hmod_eq hlt2 ⊢
          omega
    | step_true_real h u a fn fp _ _ ih =>
      simp only [List.cons_ne_self, ↓reduceIte, List.length_cons]
      cases h with
      | nil => simp at ih ⊢; omega
      | cons y ys =>
        simp only [List.cons_ne_self, ↓reduceIte, List.length_cons] at ih
        have ⟨_, hne0⟩ := staticPi_step_aux (ys.length + 1) (k - 1) hkpos (by simp)
        by_cases hdiv : (y :: ys).length % (k - 1) = 0
        · have hpi : staticPi k (y :: ys) = true := by simp [staticPi, hdiv]
          simp [hpi]
        · have hpi : staticPi k (y :: ys) = false := by simp [staticPi, hdiv]
          have hdiv' : (ys.length + 1) % (k - 1) ≠ 0 := by simpa using hdiv
          have ⟨hmod_eq, _, _⟩ := hne0 hdiv'
          simp only [List.isEmpty_iff, bne_iff_ne, ne_eq, reduceCtorEq, not_false_eq_true, hpi,
            Bool.and_false, Bool.false_eq_true, ↓reduceIte]
          simp only [List.length_cons, Nat.add_sub_cancel] at ih hmod_eq ⊢
          omega
    | step_false_keep h u a fn fp _ ih =>
      simp only [List.cons_ne_self, ↓reduceIte, List.length_cons]
      cases h with
      | nil => simp at ih ⊢; omega
      | cons y ys =>
        simp only [List.cons_ne_self, ↓reduceIte, List.length_cons] at ih
        have ⟨_, hne0⟩ := staticPi_step_aux (ys.length + 1) (k - 1) hkpos (by simp)
        by_cases hdiv : (y :: ys).length % (k - 1) = 0
        · have hpi : staticPi k (y :: ys) = true := by simp [staticPi, hdiv]
          simp [hpi]
        · have hpi : staticPi k (y :: ys) = false := by simp [staticPi, hdiv]
          have hdiv' : (ys.length + 1) % (k - 1) ≠ 0 := by simpa using hdiv
          have ⟨hmod_eq, _, _⟩ := hne0 hdiv'
          simp only [List.isEmpty_iff, bne_iff_ne, ne_eq, reduceCtorEq, not_false_eq_true, hpi,
            Bool.and_false, Bool.false_eq_true, ↓reduceIte]
          simp only [List.length_cons, Nat.add_sub_cancel] at ih hmod_eq ⊢
          omega
    | step_false_fn h u a fn fp _ _ _ ih =>
      simp only [List.cons_ne_self, ↓reduceIte, List.length_cons]
      cases h with
      | nil => simp at ih ⊢; omega
      | cons y ys =>
        simp only [List.cons_ne_self, ↓reduceIte, List.length_cons] at ih
        have ⟨_, hne0⟩ := staticPi_step_aux (ys.length + 1) (k - 1) hkpos (by simp)
        by_cases hdiv : (y :: ys).length % (k - 1) = 0
        · have hpi : staticPi k (y :: ys) = true := by simp [staticPi, hdiv]
          simp [hpi]
        · have hpi : staticPi k (y :: ys) = false := by simp [staticPi, hdiv]
          have hdiv' : (ys.length + 1) % (k - 1) ≠ 0 := by simpa using hdiv
          have ⟨hmod_eq, _, _⟩ := hne0 hdiv'
          simp only [List.isEmpty_iff, bne_iff_ne, ne_eq, reduceCtorEq, not_false_eq_true, hpi,
            Bool.and_false, Bool.false_eq_true, ↓reduceIte]
          simp only [List.length_cons, Nat.add_sub_cancel] at ih hmod_eq ⊢
          omega
  intro h u a fn fp _ hr
  have hkpos : 0 < k - 1 := by omega
  have hspec := hinv h u a fn fp hr
  cases h with
  | nil => simp at hspec; omega
  | cons x xs =>
    simp only [List.cons_ne_self, ↓reduceIte] at hspec
    have hmod := Nat.mod_lt ((x :: xs).length - 1) hkpos
    omega

theorem staticPi_budget (N k : Nat) (hk : 2 ≤ k) :
    ∀ h, h.length ≤ N → totalResets (staticPi k) h ≤ (N - 1) / (k - 1) := by
  have hkpos : 0 < k - 1 := by omega
  have hExact : ∀ h, totalResets (staticPi k) h = (h.length - 1) / (k - 1) := by
    intro h
    induction h with
    | nil => simp [totalResets]
    | cons x xs ih =>
      cases xs with
      | nil => simp [totalResets]
      | cons y ys =>
        simp only [totalResets, ih, List.length_cons, Nat.succ_sub_one]
        have ⟨h0, hne0⟩ := staticPi_step_aux (ys.length + 1) (k - 1) hkpos (by simp)
        by_cases hdiv : (y :: ys).length % (k - 1) = 0
        · have hpi : staticPi k (y :: ys) = true := by simp [staticPi, hdiv]
          have hdiv' : (ys.length + 1) % (k - 1) = 0 := by simpa using hdiv
          have ⟨_, hqd⟩ := h0 hdiv'
          simp only [hpi, ↓reduceIte, List.length_cons, Nat.add_sub_cancel] at hqd ⊢
          exact hqd
        · have hpi : staticPi k (y :: ys) = false := by simp [staticPi, hdiv]
          have hdiv' : (ys.length + 1) % (k - 1) ≠ 0 := by simpa using hdiv
          have ⟨_, _, hqd⟩ := hne0 hdiv'
          simp only [hpi, Bool.false_eq_true, ↓reduceIte, Nat.zero_add, List.length_cons, Nat.add_sub_cancel] at hqd ⊢
          exact hqd
  intro h hlen
  rw [hExact h]
  exact Nat.div_le_div_right (by omega)

/-- Chronological state `(resetsCount, priorAlerts, currentEpochAlerts)` for `reactivePi`. -/
def epochTrace (r maxPrior : Nat) : List Bool → Nat × Nat × Nat
  | []          => (0, 0, 0)
  | sig :: prev =>
    let (cnt, p, c) := epochTrace r maxPrior prev
    let sVal := if sig then 1 else 0
    if prev ≠ [] ∧ decide (r ≤ c ∧ p ≤ maxPrior) then
      (cnt + 1, p + c, sVal)
    else
      (cnt, p, c + sVal)

def reactivePi (k A mu phi : Nat) : CausalPolicy :=
  fun h =>
    let (_, p, c) := epochTrace (k - 1 - mu) (A + phi - k) h
    decide (h ≠ [] ∧ k - 1 - mu ≤ c ∧ p ≤ A + phi - k)

theorem reactivePi_totalResets_eq_fst (k A mu phi : Nat) (h : List Bool) :
    totalResets (reactivePi k A mu phi) h = (epochTrace (k - 1 - mu) (A + phi - k) h).1 := by
  induction h with
  | nil => simp [totalResets, epochTrace]
  | cons x xs ih =>
    cases xs with
    | nil => simp [totalResets, epochTrace]
    | cons y ys =>
      rw [totalResets, ih]
      conv_rhs => rw [epochTrace]
      dsimp only
      by_cases hcond : y :: ys ≠ [] ∧ decide (k - 1 - mu ≤ (epochTrace (k - 1 - mu) (A + phi - k) (y :: ys)).2.2 ∧ (epochTrace (k - 1 - mu) (A + phi - k) (y :: ys)).2.1 ≤ A + phi - k) = true
      · have hpi : reactivePi k A mu phi (y :: ys) = true := by
          simp only [reactivePi, decide_eq_true_eq]
          exact ⟨hcond.1, of_decide_eq_true hcond.2⟩
        simp only [hpi, ↓reduceIte, hcond, Nat.add_comm]
      · have hpi : reactivePi k A mu phi (y :: ys) = false := by
          simp only [reactivePi, decide_eq_false_iff_not]
          intro hc
          exact hcond ⟨hc.1, decide_eq_true hc.2⟩
        have hcond_f : ¬ ((y :: ys ≠ [] ∧ decide (k - 1 - mu ≤ (epochTrace (k - 1 - mu) (A + phi - k) (y :: ys)).2.2 ∧ (epochTrace (k - 1 - mu) (A + phi - k) (y :: ys)).2.1 ≤ A + phi - k) = true)) := hcond
        simp only [hpi, Bool.false_eq_true, ↓reduceIte, Nat.zero_add]
        rw [if_neg hcond_f]

theorem reactivePi_budget_inv (r maxPrior : Nat) (h : List Bool) :
    let (cnt, p, _) := epochTrace r maxPrior h
    r * cnt ≤ p ∧ (0 < cnt → r * (cnt - 1) ≤ maxPrior) := by
  induction h with
  | nil => simp [epochTrace]
  | cons sig prev ih =>
    simp only [epochTrace] at ih ⊢
    rcases ih with ⟨hle, hbnd⟩
    split
    · next hres =>
      rcases hres with ⟨_, hc⟩
      simp only [decide_eq_true_eq] at hc
      constructor
      · rw [Nat.mul_succ]; omega
      · intro _; exact hle |> fun _ => by omega
    · exact ⟨hle, hbnd⟩

theorem reactivePi_budget (N k A mu phi : Nat) (hk : 2 ≤ k) (hmu : mu ≤ k - 2) :
    ∀ h, h.length ≤ N → totalResets (reactivePi k A mu phi) h ≤ 1 + (A + phi - k) / (k - 1 - mu) := by
  intro h _
  rw [reactivePi_totalResets_eq_fst]
  have ⟨_, hbnd⟩ := reactivePi_budget_inv (k - 1 - mu) (A + phi - k) h
  set st := epochTrace (k - 1 - mu) (A + phi - k) h
  by_cases hcz : st.1 = 0
  · rw [hcz]; omega
  · have hpos : 0 < k - 1 - mu := by omega
    have hmul := hbnd (Nat.pos_of_ne_zero hcz)
    rw [Nat.mul_comm] at hmul
    have hdiv := (Nat.le_div_iff_mul_le hpos).mpr hmul
    omega

theorem reactivePi_safe (N k A mu phi : Nat) (hk : 2 ≤ k) (hAk : k ≤ A) (hmu : mu ≤ k - 2) :
    PolicySafe (reactivePi k A mu phi) N k A mu phi := by
  have hinv : ∀ h u a fn fp, Reachable (reactivePi k A mu phi) A mu phi h u a fn fp →
      ∃ aP fnP fnC fpP fpC,
        aP + u = a ∧ a ≤ A ∧ fnP + fnC = fn ∧ fn ≤ mu ∧ fpP + fpC = fp ∧ fp ≤ phi ∧
        (epochTrace (k - 1 - mu) (A + phi - k) h).2.1 + fnP = aP + fpP ∧
        (epochTrace (k - 1 - mu) (A + phi - k) h).2.2 + fnC = u + fpC ∧
        fnC ≤ u ∧ fnP ≤ aP ∧
        ((epochTrace (k - 1 - mu) (A + phi - k) h).2.1 ≤ A + phi - k → u ≤ k - 1) ∧
        (A + phi - k < (epochTrace (k - 1 - mu) (A + phi - k) h).2.1 → u + (A - k + 1) ≤ A ∧ u ≤ k - 1) := by
    intro h u a fn fp hr
    induction hr with
    | start =>
      exact ⟨0, 0, 0, 0, 0, rfl, by omega, rfl, by omega, rfl, by omega, rfl, rfl,
        by omega, by omega, fun _ => by omega, fun _ => by omega⟩
    | step_true_fp h u a fn fp hfp_le _ ih =>
      rcases ih with ⟨aP, fnP, fnC, fpP, fpC, ha_eq, haA, hfn_eq, hfn_mu, hfp_eq, hfp_phi, hp_eq, hc_eq, hfnCu, hfnPa, hlo, hhi⟩
      rw [epochTrace]
      dsimp only
      by_cases hres : h ≠ [] ∧ decide (k - 1 - mu ≤ (epochTrace (k - 1 - mu) (A + phi - k) h).2.2 ∧ (epochTrace (k - 1 - mu) (A + phi - k) h).2.1 ≤ A + phi - k) = true
      · have hpi : reactivePi k A mu phi h = true := by
          simp only [reactivePi, decide_eq_true_eq]
          exact ⟨hres.1, of_decide_eq_true hres.2⟩
        have hne_b : (h != []) = true := by cases h; cases hres.1 rfl; simp
        simp only [hne_b, hpi, Bool.and_self, ↓reduceIte, hres]
        exact ⟨a, fn, 0, fp, 1, by omega, haA, by omega, hfn_mu, by omega, hfp_le,
          by omega, by omega, by omega, by omega, fun _ => by omega, fun _ => ⟨by omega, by omega⟩⟩
      · have hpi : reactivePi k A mu phi h = false := by
          simp only [reactivePi, decide_eq_false_iff_not]
          intro hc; exact hres ⟨hc.1, decide_eq_true hc.2⟩
        have hif_reset : (if h != [] && reactivePi k A mu phi h then 0 else u) = u := by simp [hpi]
        rw [hif_reset, if_neg hres]
        exact ⟨aP, fnP, fnC, fpP, fpC + 1, ha_eq, haA, hfn_eq, hfn_mu, by omega, hfp_le,
          hp_eq, by omega, hfnCu, hfnPa, hlo, hhi⟩
    | step_true_real h u a fn fp ha_le _ ih =>
      rcases ih with ⟨aP, fnP, fnC, fpP, fpC, ha_eq, haA, hfn_eq, hfn_mu, hfp_eq, hfp_phi, hp_eq, hc_eq, hfnCu, hfnPa, hlo, hhi⟩
      rw [epochTrace]
      dsimp only
      by_cases hres : h ≠ [] ∧ decide (k - 1 - mu ≤ (epochTrace (k - 1 - mu) (A + phi - k) h).2.2 ∧ (epochTrace (k - 1 - mu) (A + phi - k) h).2.1 ≤ A + phi - k) = true
      · have hpi : reactivePi k A mu phi h = true := by
          simp only [reactivePi, decide_eq_true_eq]
          exact ⟨hres.1, of_decide_eq_true hres.2⟩
        have hne_b : (h != []) = true := by cases h; cases hres.1 rfl; simp
        simp only [hne_b, hpi, Bool.and_self, ↓reduceIte, hres]
        exact ⟨a, fn, 0, fp, 0, by omega, ha_le, by omega, hfn_mu, by omega, hfp_phi,
          by omega, by omega, by omega, by omega, fun _ => by omega, fun _ => ⟨by omega, by omega⟩⟩
      · have hpi : reactivePi k A mu phi h = false := by
          simp only [reactivePi, decide_eq_false_iff_not]
          intro hc; exact hres ⟨hc.1, decide_eq_true hc.2⟩
        have hif_reset : (if h != [] && reactivePi k A mu phi h then 0 else u) = u := by simp [hpi]
        rw [hif_reset, if_neg hres]
        dsimp only
        have hu_lt : u ≤ k - 2 ∨ A + phi - k < (epochTrace (k - 1 - mu) (A + phi - k) h).2.1 := by
          by_cases hp : (epochTrace (k - 1 - mu) (A + phi - k) h).2.1 ≤ A + phi - k
          · by_cases hu_max : u = k - 1
            · exfalso
              have hne_h : h ≠ [] := by
                intro hnil
                subst hnil
                simp [epochTrace] at hc_eq hfn_eq hp_eq
                omega
              have hc_ge_r : k - 1 - mu ≤ (epochTrace (k - 1 - mu) (A + phi - k) h).2.2 := by omega
              exact hres ⟨hne_h, decide_eq_true ⟨hc_ge_r, hp⟩⟩
            · have := hlo hp
              left; omega
          · right; omega
        exact ⟨aP, fnP, fnC, fpP, fpC, by omega, ha_le, hfn_eq, hfn_mu, hfp_eq, hfp_phi,
          hp_eq, by omega, by omega, hfnPa,
          fun hp_next => by rcases hu_lt with h1 | h2; omega; exfalso; omega,
          fun hgt => by
            have hhi_res := hhi hgt
            have haP_lb : A - k + 1 ≤ aP := by omega
            omega⟩
    | step_false_keep h u a fn fp _ ih =>
      rcases ih with ⟨aP, fnP, fnC, fpP, fpC, ha_eq, haA, hfn_eq, hfn_mu, hfp_eq, hfp_phi, hp_eq, hc_eq, hfnCu, hfnPa, hlo, hhi⟩
      rw [epochTrace]
      dsimp only
      by_cases hres : h ≠ [] ∧ decide (k - 1 - mu ≤ (epochTrace (k - 1 - mu) (A + phi - k) h).2.2 ∧ (epochTrace (k - 1 - mu) (A + phi - k) h).2.1 ≤ A + phi - k) = true
      · have hpi : reactivePi k A mu phi h = true := by
          simp only [reactivePi, decide_eq_true_eq]
          exact ⟨hres.1, of_decide_eq_true hres.2⟩
        have hne_b : (h != []) = true := by cases h; cases hres.1 rfl; simp
        simp only [hne_b, hpi, Bool.and_self, ↓reduceIte, hres]
        exact ⟨a, fn, 0, fp, 0, by omega, haA, by omega, hfn_mu, by omega, hfp_phi,
          by omega, by simp, by omega, by omega, fun _ => by omega, fun _ => ⟨by omega, by omega⟩⟩
      · have hpi : reactivePi k A mu phi h = false := by
          simp only [reactivePi, decide_eq_false_iff_not]
          intro hc; exact hres ⟨hc.1, decide_eq_true hc.2⟩
        have hif_reset : (if h != [] && reactivePi k A mu phi h then 0 else u) = u := by simp [hpi]
        rw [hif_reset, if_neg hres]
        exact ⟨aP, fnP, fnC, fpP, fpC, ha_eq, haA, hfn_eq, hfn_mu, hfp_eq, hfp_phi,
          hp_eq, by simp [hc_eq], hfnCu, hfnPa, hlo, hhi⟩
    | step_false_fn h u a fn fp ha_le hfn_le _ ih =>
      rcases ih with ⟨aP, fnP, fnC, fpP, fpC, ha_eq, haA, hfn_eq, hfn_mu, hfp_eq, hfp_phi, hp_eq, hc_eq, hfnCu, hfnPa, hlo, hhi⟩
      rw [epochTrace]
      dsimp only
      by_cases hres : h ≠ [] ∧ decide (k - 1 - mu ≤ (epochTrace (k - 1 - mu) (A + phi - k) h).2.2 ∧ (epochTrace (k - 1 - mu) (A + phi - k) h).2.1 ≤ A + phi - k) = true
      · have hpi : reactivePi k A mu phi h = true := by
          simp only [reactivePi, decide_eq_true_eq]
          exact ⟨hres.1, of_decide_eq_true hres.2⟩
        have hne_b : (h != []) = true := by cases h; cases hres.1 rfl; simp
        simp only [hne_b, hpi, Bool.and_self, ↓reduceIte, hres]
        exact ⟨a, fn, 1, fp, 0, by omega, ha_le, by omega, hfn_le, by omega, hfp_phi,
          by omega, by simp, by omega, by omega, fun _ => by omega, fun _ => ⟨by omega, by omega⟩⟩
      · have hpi : reactivePi k A mu phi h = false := by
          simp only [reactivePi, decide_eq_false_iff_not]
          intro hc; exact hres ⟨hc.1, decide_eq_true hc.2⟩
        have hif_reset : (if h != [] && reactivePi k A mu phi h then 0 else u) = u := by simp [hpi]
        rw [hif_reset, if_neg hres]
        dsimp only
        have hu_lt : u ≤ k - 2 ∨ A + phi - k < (epochTrace (k - 1 - mu) (A + phi - k) h).2.1 := by
          by_cases hp : (epochTrace (k - 1 - mu) (A + phi - k) h).2.1 ≤ A + phi - k
          · by_cases hu_max : u = k - 1
            · exfalso
              have hne_h : h ≠ [] := by
                intro hnil
                subst hnil
                simp [epochTrace] at hc_eq hfn_eq hp_eq
                omega
              have hc_ge_r : k - 1 - mu ≤ (epochTrace (k - 1 - mu) (A + phi - k) h).2.2 := by omega
              exact hres ⟨hne_h, decide_eq_true ⟨hc_ge_r, hp⟩⟩
            · have := hlo hp
              left; omega
          · right; omega
        exact ⟨aP, fnP, fnC + 1, fpP, fpC, by omega, ha_le, by omega, hfn_le, hfp_eq, hfp_phi,
          hp_eq, by omega, by omega, hfnPa,
          fun hp_next => by rcases hu_lt with h1 | h2; omega; exfalso; omega,
          fun hgt => by
            have hhi_res := hhi hgt
            have haP_lb : A - k + 1 ≤ aP := by omega
            omega⟩
  intro h u a fn fp _ hr
  rcases hinv h u a fn fp hr with ⟨_, _, _, _, _, _, _, _, _, _, _, _, _, _, _, hlo, hhi⟩
  by_cases hp : (epochTrace (k - 1 - mu) (A + phi - k) h).2.1 ≤ A + phi - k
  · have := hlo hp; omega
  · have := (hhi (by omega)).2; omega

def runRoundAux (pi : CausalPolicy) (r : Nat) : Nat → Nat → List Bool → Bool × List Bool × Nat
  | 0,     _,   hist => (false, hist, 0)
  | m + 1, idx, hist =>
    let sig : Bool := decide (idx < r)
    let h1 := sig :: hist
    let alt := if idx < r then 1 else 0
    if pi h1 then
      (true, h1, alt)
    else
      let sub := runRoundAux pi r m (idx + 1) h1
      (sub.1, sub.2.1, alt + sub.2.2)

theorem runRoundAux_props (pi : CausalPolicy) (r rem idx : Nat) (hist : List Bool) :
    let res := runRoundAux pi r rem idx hist
    hist.length ≤ res.2.1.length ∧
    res.2.1.length ≤ hist.length + rem ∧
    res.2.2 ≤ r - idx ∧
    countTrue res.2.1 = countTrue hist + res.2.2 ∧
    (res.1 = true → res.2.1 ≠ [] ∧ pi res.2.1 = true) ∧
    totalResets pi hist ≤ totalResets pi res.2.1 ∧
    (hist ≠ [] → pi hist = true → 0 < rem → totalResets pi hist + 1 ≤ totalResets pi res.2.1) := by
  induction rem generalizing idx hist with
  | zero => simp [runRoundAux]
  | succ m ih =>
    dsimp only
    by_cases hlt : idx < r
    · have hdec : decide (idx < r) = true := decide_eq_true hlt
      rw [runRoundAux, hdec]
      dsimp only
      by_cases hpi : pi (true :: hist) = true
      · rw [if_pos hpi, if_pos hlt]
        simp only [Prod.fst, Prod.snd]
        refine ⟨by simp, by simp, by omega, by simp [countTrue, Nat.add_comm],
          fun _ => ⟨by simp, by simp [hpi]⟩, totalResets_cons_le pi true hist,
          fun hne hpih _ => totalResets_cons_reset pi true hist hne hpih⟩
      · rw [if_neg hpi, if_pos hlt]
        simp only [Prod.fst, Prod.snd]
        have hsub := ih (idx + 1) (true :: hist)
        simp only [Prod.fst, Prod.snd] at hsub
        rcases hsub with ⟨hl1, hl2, halt, hct, hok, hr1, _⟩
        have hlen_c : (true :: hist).length = hist.length + 1 := rfl
        have hct_c : countTrue (true :: hist) = 1 + countTrue hist := by simp [countTrue]
        rw [hlen_c] at hl1 hl2
        rw [hct_c] at hct
        refine ⟨by omega, by omega, by omega, by omega, hok,
          Nat.le_trans (totalResets_cons_le pi true hist) hr1,
          fun hne hpih _ => Nat.le_trans (totalResets_cons_reset pi true hist hne hpih) hr1⟩
    · have hdec : decide (idx < r) = false := decide_eq_false hlt
      rw [runRoundAux, hdec]
      dsimp only
      by_cases hpi : pi (false :: hist) = true
      · rw [if_pos hpi, if_neg hlt]
        simp only [Prod.fst, Prod.snd]
        refine ⟨by simp, by simp, by omega, by simp [countTrue],
          fun _ => ⟨by simp, by simp [hpi]⟩, totalResets_cons_le pi false hist,
          fun hne hpih _ => totalResets_cons_reset pi false hist hne hpih⟩
      · rw [if_neg hpi, if_neg hlt]
        simp only [Prod.fst, Prod.snd]
        have hsub := ih (idx + 1) (false :: hist)
        simp only [Prod.fst, Prod.snd] at hsub
        rcases hsub with ⟨hl1, hl2, halt, hct, hok, hr1, _⟩
        have hlen_c : (false :: hist).length = hist.length + 1 := rfl
        have hct_c : countTrue (false :: hist) = countTrue hist := by simp [countTrue]
        rw [hlen_c] at hl1 hl2
        rw [hct_c] at hct
        refine ⟨by omega, by omega, by omega, by omega, hok,
          Nat.le_trans (totalResets_cons_le pi false hist) hr1,
          fun hne hpih _ => Nat.le_trans (totalResets_cons_reset pi false hist hne hpih) hr1⟩

theorem runRoundAux_ok_trace (pi : CausalPolicy) (A mu phi r rem idx : Nat) (hist : List Bool)
    (hreach : ∃ u, Reachable pi A mu phi hist u
      (countTrue hist - min (countTrue hist) phi) 0 (min (countTrue hist) phi))
    (hbud : countTrue hist + (r - idx) ≤ A + phi) :
    let res := runRoundAux pi r rem idx hist
    ∃ u, Reachable pi A mu phi res.2.1 u
      (countTrue res.2.1 - min (countTrue res.2.1) phi) 0 (min (countTrue res.2.1) phi) := by
  induction rem generalizing idx hist with
  | zero => simpa [runRoundAux] using hreach
  | succ m ih =>
    simp only [runRoundAux]
    have hstep : ∃ u, Reachable pi A mu phi ((decide (idx < r)) :: hist) u
        (countTrue ((decide (idx < r)) :: hist) - min (countTrue ((decide (idx < r)) :: hist)) phi)
        0 (min (countTrue ((decide (idx < r)) :: hist)) phi) := by
      rcases hreach with ⟨u, hu⟩
      cases hcmp : decide (idx < r)
      · have hkeep := Reachable.step_false_keep hist u
          (countTrue hist - min (countTrue hist) phi) 0 (min (countTrue hist) phi) hu
        refine ⟨(if hist != [] && pi hist then 0 else u), ?_⟩
        have hct0 : countTrue (false :: hist) = countTrue hist := by simp [countTrue]
        rw [hct0]; exact hkeep
      · have hilt : idx < r := of_decide_eq_true hcmp
        have hct_succ : countTrue (true :: hist) = countTrue hist + 1 := by simp [countTrue, Nat.add_comm]
        by_cases hfp : countTrue hist < phi
        · have hmin1 : min (countTrue hist) phi = countTrue hist := Nat.min_eq_left (by omega)
          have hmin2 : min (countTrue hist + 1) phi = countTrue hist + 1 := Nat.min_eq_left (by omega)
          have hstepfp := @Reachable.step_true_fp pi A mu phi hist u 0 0 (countTrue hist)
            (Nat.succ_le_of_lt hfp) (by rw [hmin1, Nat.sub_self] at hu; exact hu)
          refine ⟨(if hist != [] && pi hist then 0 else u), ?_⟩
          rw [hct_succ, hmin2, Nat.sub_self]; exact hstepfp
        · have hge : phi ≤ countTrue hist := Nat.le_of_not_lt hfp
          have hmin1 : min (countTrue hist) phi = phi := Nat.min_eq_right hge
          have hmin2 : min (countTrue hist + 1) phi = phi := Nat.min_eq_right (by omega)
          have hr_pos : 1 ≤ r - idx := by omega
          have ha1 : (countTrue hist - phi) + 1 ≤ A := by omega
          have hsub1 : countTrue hist + 1 - phi = (countTrue hist - phi) + 1 := by omega
          have hstepreal := Reachable.step_true_real hist u (countTrue hist - phi) 0 phi ha1
            (by rw [hmin1] at hu; exact hu)
          refine ⟨(if hist != [] && pi hist then 0 else u) + 1, ?_⟩
          rw [hct_succ, hmin2, hsub1]; exact hstepreal
    split
    · exact hstep
    · refine ih (idx + 1) ((decide (idx < r)) :: hist) hstep ?_
      by_cases hlt : idx < r
      · have hdec : decide (idx < r) = true := decide_eq_true hlt
        have hct_t : countTrue (decide (idx < r) :: hist) = countTrue hist + 1 := by
          simp [countTrue, hdec, Nat.add_comm]
        rw [hct_t]; omega
      · have hdec : decide (idx < r) = false := decide_eq_false hlt
        have hct_f : countTrue (decide (idx < r) :: hist) = countTrue hist := by
          simp [countTrue, hdec]
        rw [hct_f]; omega

theorem runRoundAux_fail_trace (pi : CausalPolicy) (A mu phi k r rem idx : Nat) (hist : List Bool)
    (u a fn fp : Nat)
    (hk : 2 ≤ k)
    (hreach : Reachable pi A mu phi hist u a fn fp)
    (hfail : (runRoundAux pi r rem idx hist).1 = false)
    (hstart : idx = 0 → hist = [] ∨ pi hist = true)
    (hmid : 0 < idx → hist ≠ [] ∧ pi hist = false)
    (hrem_u : idx = 0 → rem + 0 = k - 1)
    (hrem_u_pos : 0 < idx → u + rem = k - 1)
    (hrem_fn : if idx < r then fn = 0 ∧ (r - idx) + mu = rem else fn + rem = mu)
    (ha_bnd : a + rem + 1 ≤ A) :
    let hOut := (runRoundAux pi r rem idx hist).2.1
    hOut ≠ [] ∧ pi hOut = false ∧ ∃ a' fn', Reachable pi A mu phi hOut (k - 1) a' fn' fp ∧ a' + 1 ≤ A ∧ fn' ≤ mu := by
  induction rem generalizing idx hist u a fn with
  | zero =>
    simp only [runRoundAux]
    have hidx_pos : 0 < idx := by
      by_cases hz : idx = 0
      · exfalso; have hrem_eq := hrem_u hz; omega
      · omega
    have hrem0 : ¬ (idx < r) := by
      by_cases hlt : idx < r
      · exfalso; simp only [hlt, ↓reduceIte] at hrem_fn; omega
      · exact hlt
    simp only [hrem0, ↓reduceIte, Nat.add_zero] at hrem_fn
    rcases hmid hidx_pos with ⟨hne, hpi⟩
    have hu_eq : u = k - 1 := by have := hrem_u_pos hidx_pos; omega
    subst hu_eq
    exact ⟨hne, hpi, a, fn, hreach, by omega, by omega⟩
  | succ m ih =>
    by_cases hpi : pi (decide (idx < r) :: hist) = true
    · simp only [runRoundAux, hpi, ↓reduceIte] at hfail; contradiction
    · have hpi_f : pi (decide (idx < r) :: hist) = false := Bool.eq_false_iff.mpr hpi
      simp only [runRoundAux, hpi_f, Bool.false_eq_true, ↓reduceIte] at hfail ⊢
      have huStart : (if hist != [] && pi hist then 0 else u) = if idx = 0 then 0 else u := by
        by_cases hz : idx = 0
        · simp only [hz, ↓reduceIte]
          rcases hstart hz with rfl | hp
          · cases hreach; simp
          · cases hist with
            | nil => cases hreach; simp
            | cons x xs => simp [hp]
        · have hpos : 0 < idx := by omega
          rcases hmid hpos with ⟨hne, hpf⟩
          have hne_b : (hist != []) = true := by cases hist; contradiction; simp
          simp [hz, hne_b, hpf]
      by_cases hlt : idx < r
      · simp only [hlt, ↓reduceIte] at hrem_fn
        have hstep := Reachable.step_true_real hist u a fn fp (by omega) hreach
        rw [huStart] at hstep
        have hu'_eq : (if idx = 0 then 0 else u) + 1 + m = k - 1 := by
          by_cases hz : idx = 0
          · simp [hz]
            have := hrem_u hz
            omega
          · have hpos : 0 < idx := by omega
            have := hrem_u_pos hpos
            simp [hz]
            omega
        have hcond : if idx + 1 < r then fn = 0 ∧ (r - (idx + 1)) + mu = m else fn + m = mu := by
          split <;> omega
        exact ih (idx + 1) ((decide (idx < r)) :: hist)
          ((if idx = 0 then 0 else u) + 1) (a + 1) fn
          (by simpa [decide_eq_true hlt] using hstep)
          hfail (fun h => by omega) (fun _ => ⟨by simp, by simpa using hpi_f⟩)
          (fun h => by omega) (fun _ => hu'_eq) hcond (by omega)
      · simp only [hlt, ↓reduceIte] at hrem_fn
        have hstep := Reachable.step_false_fn hist u a fn fp (by omega) (by omega) hreach
        rw [huStart] at hstep
        have hu'_eq : (if idx = 0 then 0 else u) + 1 + m = k - 1 := by
          by_cases hz : idx = 0
          · simp [hz]
            have := hrem_u hz
            omega
          · have hpos : 0 < idx := by omega
            have := hrem_u_pos hpos
            simp [hz]
            omega
        have hlt_next : ¬ (idx + 1 < r) := by omega
        have hcond : if idx + 1 < r then fn + 1 = 0 ∧ (r - (idx + 1)) + mu = m else (fn + 1) + m = mu := by
          simp [hlt_next]; omega
        exact ih (idx + 1) ((decide (idx < r)) :: hist)
          ((if idx = 0 then 0 else u) + 1) (a + 1) (fn + 1)
          (by simpa [decide_eq_false hlt] using hstep)
          hfail (fun h => by omega) (fun _ => ⟨by simp, by simpa using hpi_f⟩)
          (fun h => by omega) (fun _ => hu'_eq) hcond (by omega)

def simRounds (pi : CausalPolicy) (k r : Nat) : Nat → List Bool → Bool × List Bool
  | 0, hist => (true, hist)
  | rem + 1, hist =>
    let res := runRoundAux pi r (k - 1) 0 hist
    if res.1 then simRounds pi k r rem res.2.1 else (false, res.2.1)

theorem simRounds_spec (pi : CausalPolicy) (N k A mu phi target rem done : Nat) (hist : List Bool)
    (hk : 2 ≤ k) (hAk : k ≤ A) (hmu : mu ≤ k - 2)
    (htarg : target ≤ 1 + (A + phi - k) / (k - 1 - mu))
    (hN_fit : (k - 1) * target < N)
    (hdone_eq : done + rem = target)
    (hlen : hist.length ≤ (k - 1) * done)
    (hcnt : countTrue hist ≤ done * (k - 1 - mu))
    (hreset_cnt : (done = 0 ∧ hist = []) ∨ (0 < done ∧ hist ≠ [] ∧ pi hist = true ∧ done - 1 ≤ totalResets pi hist))
    (hreach : ∃ u, Reachable pi A mu phi hist u
      (countTrue hist - min (countTrue hist) phi) 0 (min (countTrue hist) phi)) :
    let out := simRounds pi k (k - 1 - mu) rem hist
    (out.1 = true → out.2.length ≤ (k - 1) * target ∧
      ((target = 0 ∧ out.2 = []) ∨ (0 < target ∧ out.2 ≠ [] ∧ pi out.2 = true ∧ target - 1 ≤ totalResets pi out.2))) ∧
    (out.1 = false → out.2.length < N ∧ out.2 ≠ [] ∧ pi out.2 = false ∧
      ∃ a fn fp, Reachable pi A mu phi out.2 (k - 1) a fn fp ∧ a + 1 ≤ A ∧ fn ≤ mu ∧ fp ≤ phi) := by
  induction rem generalizing done hist with
  | zero =>
    simp only [simRounds, Nat.add_zero] at hdone_eq ⊢
    subst hdone_eq
    exact ⟨fun _ => ⟨hlen, hreset_cnt⟩, fun h => by contradiction⟩
  | succ m ih =>
    simp only [simRounds]
    have hrem_pos : 0 < k - 1 := by omega
    have hr_pos : 0 < k - 1 - mu := by omega
    have hdone_lt : done ≤ target - 1 := by omega
    have hmul_done : done * (k - 1 - mu) ≤ (target - 1) * (k - 1 - mu) :=
      Nat.mul_le_mul_right (k - 1 - mu) hdone_lt
    have htarg_sub : target - 1 ≤ (A + phi - k) / (k - 1 - mu) := by omega
    have hdiv_bnd : (target - 1) * (k - 1 - mu) ≤ A + phi - k :=
      (Nat.le_div_iff_mul_le hr_pos).mp htarg_sub
    have hcnt_bnd : countTrue hist + (k - 1 - mu) ≤ A + phi := by omega
    have hprops := runRoundAux_props pi (k - 1 - mu) (k - 1) 0 hist
    dsimp only at hprops
    rcases hprops with ⟨_, hl2, halt, hct_eq, hok_pi, _, hres_inc⟩
    split
    · next hok =>
      rcases hok_pi hok with ⟨hne1, hpi1⟩
      have hreach_nxt := runRoundAux_ok_trace pi A mu phi (k - 1 - mu) (k - 1) 0 hist hreach hcnt_bnd
      have hdone1 : (done + 1) + m = target := by omega
      have hlen1 : (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).2.1.length ≤ (k - 1) * (done + 1) := by
        calc (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).2.1.length
            ≤ hist.length + (k - 1) := hl2
          _ ≤ (k - 1) * done + (k - 1) := by omega
          _ = (k - 1) * (done + 1) := by rw [Nat.mul_succ]
      have hcnt1 : countTrue (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).2.1 ≤ (done + 1) * (k - 1 - mu) := by
        rw [hct_eq, Nat.succ_mul]; omega
      have hrc1 : (done + 1 = 0 ∧ (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).2.1 = []) ∨
          (0 < done + 1 ∧ (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).2.1 ≠ [] ∧
            pi (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).2.1 = true ∧
            (done + 1) - 1 ≤ totalResets pi (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).2.1) := by
        right; refine ⟨by omega, hne1, hpi1, ?_⟩
        rcases hreset_cnt with ⟨hd0, rfl⟩ | ⟨_, hne0, hpi0, htr0⟩
        · simp [hd0]
        · have hinc := hres_inc hne0 hpi0 hrem_pos; omega
      exact ih (done + 1) _ hdone1 hlen1 hcnt1 hrc1 hreach_nxt
    · next hnotok =>
      have hok_false : (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).1 = false := by
        cases hres1 : (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).1
        · rfl
        · simp [hres1] at hnotok
      rcases hreach with ⟨u0, hu0⟩
      have ha_le : (countTrue hist - min (countTrue hist) phi) + (k - 1) + 1 ≤ A := by omega
      have hstart0 : (0 = 0 → hist = [] ∨ pi hist = true) := fun _ =>
        match hreset_cnt with
        | Or.inl ⟨_, hnil⟩ => Or.inl hnil
        | Or.inr ⟨_, _, hpih, _⟩ => Or.inr hpih
      have hfail := runRoundAux_fail_trace pi A mu phi k (k - 1 - mu) (k - 1) 0 hist u0
        (countTrue hist - min (countTrue hist) phi) 0 (min (countTrue hist) phi)
        hk hu0 hok_false hstart0 (fun h => by omega) (fun _ => rfl) (fun h => by omega)
        (by split <;> omega) ha_le
      dsimp only at hfail
      rcases hfail with ⟨hne_out, hpi_out, a', fn', hreach_out, ha'_bnd, hfn'_bnd⟩
      have hlen_lt_N : (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).2.1.length < N := by
        have hmul_tot : (k - 1) * (done + 1) ≤ (k - 1) * target :=
          Nat.mul_le_mul_left (k - 1) (by omega)
        calc (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).2.1.length
            ≤ hist.length + (k - 1) := hl2
          _ ≤ (k - 1) * done + (k - 1) := by omega
          _ = (k - 1) * (done + 1) := by rw [Nat.mul_succ]
          _ ≤ (k - 1) * target := hmul_tot
          _ < N := hN_fit
      refine ⟨fun h => by contradiction, fun _ => ?_⟩
      exact ⟨hlen_lt_N, hne_out, hpi_out, a', fn', min (countTrue hist) phi, hreach_out,
        ha'_bnd, hfn'_bnd, Nat.min_le_right _ _⟩

theorem reactive_forcing_lower_bound (pi : CausalPolicy) (N k A mu phi : Nat)
    (hk : 2 ≤ k) (hN : 2 ≤ N) (hAk : k ≤ A) (hmu : mu ≤ k - 2) :
    let cStatic := (N - 1) / (k - 1)
    let jCap := 1 + (A + phi - k) / (k - 1 - mu)
    let target := min cStatic jCap
    ∃ h : List Bool,
      (h.length ≤ N ∧ target ≤ totalResets pi h) ∨
      (h.length < N ∧ h ≠ [] ∧ pi h = false ∧
        ∃ a fn fp, Reachable pi A mu phi h (k - 1) a fn fp ∧ a + 1 ≤ A ∧ fn ≤ mu ∧ fp ≤ phi) := by
  intro cStatic jCap target
  by_cases ht0 : target = 0
  · refine ⟨[], Or.inl ⟨by simp, by omega⟩⟩
  · have ht_pos : 0 < target := Nat.pos_of_ne_zero ht0
    have hcs : target ≤ (N - 1) / (k - 1) := Nat.min_le_left cStatic jCap
    have hj : target ≤ 1 + (A + phi - k) / (k - 1 - mu) := Nat.min_le_right cStatic jCap
    have hN_fit : (k - 1) * target < N := by
      have := (cstatic_ge_iff N k target hk (by omega)).mp hcs; omega
    have hspec := simRounds_spec pi N k A mu phi target target 0 []
      hk hAk hmu hj hN_fit (by omega) (by simp) (by simp [countTrue])
      (Or.inl ⟨rfl, rfl⟩) ⟨0, by simpa [countTrue] using Reachable.start⟩
    dsimp only at hspec
    rcases hspec with ⟨hs_true, hs_false⟩
    cases hout : (simRounds pi k (k - 1 - mu) target []).1
    · rcases hs_false hout with ⟨hlt, hne, hpi, a, fn, fp, hreach, ha, hfn, hfp⟩
      exact ⟨_, Or.inr ⟨hlt, hne, hpi, a, fn, fp, hreach, ha, hfn, hfp⟩⟩
    · rcases hs_true hout with ⟨hlen, hcases⟩
      rcases hcases with ⟨htz, _⟩ | ⟨_, hne, hpi, htr⟩
      · omega
      · refine ⟨false :: (simRounds pi k (k - 1 - mu) target []).2, Or.inl ⟨?_, ?_⟩⟩
        · simp only [List.length_cons]; omega
        · have hinc := totalResets_cons_reset pi false _ hne hpi; omega

/-- Full two-sided finite-horizon optimality across ALL horizons `N >= 2`:
    combines explicit constructive upper bound (`staticPi` or `reactivePi`) with
    forcing lower bound proving `OPT = min(C_static, J)` without needing `N >= k*J`. -/
theorem reactive_exact_optimality_all_horizons (N k A mu phi : Nat)
    (hk : 2 ≤ k) (hN : 2 ≤ N) (hAk : k ≤ A) (hmu : mu ≤ k - 2) :
    let cStatic := (N - 1) / (k - 1)
    let jCap := 1 + (A + phi - k) / (k - 1 - mu)
    let opt := min cStatic jCap
    (∃ pi : CausalPolicy, PolicySafe pi N k A mu phi ∧ ∀ h, h.length ≤ N → totalResets pi h ≤ opt) ∧
    (∀ pi : CausalPolicy, PolicySafe pi N k A mu phi →
      ∃ h, h.length ≤ N ∧ opt ≤ totalResets pi h) := by
  intro cStatic jCap opt
  constructor
  · by_cases hle : cStatic ≤ jCap
    · refine ⟨staticPi k, staticPi_safe N k A mu phi hk, ?_⟩
      intro h hlen
      have hb := staticPi_budget N k hk h hlen
      have : opt = cStatic := Nat.min_eq_left hle
      omega
    · refine ⟨reactivePi k A mu phi, reactivePi_safe N k A mu phi hk hAk hmu, ?_⟩
      intro h hlen
      have hb := reactivePi_budget N k A mu phi hk hmu h hlen
      have : opt = jCap := Nat.min_eq_right (by omega)
      omega
  · intro pi hsafe
    rcases reactive_forcing_lower_bound pi N k A mu phi hk hN hAk hmu with ⟨h, hl | hr⟩
    · exact ⟨h, hl⟩
    · exfalso
      rcases hr with ⟨hlt, _, hpi, a, fn, fp, hreach, ha, _, _⟩
      have hbreach := Reachable.step_true_real h (k - 1) a fn fp ha hreach
      have hfalse : (h != [] && pi h) = false := by simp [hpi]
      rw [hfalse] at hbreach
      have hltN : (true :: h).length ≤ N := by simp; omega
      have hbad := hsafe (true :: h) ((k - 1) + 1) (a + 1) fn fp hltN hbreach
      omega

-- =========================================================================
-- 3. Multi-Step General-d & Positive-Price Sync/Async Separation
-- =========================================================================

theorem multistep_r3_revoc_family_valid (d : Nat) (hd : 1 ≤ d) :
    let n := 4 * d + 8
    let q := d + 2
    let R := q - 2
    let S := n - q - 2
    let W := 2 * d + 4
    R = d ∧ S = 3 * d + 4 ∧ 2 * W = n ∧
    (∀ m_out, m_out ≤ d → m_out ≤ R ∧ W + m_out ≤ S) := by
  intro n q R S W
  dsimp only
  omega

theorem multistep_r3_overlap_family_valid (d : Nat) (hd : 1 ≤ d) :
    let n := 6 * d + 8
    let q := 2 * d + 2
    let R := q - 2
    let S := n - q - 2
    let offTotal := 3 * d + 4
    R = 2 * d ∧ S = 4 * d + 4 ∧ 2 * offTotal = n ∧
    (∀ m_out m_all, m_out ≤ d → m_all ≤ 2 * d → m_all ≤ R ∧ offTotal + m_out ≤ S) := by
  intro n q R S offTotal
  dsimp only
  omega

/-- Strictly positive-price [[1,1],[1],[M,M,M]], b=1, q=6 separation:
    any uniform-cutoff tau synchronized renewal costs >= M + 2 while async costs 2. -/
theorem positive_price_sync_lb (M tau : Nat) (hM : 1 ≤ M) (ht1 : 1 ≤ tau) (ht3 : tau ≤ 3)
    (hcover : min 2 tau + min 1 tau + min 3 tau ≥ 2 + tau) :
    let cheapAvail := min 2 tau + min 1 tau
    let cheapTaken := min (2 + tau) cheapAvail
    let expTaken := (2 + tau) - cheapTaken
    cheapTaken + M * expTaken ≥ M + 2 := by
  intro cheapAvail cheapTaken expTaken
  dsimp only
  have : tau = 1 ∨ tau = 2 ∨ tau = 3 := by omega
  rcases this with rfl | rfl | rfl
  · simp [Nat.min_def]
  · have hct : min (2 + 2) (min 2 2 + min 1 2) = 3 := by decide
    have het : 2 + 2 - min (2 + 2) (min 2 2 + min 1 2) = 1 := by decide
    rw [hct, het, Nat.mul_one]
    omega
  · have hct : min (2 + 3) (min 2 3 + min 1 3) = 3 := by decide
    have het : 2 + 3 - min (2 + 3) (min 2 3 + min 1 3) = 2 := by decide
    rw [hct, het]
    omega

theorem indep_set_reduction_exact (m b N hitsOutsideB : Nat) (hbm : b ≤ m) (hN : 1 ≤ N) :
    let db := 4 * b * N
    let q := 4 * m * N - 4 * (m - b) + 3
    let mobBound := 4 * (m - b) * (N - 1) + 2 + hitsOutsideB
    (db + mobBound ≥ q ↔ 1 ≤ hitsOutsideB) := by
  intro db q mobBound
  have heq : 4 * m * N = 4 * b * N + 4 * (m - b) * N := by
    have hmb : m = b + (m - b) := by omega
    calc 4 * m * N = 4 * (b + (m - b)) * N := by rw [← hmb]
      _ = (4 * b + 4 * (m - b)) * N := by rw [Nat.mul_add]
      _ = 4 * b * N + 4 * (m - b) * N := by rw [Nat.add_mul]
  have heq2 : 4 * (m - b) * N = 4 * (m - b) * (N - 1) + 4 * (m - b) := by
    have hN1 : (N - 1) + 1 = N := by omega
    calc 4 * (m - b) * N = 4 * (m - b) * ((N - 1) + 1) := congrArg (fun x => 4 * (m - b) * x) hN1.symm
      _ = 4 * (m - b) * (N - 1) + 4 * (m - b) * 1 := by rw [Nat.mul_add]
      _ = 4 * (m - b) * (N - 1) + 4 * (m - b) := by simp
  have hge : 4 * (m - b) ≤ 4 * m * N := by omega
  omega

theorem indep_set_realizable_step_refresh (N ePrev eCur : Nat) (heP : ePrev ≤ 1) (heC : eCur ≤ 1)
    (hN : 1 ≤ N) :
    3 ≤ 4 + eC - ePrev ∧ 4 * (N - 1) ≤ 4 * N := by
  omega

theorem partition_n2_gadget_exact (M bL sumIn : Nat) (hsum : sumIn ≤ 2 * M) :
    let sumOut := 2 * M - sumIn
    let db := 2 * bL + sumIn
    let c0 := bL + 2 * M
    let c1 := M + 1
    let mobTau0 := c0 + c1
    let mobTau1 := (bL + 2 * sumOut) + c1
    let q := 3 * bL + 4 * M + 1
    (db + mobTau0 ≥ q ∧ db + mobTau1 ≥ q) ↔ sumIn = M := by
  omega

end Phase15B

#print axioms Phase15B.sufCount_le_length
#print axioms Phase15B.sufCount_antitone
#print axioms Phase15B.sufCount_zero_of_lt
#print axioms Phase15B.sufCount_drop_eq
#print axioms Phase15B.stepAges_length
#print axioms Phase15B.stepAges_ge_one
#print axioms Phase15B.stepAges_isDesc
#print axioms Phase15B.sufCount_append
#print axioms Phase15B.sufCount_map_succ
#print axioms Phase15B.sufCount_stepAges_succ
#print axioms Phase15B.capS_matchLe_iff
#print axioms Phase15B.matchLe_mono_state
#print axioms Phase15B.avail_downward_closed
#print axioms Phase15B.legalBatch_mono_state
#print axioms Phase15B.mLim_eq_true_iff
#print axioms Phase15B.legalBatchDec_eq_true_iff
#print axioms Phase15B.maxLegalSearch_spec
#print axioms Phase15B.exists_max_legal_batch
#print axioms Phase15B.nextS_monotone
#print axioms Phase15B.greedy_dominates_step_tv
#print axioms Phase15B.greedy_dominates_horizon_tv
#print axioms Phase15B.unit_cost_nonoptimal_d1
#print axioms Phase15B.greedy_fails_d2_witness
#print axioms Phase15B.cstatic_ge_iff
#print axioms Phase15B.totalResets_cons_le
#print axioms Phase15B.totalResets_cons_reset
#print axioms Phase15B.neverResetPi_safe_lt_k
#print axioms Phase15B.staticPi_step_aux
#print axioms Phase15B.staticPi_safe
#print axioms Phase15B.staticPi_budget
#print axioms Phase15B.reactivePi_totalResets_eq_fst
#print axioms Phase15B.reactivePi_budget_inv
#print axioms Phase15B.reactivePi_budget
#print axioms Phase15B.reactivePi_safe
#print axioms Phase15B.runRoundAux_props
#print axioms Phase15B.runRoundAux_ok_trace
#print axioms Phase15B.runRoundAux_fail_trace
#print axioms Phase15B.simRounds_spec
#print axioms Phase15B.reactive_forcing_lower_bound
#print axioms Phase15B.reactive_exact_optimality_all_horizons
#print axioms Phase15B.multistep_r3_revoc_family_valid
#print axioms Phase15B.multistep_r3_overlap_family_valid
#print axioms Phase15B.positive_price_sync_lb
#print axioms Phase15B.indep_set_reduction_exact
#print axioms Phase15B.indep_set_realizable_step_refresh
#print axioms Phase15B.partition_n2_gadget_exact
