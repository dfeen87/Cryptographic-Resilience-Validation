import Std

namespace Phase16B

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
  · simp only [Bool.false_eq_true, ↓reduceIte, h1, h3, and_assoc]
  · simp only [↓reduceIte, h1, h2, and_assoc]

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

def staticPi (k : Nat) : CausalPolicy :=
  fun h => decide (h ≠ [] ∧ h.length % (k - 1) = 0)

theorem staticPi_step_aux (L m : Nat) (hm : 0 < m) (hL : 0 < L) :
    (L % m = 0 → ((L - 1) % m + 1 = m ∧ 1 + (L - 1) / m = L / m)) ∧
    (L % m ≠ 0 → ((L - 1) % m + 1 = L % m ∧ (L - 1) % m + 1 < m ∧ (L - 1) / m = L / m)) := by
  let q := (L - 1) / m
  let r := (L - 1) % m + 1
  have hbase := Nat.div_add_mod (L - 1) m
  have hlt := Nat.mod_lt (L - 1) hm
  have hL_eq : L = m * q + r := by dsimp [q, r]; omega
  by_cases heq : r = m
  · have hLm : L = m * (q + 1) := by rw [hL_eq, heq, Nat.mul_succ]
    have hm0 : L % m = 0 := calc
      L % m = (m * (q + 1)) % m := congrArg (· % m) hLm
      _ = 0 := Nat.mul_mod_right m _
    have hqd : L / m = q + 1 := calc
      L / m = (m * (q + 1)) / m := congrArg (· / m) hLm
      _ = q + 1 := Nat.mul_div_cancel_left _ hm
    exact ⟨fun _ => ⟨heq, by omega⟩, fun hne => absurd hm0 hne⟩
  · have hlt2 : r < m := by dsimp [r] at heq ⊢; omega
    have hm_eq : L % m = r := calc
      L % m = (m * q + r) % m := congrArg (· % m) hL_eq
      _ = r := by rw [Nat.mul_add_mod, Nat.mod_eq_of_lt hlt2]
    have hqd : L / m = q := calc
      L / m = (m * q + r) / m := congrArg (· / m) hL_eq
      _ = q := by rw [Nat.mul_add_div hm, Nat.div_eq_of_lt hlt2, Nat.add_zero]
    have hr : r > 0 := by simp [r]
    exact ⟨fun h0 => by omega, fun _ => ⟨hm_eq.symm, hlt2, hqd.symm⟩⟩

def staticAge (k : Nat) (h : List Bool) : Nat :=
  if h = [] then 0 else (h.length - 1) % (k - 1) + 1

theorem static_age_step (k : Nat) (h : List Bool) (signal : Bool) (hk : 2 ≤ k) :
    (if h != [] && staticPi k h then 0 else staticAge k h) + 1 =
      staticAge k (signal :: h) := by
  cases h with
  | nil => simp [staticPi, staticAge]
  | cons y ys =>
    have ⟨_, hStep⟩ := staticPi_step_aux (ys.length + 1) (k - 1) (by omega) (by omega)
    by_cases hDiv : (ys.length + 1) % (k - 1) = 0
    · simp [staticPi, staticAge, hDiv]
    · have hEq := (hStep hDiv).1
      simp [staticPi, staticAge, hDiv, ← hEq]

theorem staticPi_safe (N k A mu phi : Nat) (hk : 2 ≤ k) :
    PolicySafe (staticPi k) N k A mu phi := by
  have hinv : ∀ h u a fn fp, Reachable (staticPi k) A mu phi h u a fn fp →
      u ≤ staticAge k h := by
    intro h u a fn fp hr
    induction hr with
    | start => simp [staticAge]
    | step_true_fp h u a fn fp _ _ ih =>
      rw [← static_age_step k h true hk]
      split <;> omega
    | step_true_real h u a fn fp _ _ ih =>
      rw [← static_age_step k h true hk]
      split <;> omega
    | step_false_keep h u a fn fp _ ih =>
      rw [← static_age_step k h false hk]
      split <;> omega
    | step_false_fn h u a fn fp _ _ ih =>
      rw [← static_age_step k h false hk]
      split <;> omega
  intro h u a fn fp _ hr
  have hb := hinv h u a fn fp hr
  have hm := Nat.mod_lt (h.length - 1) (show 0 < k - 1 by omega)
  unfold staticAge at hb
  split at hb <;> omega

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
        by_cases hdiv : (ys.length + 1) % (k - 1) = 0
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
  apply (Nat.le_div_iff_mul_le hkpos).2
  have h := Nat.div_mul_le_self (h.length - 1) (k - 1)
  omega

