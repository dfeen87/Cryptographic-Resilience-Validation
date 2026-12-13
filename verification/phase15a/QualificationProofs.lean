import Std

/-!
# Phase 15A Formal Verification Obligations (Lean 4.19.0)

Substantive kernel-checked proofs for the strongest Phase 15A mathematical results:
1. Greedy Renewal Dominance (homogeneous one-step maintenance: oldest-first
   matching dominance, state-transition monotonicity, interval structure of
   legal batch sizes, and arbitrary finite-horizon dominance by induction).
2. Exact Finite-Horizon Reactive Optimality (`OPT = min(C_static, J)`):
   algebraic budget bounds, counterfactual feasibility, and inductive lower bound
   over deterministic causal policies (`CausalPolicy` over boolean signal transcripts).
3. Proposition A Regime-4 Integer Parity Equivalence (`G + 2H + 3P < n`).
4. Multi-Step Maintenance Necessary Thresholds (`R ≥ d` and `R ≥ 2d`) and
   Disjoint-Domain Monotone Offset Reduction Invariants.
-/

namespace Phase15A

-- =========================================================================
-- 1. Greedy Renewal Dominance (Homogeneous One-Step Maintenance)
-- =========================================================================

def nextS (n w : Nat) (s : Nat → Nat) : Nat → Nat
  | 0     => n
  | j + 1 => s j - w

def matchLe (r : Nat) (out : Nat → Nat) : Prop :=
  ∃ j, j ≤ r ∧ out j ≤ r - j

theorem oldest_dominates_match (r w : Nat) (s out : Nat → Nat)
    (hdel : ∀ j, s j ≤ out j + w)
    (hmatch : matchLe r out) :
    matchLe r (fun j => s j - w) := by
  obtain ⟨j, hj, hout⟩ := hmatch
  refine ⟨j, hj, ?_⟩
  have h1 := hdel j
  dsimp only
  omega

theorem nextS_monotone (n w1 w2 : Nat) (s1 s2 : Nat → Nat)
    (hs : ∀ j, s1 j ≤ s2 j) (hw : w2 ≤ w1) :
    ∀ j, nextS n w1 s1 j ≤ nextS n w2 s2 j := by
  intro j
  cases j with
  | zero => exact Nat.le_refl n
  | succ k =>
    simp only [nextS]
    have hk := hs k
    omega

theorem matchLe_mono_state {r : Nat} {a b : Nat → Nat}
    (hab : ∀ j, a j ≤ b j) (hb : matchLe r b) : matchLe r a := by
  obtain ⟨j, hj, hbj⟩ := hb
  exact ⟨j, hj, Nat.le_trans (hab j) hbj⟩

theorem avail_downward_closed (S w w2 : Nat) (s : Nat → Nat)
    (hle : w ≤ w2) (hw2S : w2 ≤ S)
    (hav2 : matchLe (S - w2) (fun j => s j - w2)) :
    matchLe (S - w) (fun j => s j - w) := by
  obtain ⟨j, hj, hsj⟩ := hav2
  dsimp only at hsj
  refine ⟨j, by omega, ?_⟩
  dsimp only
  omega

def legalBatch (overlap : Bool) (n R S : Nat) (s : Nat → Nat) (w : Nat) : Prop :=
  w ≤ n ∧
  (if overlap then matchLe R s else matchLe R (fun j => s j - w)) ∧
  w ≤ S ∧
  matchLe (S - w) (fun j => s j - w)

theorem legalBatch_mono_state (overlap : Bool) (n R S w : Nat) (s1 s2 : Nat → Nat)
    (hs : ∀ j, s1 j ≤ s2 j) (hleg : legalBatch overlap n R S s2 w) :
    legalBatch overlap n R S s1 w := by
  rcases hleg with ⟨hwn, hsafe, hwS, havail⟩
  refine ⟨hwn, ?_, hwS, ?_⟩
  · cases overlap with
    | true => exact matchLe_mono_state hs hsafe
    | false =>
      refine matchLe_mono_state (fun j => ?_) hsafe
      exact Nat.sub_le_sub_right (hs j) w
  · refine matchLe_mono_state (fun j => ?_) havail
    exact Nat.sub_le_sub_right (hs j) w