structure EpochCounts where
  resets : Nat
  prior : Nat
  current : Nat

def signalValue (y : Bool) : Nat := if y then 1 else 0

def reactiveGuard (r p : Nat) (h : List Bool) (s : EpochCounts) : Bool :=
  decide (h ≠ [] ∧ r ≤ s.current ∧ s.prior ≤ p)

def epochTrace (r p : Nat) : List Bool → EpochCounts
  | [] => ⟨0, 0, 0⟩
  | y :: h =>
    let s := epochTrace r p h
    if reactiveGuard r p h s then ⟨s.resets + 1, s.prior + s.current, signalValue y⟩
    else ⟨s.resets, s.prior, s.current + signalValue y⟩

def thresholdPi (r p : Nat) : CausalPolicy := fun h =>
  reactiveGuard r p h (epochTrace r p h)

def reactivePi (k A mu phi : Nat) : CausalPolicy := thresholdPi (k - 1 - mu) (A + phi - k)

theorem thresholdPi_totalResets (r p : Nat) (h : List Bool) :
    totalResets (thresholdPi r p) h = (epochTrace r p h).resets := by
  induction h with
  | nil => rfl
  | cons y h ih =>
    cases h with
    | nil => simp [totalResets, epochTrace, reactiveGuard]
    | cons x xs =>
      rw [totalResets, ih]
      change (if reactiveGuard r p (x :: xs) (epochTrace r p (x :: xs)) then 1 else 0) + _ = _
      rw [show epochTrace r p (y :: x :: xs) =
        (if reactiveGuard r p (x :: xs) (epochTrace r p (x :: xs)) then
          ⟨(epochTrace r p (x :: xs)).resets + 1,
           (epochTrace r p (x :: xs)).prior + (epochTrace r p (x :: xs)).current, signalValue y⟩
        else ⟨(epochTrace r p (x :: xs)).resets, (epochTrace r p (x :: xs)).prior,
              (epochTrace r p (x :: xs)).current + signalValue y⟩) from rfl]
      cases reactiveGuard r p (x :: xs) (epochTrace r p (x :: xs)) <;> simp [Nat.add_comm]

theorem reactivePi_budget_inv (r p : Nat) (h : List Bool) :
    let s := epochTrace r p h
    r * s.resets ≤ s.prior ∧ (0 < s.resets → r * (s.resets - 1) ≤ p) := by
  induction h with
  | nil => simp [epochTrace]
  | cons y h ih =>
    change _ ∧ _ at ih
    simp only [epochTrace]
    split
    · rename_i hg
      simp only [reactiveGuard, decide_eq_true_eq] at hg
      rcases hg with ⟨_, hcurr, hprior⟩
      constructor
      · simp only [Nat.mul_succ]; omega
      · simp only [Nat.add_sub_cancel]; omega
    · exact ih

theorem reactivePi_budget (N k A mu phi : Nat) (hk : 2 ≤ k) (hmu : mu ≤ k - 2) :
    ∀ h, h.length ≤ N → totalResets (reactivePi k A mu phi) h ≤ 1 + (A + phi - k) / (k - 1 - mu) := by
  intro h _
  rw [reactivePi, thresholdPi_totalResets]
  have hpos : 0 < k - 1 - mu := by omega
  have hi := (reactivePi_budget_inv (k - 1 - mu) (A + phi - k) h).2
  by_cases hpositive : 0 < (epochTrace (k - 1 - mu) (A + phi - k) h).resets
  · have hh := hi hpositive
    rw [Nat.mul_comm] at hh
    have hd := (Nat.le_div_iff_mul_le hpos).mpr hh
    omega
  · have hz : (epochTrace (k - 1 - mu) (A + phi - k) h).resets = 0 := by omega
    rw [hz]
    exact Nat.zero_le _

def Accounted (k A mu phi : Nat) (h : List Bool) (u a fn fp : Nat) : Prop :=
  let s := epochTrace (k - 1 - mu) (A + phi - k) h
  u < k ∧ a ≤ A ∧ fn ≤ mu ∧ fp ≤ phi ∧
  s.prior + s.current ≤ a + fp ∧ s.prior + u ≤ a + fp ∧ u ≤ s.current + fn ∧
  (h = [] → u = 0)

theorem accounted_step (k A mu phi : Nat) (hk : 2 ≤ k) (hAk : k ≤ A)
    (h : List Bool) (u a fn fp : Nat) (y : Bool) (x fneg fpos : Nat)
    (hd : x ≤ 1) (hY : signalValue y + fneg = x + fpos)
    (ha : a + x ≤ A) (hfn : fn + fneg ≤ mu) (hfp : fp + fpos ≤ phi)
    (hi : Accounted k A mu phi h u a fn fp) :
    Accounted k A mu phi (y :: h)
      ((if h != [] && reactivePi k A mu phi h then 0 else u) + x)
      (a+x) (fn+fneg) (fp+fpos) := by
  have hguard : (h != [] && reactivePi k A mu phi h) = reactivePi k A mu phi h := by
    cases h <;> simp [reactivePi, thresholdPi, reactiveGuard]
  rw [hguard]
  unfold Accounted at hi ⊢
  simp only [epochTrace, reactivePi, thresholdPi]
  let s := epochTrace (k - 1 - mu) (A + phi - k) h
  rcases hi with ⟨hu, _, _, _, hcount, hprior, hcurr, hemp⟩
  change u < k at hu
  by_cases ht : reactiveGuard (k - 1 - mu) (A + phi - k) h s = true
  · have hcase : reactiveGuard (k - 1 - mu) (A + phi - k) h
        (epochTrace (k - 1 - mu) (A + phi - k) h) = true := ht
    simp only [hcase, ↓reduceIte, Nat.zero_add, List.cons_ne_nil, false_implies, and_true]
    exact ⟨by omega, ha, hfn, hfp, by omega, by omega, by omega⟩
  · have hb : reactiveGuard (k - 1 - mu) (A + phi - k) h s = false := by
      cases hB : reactiveGuard (k - 1 - mu) (A + phi - k) h s
      · rfl
      · exact False.elim (ht hB)
    have hnot : ¬ (h ≠ [] ∧
        k - 1 - mu ≤ (epochTrace (k - 1 - mu) (A + phi - k) h).current ∧
        (epochTrace (k - 1 - mu) (A + phi - k) h).prior ≤ A + phi - k) := by
      simpa [s, reactiveGuard, decide_eq_false_iff_not] using hb
    have hs : u + x < k := by
      by_cases good : u + x < k
      · exact good
      · exact False.elim (hnot ⟨by intro hh; have := hemp hh; omega, by omega, by omega⟩)
    have hcase : reactiveGuard (k - 1 - mu) (A + phi - k) h
        (epochTrace (k - 1 - mu) (A + phi - k) h) = false := hb
    simp only [hcase, Bool.false_eq_true, ↓reduceIte, List.cons_ne_nil, false_implies, and_true]
    exact ⟨hs, ha, hfn, hfp, by omega, by omega, by omega⟩

theorem reactivePi_safe (N k A mu phi : Nat) (hk : 2 ≤ k) (hAk : k ≤ A) :
    PolicySafe (reactivePi k A mu phi) N k A mu phi := by
  have hInv : ∀ h u a fn fp, Reachable (reactivePi k A mu phi) A mu phi h u a fn fp →
      Accounted k A mu phi h u a fn fp := by
    intro h u a fn fp hReach
    induction hReach with
    | start => simp [Accounted, epochTrace]; omega
    | step_true_fp h u a fn fp hb _ ih =>
      have ⟨_, ha, hn, _, _⟩ := ih
      simpa using accounted_step k A mu phi hk hAk h u a fn fp true 0 0 1
        (by decide) (by decide) (by simpa using ha) (by simpa using hn) hb ih
    | step_true_real h u a fn fp hb _ ih =>
      have ⟨_, _, hn, hp, _⟩ := ih
      simpa using accounted_step k A mu phi hk hAk h u a fn fp true 1 0 0
        (by decide) (by decide) hb (by simpa using hn) (by simpa using hp) ih
    | step_false_keep h u a fn fp _ ih =>
      have ⟨_, ha, hn, hp, _⟩ := ih
      simpa using accounted_step k A mu phi hk hAk h u a fn fp false 0 0 0
        (by decide) (by decide) (by simpa using ha) (by simpa using hn) (by simpa using hp) ih
    | step_false_fn h u a fn fp ha hn _ ih =>
      have ⟨_, _, _, hp, _⟩ := ih
      simpa using accounted_step k A mu phi hk hAk h u a fn fp false 1 1 0
        (by decide) (by decide) ha hn (by simpa using hp) ih
  intro h u a fn fp _ hReach
  exact (hInv h u a fn fp hReach).1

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
      ((target = 0 ∧ out.2 = []) ∨ (0 < target ∧ out.2 ≠ [] ∧ pi out.2 = true ∧ target - 1 ≤ totalResets pi out.2)) ∧
      (∃ u, Reachable pi A mu phi out.2 u
        (countTrue out.2 - min (countTrue out.2) phi) 0 (min (countTrue out.2) phi))) ∧
    (out.1 = false → out.2.length < N ∧ out.2 ≠ [] ∧ pi out.2 = false ∧
      ∃ a fn fp, Reachable pi A mu phi out.2 (k - 1) a fn fp ∧ a + 1 ≤ A ∧ fn ≤ mu ∧ fp ≤ phi) := by
  induction rem generalizing done hist with
  | zero =>
    simp only [simRounds, Nat.add_zero] at hdone_eq ⊢
    subst hdone_eq
    exact ⟨fun _ => ⟨hlen, hreset_cnt, hreach⟩, fun h => by contradiction⟩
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