theorem legalBatch_interval_revoc (n R S w1 w w2 : Nat) (s : Nat → Nat)
    (h12 : w1 ≤ w) (h23 : w ≤ w2)
    (hleg1 : legalBatch false n R S s w1)
    (hleg2 : legalBatch false n R S s w2) :
    legalBatch false n R S s w := by
  rcases hleg1 with ⟨_, hsafe1, _, _⟩
  rcases hleg2 with ⟨hw2n, _, hw2S, hav2⟩
  refine ⟨Nat.le_trans h23 hw2n, ?_, Nat.le_trans h23 hw2S, ?_⟩
  · refine matchLe_mono_state (fun j => ?_) hsafe1
    exact Nat.sub_le_sub_left h12 (s j)
  · exact avail_downward_closed S w w2 s h23 hw2S hav2

theorem legalBatch_downward_overlap (n R S w w2 : Nat) (s : Nat → Nat)
    (hle : w ≤ w2) (hleg2 : legalBatch true n R S s w2) :
    legalBatch true n R S s w := by
  rcases hleg2 with ⟨hw2n, hsafe2, hw2S, hav2⟩
  exact ⟨Nat.le_trans hle hw2n, hsafe2, Nat.le_trans hle hw2S,
         avail_downward_closed S w w2 s hle hw2S hav2⟩

def isMaxLegal (overlap : Bool) (n R S : Nat) (s : Nat → Nat) (wStar : Nat) : Prop :=
  legalBatch overlap n R S s wStar ∧
  ∀ w, legalBatch overlap n R S s w → w ≤ wStar

theorem greedy_dominates_step (overlap : Bool) (n R S wStar w : Nat) (s1 s2 : Nat → Nat)
    (hs : ∀ j, s1 j ≤ s2 j)
    (hmax : isMaxLegal overlap n R S s1 wStar)
    (hleg2 : legalBatch overlap n R S s2 w) (j : Nat) :
    nextS n wStar s1 j ≤ nextS n w s2 j := by
  have hleg1 : legalBatch overlap n R S s1 w := legalBatch_mono_state overlap n R S w s1 s2 hs hleg2
  have hw : w ≤ wStar := hmax.2 w hleg1
  exact nextS_monotone n wStar w s1 s2 hs hw j

def runSeq (n : Nat) (s0 : Nat → Nat) (seq : Nat → Nat) : Nat → Nat → Nat
  | 0     => s0
  | t + 1 => nextS n (seq t) (runSeq n s0 seq t)

theorem greedy_dominates_horizon (overlap : Bool) (n R S : Nat) (s0 : Nat → Nat)
    (gSeq aSeq : Nat → Nat) (T : Nat)
    (hg : ∀ t, t < T → (∃ w, legalBatch overlap n R S (runSeq n s0 gSeq t) w) →
            isMaxLegal overlap n R S (runSeq n s0 gSeq t) (gSeq t))
    (ha : ∀ t, t < T → legalBatch overlap n R S (runSeq n s0 aSeq t) (aSeq t)) :
    (∀ t, t < T → legalBatch overlap n R S (runSeq n s0 gSeq t) (gSeq t)) ∧
    (∀ j, runSeq n s0 gSeq T j ≤ runSeq n s0 aSeq T j) := by
  induction T with
  | zero =>
    exact ⟨fun _ h => False.elim (Nat.not_lt_zero _ h), fun _ => Nat.le_refl _⟩
  | succ k ih =>
    have hg_k : ∀ t, t < k → (∃ w, legalBatch overlap n R S (runSeq n s0 gSeq t) w) →
                  isMaxLegal overlap n R S (runSeq n s0 gSeq t) (gSeq t) :=
      fun t ht => hg t (Nat.lt_succ_of_lt ht)
    have ha_k : ∀ t, t < k → legalBatch overlap n R S (runSeq n s0 aSeq t) (aSeq t) :=
      fun t ht => ha t (Nat.lt_succ_of_lt ht)
    obtain ⟨ih_leg, ih_state⟩ := ih hg_k ha_k
    have hak : legalBatch overlap n R S (runSeq n s0 aSeq k) (aSeq k) := ha k (Nat.lt_succ_self k)
    have hex : ∃ w, legalBatch overlap n R S (runSeq n s0 gSeq k) w :=
      ⟨aSeq k, legalBatch_mono_state overlap n R S (aSeq k) _ _ ih_state hak⟩
    have hmax : isMaxLegal overlap n R S (runSeq n s0 gSeq k) (gSeq k) :=
      hg k (Nat.lt_succ_self k) hex
    constructor
    · intro t ht
      rcases Nat.lt_succ_iff_lt_or_eq.mp ht with hlt | rfl
      · exact ih_leg t hlt
      · exact hmax.1
    · intro j
      exact greedy_dominates_step overlap n R S (gSeq k) (aSeq k)
              (runSeq n s0 gSeq k) (runSeq n s0 aSeq k) ih_state hmax hak j