def Play (pi : CausalPolicy) (N A mu phi : Nat) (h : List Bool) : Prop :=
  h.length = N ∧ ∃ u a fn fp, Reachable pi A mu phi h u a fn fp

def AttainsValue (N k A mu phi v : Nat) : Prop :=
  (∃ pi, PolicySafe pi N k A mu phi ∧ ∀ h, Play pi N A mu phi h → totalResets pi h ≤ v) ∧
  (∀ pi, PolicySafe pi N k A mu phi →
    ∃ h, Play pi N A mu phi h ∧ v ≤ totalResets pi h)

theorem idle_extension (pi : CausalPolicy) (A mu phi : Nat) (h : List Bool)
    (u a fn fp : Nat) (hr : Reachable pi A mu phi h u a fn fp) (extra : Nat) :
    ∃ full, Play pi (h.length + extra) A mu phi full ∧ totalResets pi h ≤ totalResets pi full := by
  induction extra generalizing h u with
  | zero => exact ⟨h, ⟨by simp, u, a, fn, fp, hr⟩, Nat.le_refl _⟩
  | succ n ih =>
    obtain ⟨full, ⟨hlen, hw⟩, hcost⟩ :=
      ih (false :: h) _ (Reachable.step_false_keep _ _ _ _ _ hr)
    exact ⟨full, ⟨by simp at hlen; omega, hw⟩,
      Nat.le_trans (totalResets_cons_le pi false h) hcost⟩

theorem reactive_forcing_lower_bound (pi : CausalPolicy) (N k A mu phi : Nat)
    (hk : 2 ≤ k) (hN : 1 ≤ N) (hAk : k ≤ A) (hmu : mu ≤ k - 2) :
    let cStatic := (N - 1) / (k - 1)
    let jCap := 1 + (A + phi - k) / (k - 1 - mu)
    let target := min cStatic jCap
    ∃ h : List Bool,
      (h.length ≤ N ∧ target ≤ totalResets pi h ∧ ∃ u a fn fp, Reachable pi A mu phi h u a fn fp) ∨
      (h.length < N ∧ h ≠ [] ∧ pi h = false ∧
        ∃ a fn fp, Reachable pi A mu phi h (k - 1) a fn fp ∧ a + 1 ≤ A ∧ fn ≤ mu ∧ fp ≤ phi) := by
  intro cStatic jCap target
  by_cases ht0 : target = 0
  · refine ⟨[], Or.inl ⟨by simp, by omega, 0, 0, 0, 0, Reachable.start⟩⟩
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
    · rcases hs_true hout with ⟨hlen, hcases, hu, hReach⟩
      rcases hcases with ⟨htz, _⟩ | ⟨_, hne, hpi, htr⟩
      · omega
      · refine ⟨false :: (simRounds pi k (k - 1 - mu) target []).2, Or.inl ⟨?_, ?_, _, _, _, _, Reachable.step_false_keep _ _ _ _ _ hReach⟩⟩
        · simp only [List.length_cons]; omega
        · have hinc := totalResets_cons_reset pi false _ hne hpi; omega

/-- Full two-sided finite-horizon optimality across ALL horizons `N >= 2`:
    combines explicit constructive upper bound (`staticPi` or `reactivePi`) with
    forcing lower bound proving `OPT = min(C_static, J)` without needing `N >= k*J`. -/
theorem reactive_exact_optimality_all_horizons (N k A mu phi : Nat)
    (hk : 2 ≤ k) (hN : 1 ≤ N) (hAk : k ≤ A) (hmu : mu ≤ k - 2) :
    let cStatic := (N - 1) / (k - 1)
    let jCap := 1 + (A + phi - k) / (k - 1 - mu)
    let opt := min cStatic jCap
    (∃ pi : CausalPolicy, PolicySafe pi N k A mu phi ∧ ∀ h, h.length ≤ N → totalResets pi h ≤ opt) ∧
    (∀ pi : CausalPolicy, PolicySafe pi N k A mu phi →
      ∃ h, Play pi N A mu phi h ∧ opt ≤ totalResets pi h) := by
  intro cStatic jCap opt
  constructor
  · by_cases hle : cStatic ≤ jCap
    · refine ⟨staticPi k, staticPi_safe N k A mu phi hk, ?_⟩
      intro h hlen
      have hb := staticPi_budget N k hk h hlen
      have : opt = cStatic := Nat.min_eq_left hle
      omega
    · refine ⟨reactivePi k A mu phi, reactivePi_safe N k A mu phi hk hAk, ?_⟩
      intro h hlen
      have hb := reactivePi_budget N k A mu phi hk hmu h hlen
      have : opt = jCap := Nat.min_eq_right (by omega)
      omega
  · intro pi hsafe
    rcases reactive_forcing_lower_bound pi N k A mu phi hk hN hAk hmu with ⟨h, hl | hr⟩
    · rcases hl with ⟨hlen, hcost, u, a, fn, fp, hReach⟩
      obtain ⟨full, hfull, hmono⟩ := idle_extension pi A mu phi h u a fn fp hReach (N - h.length)
      have hsize : h.length + (N - h.length) = N := by omega
      rw [hsize] at hfull
      exact ⟨full, hfull, by omega⟩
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
  dsimp [n, q, R, S, W]
  refine ⟨by omega, by omega, by omega, ?_⟩
  intro m_out hm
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
  dsimp [n, q, R, S, offTotal]
  refine ⟨by omega, by omega, by omega, ?_⟩
  intro m_out m_all ha hb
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
  dsimp [cheapAvail, cheapTaken, expTaken]
  have ht : tau = 1 ∨ tau = 2 ∨ tau = 3 := by omega
  rcases ht with rfl | rfl | rfl
  · simp [Nat.min_def, Nat.add_comm]
  · simp [Nat.min_def]; omega
  · simp [Nat.min_def]; omega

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

theorem indep_set_realizable_step_refresh (N ePrev eCur : Nat) (heP : ePrev ≤ 1) (_heC : eCur ≤ 1)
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

def paidReset (pi : CausalPolicy) (h : List Bool) : Bool := h != [] && pi h

theorem reset_count_step (pi : CausalPolicy) (h : List Bool) (y : Bool) :
    totalResets pi (y :: h) = (if paidReset pi h then 1 else 0) + totalResets pi h := by
  cases h <;> simp [paidReset, totalResets]

theorem silent_idle (pi : CausalPolicy) (A mu phi t : Nat) :
    Reachable pi A mu phi (List.replicate t false) 0 0 0 0 := by
  induction t with
  | zero => exact Reachable.start
  | succ t ih =>
    have hn := Reachable.step_false_keep _ _ _ _ _ ih
    simpa [List.replicate_succ, ite_self] using hn

def silentStreak (pi : CausalPolicy) : Nat → Nat
  | 0 => 0
  | t + 1 => if paidReset pi (List.replicate t false) then 1 else silentStreak pi t + 1

theorem silent_bound (pi : CausalPolicy) (N k A mu phi : Nat)
    (hk : 2 ≤ k) (hA : k ≤ A) (hm : k - 1 ≤ mu)
    (safe : PolicySafe pi N k A mu phi) (t : Nat) (ht : t ≤ N) :
    silentStreak pi t ≤ k - 1 ∧
    Reachable pi A mu phi (List.replicate t false)
      (silentStreak pi t) (silentStreak pi t) (silentStreak pi t) 0 := by
  induction t with
  | zero => exact ⟨Nat.zero_le _, Reachable.start⟩
  | succ t ih =>
    have ⟨hs, hr⟩ := ih (by omega)
    rw [silentStreak, List.replicate_succ]
    cases hb : paidReset pi (List.replicate t false)
    · have hraw : ((List.replicate t false) != [] && pi (List.replicate t false)) = false := hb
      have hlt : silentStreak pi t + 1 < k := by
        by_cases hpart : silentStreak pi t + 1 < k
        · exact hpart
        · have ha : silentStreak pi t + 1 ≤ A := by omega
          have hn := Reachable.step_true_real _ _ _ _ _ ha hr
          simp only [hraw, Bool.false_eq_true, ↓reduceIte] at hn
          have hbad := safe _ _ _ _ _ (by simp; omega) hn
          omega
      have ha : silentStreak pi t + 1 ≤ A := by omega
      have hmiss : silentStreak pi t + 1 ≤ mu := by omega
      have hn := Reachable.step_false_fn _ _ _ _ _ ha hmiss hr
      simp only [hraw, Bool.false_eq_true, ↓reduceIte] at hn
      simp only [Bool.false_eq_true, ↓reduceIte]
      exact ⟨by omega, hn⟩
    · have hraw : ((List.replicate t false) != [] && pi (List.replicate t false)) = true := hb
      have ha : 0 + 1 ≤ A := by omega
      have hmiss : 0 + 1 ≤ mu := by omega
      have hn := Reachable.step_false_fn _ _ _ _ _ ha hmiss (silent_idle pi A mu phi t)
      simp only [hraw, ↓reduceIte]
      simpa [hraw] using And.intro (show 1 ≤ k - 1 by omega) hn