-- =========================================================================
-- 2. Exact Finite-Horizon Reactive Optimality (`OPT = min(C_static, J)`)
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

theorem reactive_counterfactual_budget (k A mu phi target m : Nat)
    (hk : 2 ≤ k) (hAk : k ≤ A) (hmu : mu ≤ k - 2)
    (htarg : target ≤ 1 + (A + phi - k) / (k - 1 - mu))
    (hm : m ≤ target * (k - 1 - mu)) :
    (m - min m phi) + (mu + 1) ≤ A := by
  have hr_pos : 0 < k - 1 - mu := by omega
  have hJ_minus_1 : target - 1 ≤ (A + phi - k) / (k - 1 - mu) :=
    Nat.sub_le_of_le_add (by rw [Nat.add_comm]; exact htarg)
  have hmul : (target - 1) * (k - 1 - mu) ≤ A + phi - k :=
    (Nat.le_div_iff_mul_le hr_pos).mp hJ_minus_1
  have htr : target * (k - 1 - mu) ≤ A + phi - k + (k - 1 - mu) := by
    cases target with
    | zero => simp
    | succ t =>
      simp only [Nat.succ_sub_one] at hmul
      rw [Nat.succ_mul]
      omega
  have hm_bound : m ≤ A + phi - (mu + 1) := by omega
  by_cases hmp : m ≤ phi
  · rw [Nat.min_eq_left hmp]
    omega
  · have hpm : phi ≤ m := Nat.le_of_not_ge hmp
    rw [Nat.min_eq_right hpm]
    omega

theorem round_forces_reset_window (k mu r maxAlertsAllowed : Nat)
    (hr : r = k - 1 - mu) (hk : 2 ≤ k) (hmu : mu ≤ k - 2)
    (hr_le : r ≤ maxAlertsAllowed) :
    r + mu + 1 = k ∧
    (∀ prevAlerts, prevAlerts ≤ maxAlertsAllowed - r → prevAlerts + r ≤ maxAlertsAllowed) := by
  subst hr
  constructor
  · omega
  · intro prev hprev
    omega

theorem forced_resets_fit_horizon (N k target : Nat)
    (hk : 2 ≤ k) (hN : 1 ≤ N)
    (hcs : target ≤ (N - 1) / (k - 1)) :
    (k - 1) * target < N := by
  have h := (cstatic_ge_iff N k target hk hN).mp hcs
  omega

theorem static_reset_count_exact (N k : Nat) (hk : 2 ≤ k) :
    ∀ t, t < N → (t % (k - 1) + 1) ≤ k - 1 := by
  intro t _
  have hpos : 0 < k - 1 := by omega
  have hmod := Nat.mod_lt t hpos
  omega

/-- Deterministic causal policy over reverse-chronological signal transcripts (`List Bool`). -/
def CausalPolicy := List Bool → Bool