theorem silent_length (pi : CausalPolicy) (k t : Nat)
    (bound : ∀ i, i ≤ t → silentStreak pi i ≤ k - 1) :
    t ≤ totalResets pi (List.replicate t false) * (k - 1) + silentStreak pi t := by
  induction t with
  | zero => exact Nat.zero_le _
  | succ t ih =>
    have hi := ih (fun i hi => bound i (by omega))
    have hs := bound t (by omega)
    rw [List.replicate_succ, reset_count_step, silentStreak]
    cases paidReset pi (List.replicate t false)
    · simp only [Bool.false_eq_true, ↓reduceIte, Nat.zero_add]
      omega
    · simp only [↓reduceIte, Nat.add_mul, Nat.one_mul]
      omega

theorem silent_attains (N k A mu phi : Nat) (hk : 2 ≤ k) (hA : k ≤ A) (hm : k - 1 ≤ mu) :
    AttainsValue N k A mu phi ((N - 1) / (k - 1)) := by
  constructor
  · exact ⟨staticPi k, staticPi_safe N k A mu phi hk,
      fun h play => staticPi_budget N k hk h (by simp [play.1])⟩
  · intro pi safe
    refine ⟨List.replicate N false, ⟨by simp, 0, 0, 0, 0, silent_idle pi A mu phi N⟩, ?_⟩
    have hb := fun t ht => (silent_bound pi N k A mu phi hk hA hm safe t ht).1
    have hl := silent_length pi k N hb
    have hp := hb N (Nat.le_refl _)
    have hpos : 0 < k - 1 := by omega
    have hs : (N - 1) < (totalResets pi (List.replicate N false) + 1) * (k - 1) := by
      rw [Nat.add_mul, Nat.one_mul]
      omega
    have hd := (Nat.div_lt_iff_lt_mul hpos).2 hs
    omega

def minimaxValue (N k A mu phi : Nat) : Nat :=
  if A < k then 0 else
  if k - 1 ≤ mu then (N - 1) / (k - 1) else
  min ((N - 1) / (k - 1)) (1 + (A + phi - k) / (k - 1 - mu))

theorem theorem13g (N k A mu phi : Nat) (hk : 2 ≤ k) (hN : 1 ≤ N) :
    AttainsValue N k A mu phi (minimaxValue N k A mu phi) := by
  unfold minimaxValue
  split
  · rename_i h
    have ⟨safe, cost⟩ := neverResetPi_safe_lt_k N k A mu phi h
    exact ⟨⟨neverResetPi, safe, fun h _ => by simp [cost]⟩,
      fun pi _ => ⟨List.replicate N false, ⟨by simp, 0, 0, 0, 0, silent_idle pi A mu phi N⟩,
        Nat.zero_le _⟩⟩
  · rename_i hA
    split
    · rename_i hm
      exact silent_attains N k A mu phi hk (by omega) hm
    · rename_i hm
      have ⟨⟨pi, safe, upper⟩, lower⟩ :=
        reactive_exact_optimality_all_horizons N k A mu phi hk hN (by omega) (by omega)
      exact ⟨⟨pi, safe, fun h play => upper h (by simp [play.1])⟩, lower⟩

theorem strict_tail_index (ages : List Nat) (j : Nat) :
    sufCount ages (j + 1) = (ages.filter fun age => decide (j < age)).length := by
  have hPred : (fun age : Nat => decide (j < age)) = (fun age : Nat => decide (j + 1 ≤ age)) := by
    funext a
    congr
  simp [sufCount, ← hPred]

theorem clip_advance (cap age : Nat) :
    min cap (min cap age + 1) = min cap (age + 1) := by
  by_cases h : cap ≤ age
  · rw [Nat.min_eq_left h, Nat.min_eq_left (by omega : cap ≤ cap + 1),
        Nat.min_eq_left (by omega : cap ≤ age + 1)]
  · rw [Nat.min_eq_right (by omega : age ≤ cap)]

theorem same_width_tail_simulation (s t : Nat → Nat) (w j : Nat)
    (hle : ∀ k, s k ≤ t k) : s j - w ≤ t j - w := by
  have := hle j
  omega

inductive Follows {State Action : Type} (step : State → Action → State → Prop) :
    State → List Action → State → Prop where
  | nil (s) : Follows step s [] s
  | cons {s a middle tail t} :
      step s a middle → Follows step middle tail t → Follows step s (a :: tail) t

theorem finite_word_simulation {State Action : Type}
    (le : State → State → Prop) (step : State → Action → State → Prop)
    (simulate : ∀ s t a t', le s t → step t a t' → ∃ s', step s a s' ∧ le s' t')
    {word t t'} (path : Follows step t word t') :
    ∀ s, le s t → ∃ s', Follows step s word s' ∧ le s' t' := by
  induction path with
  | nil t =>
    intro s h
    exact ⟨s, .nil s, h⟩
  | cons hstep hrest ih =>
    intro s hs
    obtain ⟨middle, hmove, hle⟩ := simulate _ _ _ _ hs hstep
    obtain ⟨endState, hword, hle'⟩ := ih middle hle
    exact ⟨endState, .cons hmove hword, hle'⟩

theorem follows_append {State Action : Type} {step : State → Action → State → Prop}
    {first middle last : State} {left right : List Action}
    (a : Follows step first left middle) (b : Follows step middle right last) :
    Follows step first (left ++ right) last := by
  induction a with
  | nil s => exact b
  | cons hstep hrest ih => exact .cons hstep (ih b)

def repeatWord {Action : Type} (word : List Action) : Nat → List Action
  | 0 => []
  | n + 1 => repeatWord word n ++ word

theorem repeated_word_survival {State Action : Type}
    (le : State → State → Prop) (step : State → Action → State → Prop)
    (refl : ∀ s, le s s) (trans : ∀ {s t u}, le s t → le t u → le s u)
    (simulate : ∀ s t a t', le s t → step t a t' → ∃ s', step s a s' ∧ le s' t')
    (start stop : State) (word : List Action) (witness : Follows step start word stop)
    (closure : le stop start) (n : Nat) :
    ∃ next, Follows step start (repeatWord word n) next ∧ le next start := by
  induction n with
  | zero => exact ⟨start, .nil start, refl start⟩
  | succ n ih =>
    obtain ⟨previous, priorPath, hprev⟩ := ih
    obtain ⟨next, suffix, hnext⟩ := finite_word_simulation le step simulate witness previous hprev
    exact ⟨next, follows_append priorPath suffix, trans hnext closure⟩