def countTrue : List Bool → Nat
  | []      => 0
  | b :: bs => (if b then 1 else 0) + countTrue bs

/-- Resets triggered strictly before steps `1 .. t` along a non-empty transcript `hist`. -/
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

/-- Counterfactual adversary state `(u, a, fn, fp)` reachable along transcript `hist` under `pi`. -/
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

/-- Advance one adversary round of at most `rem` steps from offset `idx` and transcript `hist`.
    Emits `decide (idx < r)` signals, halting as soon as `pi` chooses a reset. -/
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
  | zero =>
    simp [runRoundAux]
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
  | zero =>
    simpa [runRoundAux] using hreach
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
        rw [hct0]
        exact hkeep
      · have hilt : idx < r := of_decide_eq_true hcmp
        have hct_succ : countTrue (true :: hist) = countTrue hist + 1 := by simp [countTrue, Nat.add_comm]
        by_cases hfp : countTrue hist < phi
        · have hmin1 : min (countTrue hist) phi = countTrue hist := Nat.min_eq_left (by omega)
          have hmin2 : min (countTrue hist + 1) phi = countTrue hist + 1 := Nat.min_eq_left (by omega)
          have hstepfp := @Reachable.step_true_fp pi A mu phi hist u 0 0 (countTrue hist)
            (Nat.succ_le_of_lt hfp) (by rw [hmin1, Nat.sub_self] at hu; exact hu)
          refine ⟨(if hist != [] && pi hist then 0 else u), ?_⟩
          rw [hct_succ, hmin2, Nat.sub_self]
          exact hstepfp
        · have hge : phi ≤ countTrue hist := Nat.le_of_not_lt hfp
          have hmin1 : min (countTrue hist) phi = phi := Nat.min_eq_right hge
          have hmin2 : min (countTrue hist + 1) phi = phi := Nat.min_eq_right (by omega)
          have hr_pos : 1 ≤ r - idx := by omega
          have ha1 : (countTrue hist - phi) + 1 ≤ A := by omega
          have hsub1 : countTrue hist + 1 - phi = (countTrue hist - phi) + 1 := by omega
          have hstepreal := Reachable.step_true_real hist u (countTrue hist - phi) 0 phi ha1
            (by rw [hmin1] at hu; exact hu)
          refine ⟨(if hist != [] && pi hist then 0 else u) + 1, ?_⟩
          rw [hct_succ, hmin2, hsub1]
          exact hstepreal
    split
    · exact hstep
    · refine ih (idx + 1) ((decide (idx < r)) :: hist) hstep ?_
      by_cases hlt : idx < r
      · have hdec : decide (idx < r) = true := decide_eq_true hlt
        have hct_t : countTrue (decide (idx < r) :: hist) = countTrue hist + 1 := by
          simp [countTrue, hdec, Nat.add_comm]
        rw [hct_t]
        omega
      · have hdec : decide (idx < r) = false := decide_eq_false hlt
        have hct_f : countTrue (decide (idx < r) :: hist) = countTrue hist := by
          simp [countTrue, hdec]
        rw [hct_f]
        omega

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
      · exfalso
        have hrem_eq := hrem_u hz
        omega
      · omega
    have hrem0 : ¬ (idx < r) := by
      by_cases hlt : idx < r
      · exfalso
        simp only [hlt, ↓reduceIte] at hrem_fn
        omega
      · exact hlt
    simp only [hrem0, ↓reduceIte, Nat.add_zero] at hrem_fn
    rcases hmid hidx_pos with ⟨hne, hpi⟩
    have hu_eq : u = k - 1 := by
      have := hrem_u_pos hidx_pos
      omega
    subst hu_eq
    exact ⟨hne, hpi, a, fn, hreach, by omega, by omega⟩
  | succ m ih =>
    by_cases hpi : pi (decide (idx < r) :: hist) = true
    · simp only [runRoundAux, hpi, ↓reduceIte] at hfail
      contradiction
    · have hpi_f : pi (decide (idx < r) :: hist) = false := Bool.eq_false_iff.mpr hpi
      simp only [runRoundAux, hpi_f, Bool.false_eq_true, ↓reduceIte] at hfail ⊢
      have huStart : (if hist != [] && pi hist then 0 else u) = if idx = 0 then 0 else u := by
        by_cases hz : idx = 0
        · simp only [hz, ↓reduceIte]
          rcases hstart hz with rfl | hp
          · cases hreach
            simp
          · cases hist with
            | nil => cases hreach; simp
            | cons x xs => simp [hp]
        · have hpos : 0 < idx := by omega
          rcases hmid hpos with ⟨hne, hpf⟩
          have hne_b : (hist != []) = true := by
            cases hist
            · contradiction
            · simp
          simp [hz, hne_b, hpf]
      by_cases hlt : idx < r
      · simp only [hlt, ↓reduceIte] at hrem_fn
        have hstep := Reachable.step_true_real hist u a fn fp (by omega) hreach
        rw [huStart] at hstep
        have hu'_eq : (if idx = 0 then 0 else u) + 1 + m = k - 1 := by
          by_cases hz : idx = 0
          · simp [hz]; have := hrem_u hz; omega
          · have hpos : 0 < idx := by omega
            have := hrem_u_pos hpos
            simp [hz]; omega
        have hcond : if idx + 1 < r then fn = 0 ∧ (r - (idx + 1)) + mu = m else fn + m = mu := by
          split <;> omega
        exact ih (idx + 1) ((decide (idx < r)) :: hist)
          ((if idx = 0 then 0 else u) + 1) (a + 1) fn
          (by simpa [decide_eq_true hlt] using hstep)
          hfail
          (fun h => by omega)
          (fun _ => ⟨by simp, by simpa using hpi_f⟩)
          (fun h => by omega)
          (fun _ => hu'_eq)
          hcond
          (by omega)
      · simp only [hlt, ↓reduceIte] at hrem_fn
        have hstep := Reachable.step_false_fn hist u a fn fp (by omega) (by omega) hreach
        rw [huStart] at hstep
        have hu'_eq : (if idx = 0 then 0 else u) + 1 + m = k - 1 := by
          by_cases hz : idx = 0
          · simp [hz]; have := hrem_u hz; omega
          · have hpos : 0 < idx := by omega
            have := hrem_u_pos hpos
            simp [hz]; omega
        have hlt_next : ¬ (idx + 1 < r) := by omega
        have hcond : if idx + 1 < r then fn + 1 = 0 ∧ (r - (idx + 1)) + mu = m else (fn + 1) + m = mu := by
          simp [hlt_next]; omega
        exact ih (idx + 1) ((decide (idx < r)) :: hist)
          ((if idx = 0 then 0 else u) + 1) (a + 1) (fn + 1)
          (by simpa [decide_eq_false hlt] using hstep)
          hfail
          (fun h => by omega)
          (fun _ => ⟨by simp, by simpa using hpi_f⟩)
          (fun h => by omega)
          (fun _ => hu'_eq)
          hcond
          (by omega)

/-- Multi-round adversary simulation running up to `remRounds` forced rounds against `pi`.
    Returns `(survivedAllResets, finalHist)`. -/
def simRounds (pi : CausalPolicy) (k r : Nat) : Nat → List Bool → Bool × List Bool
  | 0, hist => (true, hist)
  | rem + 1, hist =>
    let res := runRoundAux pi r (k - 1) 0 hist
    if res.1 then
      simRounds pi k r rem res.2.1
    else
      (false, res.2.1)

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
        rw [hct_eq, Nat.succ_mul]
        omega
      have hrc1 : (done + 1 = 0 ∧ (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).2.1 = []) ∨
          (0 < done + 1 ∧ (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).2.1 ≠ [] ∧
            pi (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).2.1 = true ∧
            (done + 1) - 1 ≤ totalResets pi (runRoundAux pi (k - 1 - mu) (k - 1) 0 hist).2.1) := by
        right
        refine ⟨by omega, hne1, hpi1, ?_⟩
        rcases hreset_cnt with ⟨hd0, rfl⟩ | ⟨hdpos, hne0, hpi0, htr0⟩
        · simp [hd0]
        · have hinc := hres_inc hne0 hpi0 hrem_pos
          omega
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

/-- Every deterministic causal policy on horizon `N` either incurs at least `min(C_static, J)`
    resets on a valid transcript of length `≤ N` or leaves an unreset breach state reachable
    before horizon expiration. -/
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
    have hN_fit : (k - 1) * target < N := forced_resets_fit_horizon N k target hk (by omega) hcs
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
        · simp only [List.length_cons]
          omega
        · have hinc := totalResets_cons_reset pi false _ hne hpi
          omega

-- =========================================================================
-- 3. Proposition A Regime-4 Integer Parity Equivalence (`G + 2H + 3P < n`)
-- =========================================================================

theorem propA_regime4_exact (n G H P : Nat) :
    (∃ q, 1 ≤ q ∧ q ≤ n ∧ G + P < q ∧ 2 * q > n + G + P ∧ q + H + P ≤ n) ↔
    G + 2 * H + 3 * P < n := by
  constructor
  · rintro ⟨q, _, _, _, h2q, hqHP⟩
    omega
  · intro hsum
    refine ⟨n - H - P, ?_, ?_, ?_, ?_, ?_⟩ <;> omega

-- =========================================================================
-- 4. Multi-Step Thresholds (`R ≥ d`, `R ≥ 2d`) & Async Reduction Invariants
-- =========================================================================

theorem multistep_revoc_min_R (n d R S W : Nat) (hSn : S < n)
    (hRm : min (n - W) d ≤ R) (hSm : W + min (n - W) d ≤ S) :
    d ≤ R := by
  have hle : d ≤ n - W := by
    by_cases hlt : n - W < d
    · exfalso
      have : min (n - W) d = n - W := Nat.min_eq_left (by omega)
      rw [this] at hSm
      omega
    · omega
  have : min (n - W) d = d := Nat.min_eq_right hle
  rw [this] at hRm
  exact hRm

def prefixSum (w : Nat → Nat) : Nat → Nat
  | 0     => 0
  | n + 1 => prefixSum w n + w n

theorem prefixSum_mono (w : Nat → Nat) {a b : Nat} (hab : a ≤ b) :
    prefixSum w a ≤ prefixSum w b := by
  induction b with
  | zero =>
    have ha0 : a = 0 := by omega
    subst ha0
    exact Nat.le_refl _
  | succ k ih =>
    by_cases hlt : a ≤ k
    · have := ih hlt
      simp only [prefixSum]
      omega
    · have heq : a = k + 1 := by omega
      subst heq
      exact Nat.le_refl _

/-- Hall bottleneck formulation over right-closed intervals in `{0, ..., t}`:
    at least one cutoff `j ≤ t + 1` leaves empty unmatched capacity `cntBefore j + (t + 1 - j) ≤ limit`. -/
def intervalMatchLe (t limit : Nat) (cntBefore : Nat → Nat) : Prop :=
  ∃ j, j ≤ t + 1 ∧ cntBefore j + (t + 1 - j) ≤ limit

theorem multistep_overlap_min_R (n d R S : Nat) (w : Nat → Nat)
    (hd : 1 ≤ d) (hRn : R < n) (hSn : S < n)
    (hall_R : intervalMatchLe R R (fun j =>
      if R < d then (if j = 0 then 0 else n)
      else if j = 0 then 0
      else if j ≤ d then n - prefixSum w (R - d + 1)
      else n - (prefixSum w (R - d + 1) - prefixSum w (j - d))))
    (hstep_dm1 : ∀ _ : d ≤ R,
      prefixSum w d + d ≤ S)
    (hstep_on : ∀ u, u ≤ R - d → d ≤ R →
      ∃ j off_ud cntGe_j,
        j ≤ u + d + 1 ∧
        (off_ud + (n - off_ud - cntGe_j) + (u + d + 1 - j) ≤ S) ∧
        (prefixSum w (R - d + 1) - prefixSum w (u + 1) ≤ off_ud) ∧
        (j = 0 → cntGe_j = n - off_ud) ∧
        (1 ≤ j ∧ j ≤ d → cntGe_j ≤ prefixSum w (u + 1)) ∧
        (d + 1 ≤ j → cntGe_j ≤ prefixSum w (u + 1) - prefixSum w (j - d))) :
    2 * d ≤ R := by
  by_cases h2d : 2 * d ≤ R
  · exact h2d
  · exfalso
    by_cases hRd : R < d
    · rcases hall_R with ⟨j, hjR, hcnt⟩
      simp only [hRd, ↓reduceIte] at hcnt
      cases j with
      | zero => simp at hcnt; omega
      | succ j' =>
        simp only [Nat.succ_ne_zero, ↓reduceIte] at hcnt
        omega
    · have hdR : d ≤ R := Nat.le_of_not_lt hRd
      have hT_lt : R - d < d := by omega
      have hsum_d := hstep_dm1 hdR
      have hsum_T_le_d : prefixSum w (R - d + 1) ≤ prefixSum w d := prefixSum_mono w (by omega)
      have hW_T_bnd : prefixSum w (R - d + 1) ≤ n - d - 1 := by omega
      rcases hall_R with ⟨jR, hjR_le, hcntR⟩
      simp only [hRd, ↓reduceIte] at hcntR
      have hjR_pos : 0 < jR := by
        by_cases hz : jR = 0
        · exfalso; subst hz; simp at hcntR; omega
        · omega
      have hnot_jd : ¬ (jR ≤ d) := by
        intro hjd
        have hne0 : jR ≠ 0 := by omega
        simp only [hne0, ↓reduceIte, hjd] at hcntR
        omega
      let u0 := jR - (d + 1)
      have hu0_le_T : u0 ≤ R - d := by omega
      have hne0 : jR ≠ 0 := by omega
      have htail_u0 : n - (prefixSum w (R - d + 1) - prefixSum w (u0 + 1)) ≤ u0 + d := by
        simp only [hne0, ↓reduceIte, hnot_jd] at hcntR
        have : jR - d = u0 + 1 := by omega
        rw [this] at hcntR
        have hjR_eq : jR = u0 + d + 1 := by omega
        rw [hjR_eq] at hcntR
        change n - (prefixSum w (R - d + 1) - prefixSum w (u0 + 1)) +
               (R + 1 - (u0 + d + 1)) ≤ R at hcntR
        omega
      have hstep_down : ∀ u, u ≤ R - d →
          n - (prefixSum w (R - d + 1) - prefixSum w (u + 1)) ≤ u + d →
          ∃ v, v < u ∧ v ≤ R - d ∧ n - (prefixSum w (R - d + 1) - prefixSum w (v + 1)) ≤ v + d := by
        intro u huT htail
        rcases hstep_on u huT hdR with ⟨j, off_ud, cntGe, hj_le, hS_bnd, hWoff, hj0, hj_low, hj_hi⟩
        have hsum_u_le_T : prefixSum w (u + 1) ≤ prefixSum w (R - d + 1) :=
          prefixSum_mono w (by omega)
        by_cases hjz : j = 0
        · exfalso
          have hge := hj0 hjz
          rw [hjz, hge, Nat.sub_self] at hS_bnd
          omega
        · by_cases hjlow : j ≤ d
          · exfalso
            have hc := hj_low ⟨by omega, hjlow⟩
            have hsum_u1_le_d : prefixSum w (u + 1) ≤ prefixSum w d :=
              prefixSum_mono w (by omega)
            have hsub_on : n - cntGe ≤ off_ud + (n - off_ud - cntGe) := by omega
            have hcnt_lb : u + 2 ≤ cntGe := by omega
            omega
          · have hjd1 : d + 1 ≤ j := by omega
            have hc := hj_hi hjd1
            have hj_le_ud : j ≤ u + d := by
              by_cases hge : u + d + 1 ≤ j
              · exfalso
                have hjeq : j = u + d + 1 := by omega
                have hjdeq : j - d = u + 1 := by omega
                rw [hjdeq, Nat.sub_self] at hc
                have hsub_on : n - cntGe ≤ off_ud + (n - off_ud - cntGe) := by omega
                omega
              · omega
            let v := j - (d + 1)
            have hv_lt_u : v < u := by omega
            have hv_le_T : v ≤ R - d := by omega
            have hjdeq : j - d = v + 1 := by omega
            rw [hjdeq] at hc
            have hsum_v_le_u : prefixSum w (v + 1) ≤ prefixSum w (u + 1) :=
              prefixSum_mono w (by omega)
            have hsub_on : n - cntGe ≤ off_ud + (n - off_ud - cntGe) := by omega
            have hc_lb : (u + d + 1 - j) + 1 ≤ cntGe := by omega
            have hnext : n - (prefixSum w (R - d + 1) - prefixSum w (v + 1)) ≤ v + d := by
              omega
            exact ⟨v, hv_lt_u, hv_le_T, hnext⟩
      have hstrong : ∀ bound u, u ≤ bound → u ≤ R - d →
          n - (prefixSum w (R - d + 1) - prefixSum w (u + 1)) ≤ u + d →
          False := by
        intro bound
        induction bound with
        | zero =>
          intro u hu0 huT htail
          rcases hstep_down u huT htail with ⟨v, hv_lt, _, _⟩
          omega
        | succ b ih =>
          intro u hub huT htail
          rcases hstep_down u huT htail with ⟨v, hv_lt, hvT, hnext⟩
          exact ih v (by omega) hvT hnext
      exact hstrong u0 u0 (Nat.le_refl _) hu0_le_T htail_u0

/-- Exact algebraic equivalence for the strong co-NP-completeness Independent Set gadget:
    an adversary chooses `b` domains `B` (`m - b` remaining healthy domains); edge `j - 1` permits breach
    threshold `q = 4*m*N - 4*(m - b) + 3` iff at least one endpoint lies outside `B`. -/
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

theorem offset_gadget_monotone (DB sSum nd1 nd2 cTail q : Nat)
    (hle : nd1 ≤ nd2)
    (hsafe1 : DB + (sSum - nd1 + cTail) < q)
    (hnd : nd2 ≤ sSum) :
    DB + (sSum - nd2 + cTail) < q := by
  omega

end Phase15A

#print axioms Phase15A.oldest_dominates_match
#print axioms Phase15A.nextS_monotone
#print axioms Phase15A.matchLe_mono_state
#print axioms Phase15A.avail_downward_closed
#print axioms Phase15A.legalBatch_mono_state
#print axioms Phase15A.legalBatch_interval_revoc
#print axioms Phase15A.legalBatch_downward_overlap
#print axioms Phase15A.greedy_dominates_step
#print axioms Phase15A.greedy_dominates_horizon
#print axioms Phase15A.cstatic_ge_iff
#print axioms Phase15A.reactive_counterfactual_budget
#print axioms Phase15A.round_forces_reset_window
#print axioms Phase15A.forced_resets_fit_horizon
#print axioms Phase15A.static_reset_count_exact
#print axioms Phase15A.totalResets_cons_le
#print axioms Phase15A.totalResets_cons_reset
#print axioms Phase15A.runRoundAux_props
#print axioms Phase15A.runRoundAux_ok_trace
#print axioms Phase15A.runRoundAux_fail_trace
#print axioms Phase15A.simRounds_spec
#print axioms Phase15A.reactive_forcing_lower_bound
#print axioms Phase15A.propA_regime4_exact
#print axioms Phase15A.multistep_revoc_min_R
#print axioms Phase15A.prefixSum_mono
#print axioms Phase15A.multistep_overlap_min_R
#print axioms Phase15A.indep_set_reduction_exact
#print axioms Phase15A.offset_gadget_monotone