theorem one_layer_coverage {State Action : Type}
    (le : State → State → Prop) (step : State → Action → State → Prop)
    (trans : ∀ {s t u}, le s t → le t u → le s u)
    (simulate : ∀ s t a t', le s t → step t a t' → ∃ s', step s a s' ∧ le s' t')
    (layer next reach : State → Prop)
    (covers : ∀ t, reach t → ∃ s, layer s ∧ le s t)
    (retains : ∀ s a s', layer s → step s a s' → ∃ u, next u ∧ le u s') :
    ∀ t a t', reach t → step t a t' → ∃ u, next u ∧ le u t' := by
  intro previous action stop hreached hstep
  obtain ⟨representative, hm, hle⟩ := covers previous hreached
  obtain ⟨nxt, hs, hn⟩ := simulate _ _ _ _ hle hstep
  obtain ⟨u, hu, hul⟩ := retains _ _ _ hm hs
  exact ⟨u, hu, trans hul hn⟩

theorem modulo_no_wrap_collision (n i j : Nat) (hij : i ≤ j) (span : j - i < n)
    (collision : i % n = j % n) : i = j := by
  have hi := Nat.div_add_mod i n
  have hj := Nat.div_add_mod j n
  have hpos : 0 < n := by omega
  have hgd : i / n ≤ j / n := by
    apply (Nat.le_div_iff_mul_le hpos).2
    exact Nat.le_trans (Nat.div_mul_le_self i n) hij
  by_cases heq : i / n = j / n
  · rw [heq, collision] at hi
    omega
  · have hg : i / n + 1 ≤ j / n := by omega
    have hmul := Nat.mul_le_mul_left n hg
    rw [Nat.mul_succ] at hmul
    omega

def gapCost (M x y z : Nat) : Nat := x + y + M * z

def gapFeasible (required x y z : Nat) : Prop :=
  required ≤ y + z ∧ required ≤ x + z ∧ required ≤ x + y

theorem gap_async_lower (M x y z : Nat) (outsideLarge : 2 ≤ x + y) :
    2 ≤ gapCost M x y z := by
  unfold gapCost
  omega

theorem gap_common_lower (M x y z required : Nat) (hy : y ≤ 1)
    (hRequired : 2 ≤ required) (hCommon : gapFeasible required x y z) :
    M + 2 ≤ gapCost M x y z := by
  have ⟨h1, _, h2⟩ := hCommon
  have hz : 1 ≤ z := by omega
  have hp := Nat.mul_le_mul_left M hz
  simp only [Nat.mul_one] at hp
  unfold gapCost
  omega

theorem gap_attaining_counts (M : Nat) :
    2 ≤ 2 + 0 ∧ gapCost M 2 0 0 = 2 ∧
    gapFeasible 2 1 1 1 ∧ gapCost M 1 1 1 = M + 2 := by
  simp [gapCost, gapFeasible, Nat.add_comm]

theorem zero_cutoff_final (m b N : Nat) (hb : b ≤ m) (hN : 1 ≤ N) :
    4 * b * N + 4 * (m - b) * (N - 1) + 1 + 2 =
      4 * m * N - 4 * (m - b) + 3 := by
  have h1 : m = b + (m - b) := by omega
  have h2 : N = (N - 1) + 1 := by omega
  have hn : 4 * m * N = 4 * b * N + 4 * (m - b) * N := by
    calc
      4 * m * N = 4 * (b + (m - b)) * N := congrArg (fun x => 4 * x * N) h1
      _ = _ := by rw [Nat.mul_add, Nat.add_mul]
  have hr : 4 * (m - b) * N = 4 * (m - b) * (N - 1) + 4 * (m - b) := by
    calc
      4 * (m - b) * N = 4 * (m - b) * ((N - 1) + 1) :=
        congrArg (fun x => 4 * (m - b) * x) h2
      _ = _ := by rw [Nat.mul_add, Nat.mul_one]
  have hsub : 4 * m * N - 4 * (m - b) =
      4 * b * N + 4 * (m - b) * (N - 1) := by
    rw [hn, hr, ← Nat.add_assoc, Nat.add_sub_cancel]
  rw [hsub, Nat.add_assoc (4 * b * N + 4 * (m - b) * (N - 1)) 1 2]

def canonicalQuorum {Lane : Type} (outages : (Lane → Prop) → Prop)
    (Q : Lane → Prop) : Prop :=
  ∃ U, outages U ∧ ∀ x, ¬ U x → Q x

theorem canonical_safety_iff {Lane : Type} (outages : (Lane → Prop) → Prop) (F : Lane → Prop) :
    (∀ Q, canonicalQuorum outages Q → ∃ x, Q x ∧ ¬ F x) ↔
    ∀ U, outages U → ∃ x, ¬ U x ∧ ¬ F x := by
  constructor
  · intro safe U hU
    exact safe (fun x => ¬ U x) ⟨U, hU, fun _ hx => hx⟩
  · intro test Q hQ
    obtain ⟨U, hU, contains⟩ := hQ
    obtain ⟨x, hx, nf⟩ := test U hU
    exact ⟨x, contains x hx, nf⟩

theorem canonical_intersection_iff {Lane : Type} (outages : (Lane → Prop) → Prop)
    (F : Lane → Prop) :
    (∀ Q Q', canonicalQuorum outages Q → canonicalQuorum outages Q' →
      ∃ x, Q x ∧ Q' x ∧ ¬ F x) ↔
    ∀ U U', outages U → outages U' → ∃ x, ¬ U x ∧ ¬ U' x ∧ ¬ F x := by
  constructor
  · intro safe U U' hU hU'
    exact safe (fun x => ¬ U x) (fun x => ¬ U' x)
      ⟨U, hU, fun _ hx => hx⟩ ⟨U', hU', fun _ hx => hx⟩
  · intro test Q Q' hQ hQ'
    obtain ⟨U, hU, contains⟩ := hQ
    obtain ⟨U', hU', contains'⟩ := hQ'
    obtain ⟨x, hx, hx', nf⟩ := test U U' hU hU'
    exact ⟨x, contains x hx, contains' x hx', nf⟩

end Phase16B
