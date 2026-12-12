import Std

/-! Conditional mathematical proof cores for CRV, not a refinement of Python.
Reach is the already reflexive-transitive relation D*. Candidate lists are
duplicate-free, so their length is initiating-root cardinality. -/
set_option autoImplicit false
set_option warningAsError true

namespace CRV

universe u v w
def Closure {R : Type u} (reach : R → R → Prop) (F : R → Prop) (r : R) : Prop :=
  ∃ f, F f ∧ reach f r

def Blast {R : Type u} {C : Type v} (reach : R → R → Prop)
    (inc : C → R → Prop) (F : R → Prop) (c : C) : Prop :=
  ∃ r, inc c r ∧ Closure reach F r

def Union {R : Type u} (F X : R → Prop) : R → Prop :=
  fun r => F r ∨ X r

theorem closure_extensive {R : Type u} (reach : R → R → Prop)
    (refl : ∀ r, reach r r) (F : R → Prop) (r : R) (hf : F r) :
    Closure reach F r := ⟨r, hf, refl r⟩

theorem closure_monotone {R : Type u} (reach : R → R → Prop)
    (F G : R → Prop) (sub : ∀ r, F r → G r) (r : R)
    (h : Closure reach F r) : Closure reach G r := by
  rcases h with ⟨f, hf, hr⟩
  exact ⟨f, sub f hf, hr⟩

theorem closure_idempotent {R : Type u} (reach : R → R → Prop)
    (refl : ∀ r, reach r r)
    (trans : ∀ a b c, reach a b → reach b c → reach a c)
    (F : R → Prop) (r : R) :
    Closure reach (Closure reach F) r ↔ Closure reach F r := by
  constructor
  · intro h
    rcases h with ⟨b, ⟨a, ha, hab⟩, hbr⟩
    exact ⟨a, ha, trans a b r hab hbr⟩
  · intro h
    exact ⟨r, h, refl r⟩

theorem closure_indexed_union {R : Type u} {J : Type v}
    (reach : R → R → Prop) (F : J → R → Prop) (r : R) :
    Closure reach (fun x => ∃ j, F j x) r ↔ ∃ j, Closure reach (F j) r := by
  constructor
  · intro h
    rcases h with ⟨a, ⟨j, hj⟩, hr⟩
    exact ⟨j, a, hj, hr⟩
  · intro h
    rcases h with ⟨j, a, ha, hr⟩
    exact ⟨a, ⟨j, ha⟩, hr⟩

theorem blast_indexed_union {R : Type u} {C : Type v} {J : Type w}
    (reach : R → R → Prop) (inc : C → R → Prop)
    (F : J → R → Prop) (c : C) :
    Blast reach inc (fun x => ∃ j, F j x) c ↔
      ∃ j, Blast reach inc (F j) c := by
  constructor
  · intro h
    rcases h with ⟨r, hir, a, ⟨j, hj⟩, har⟩
    exact ⟨j, r, hir, a, hj, har⟩
  · intro h
    rcases h with ⟨j, r, hir, a, ha, har⟩
    exact ⟨r, hir, a, ⟨j, ha⟩, har⟩

def Covers {C : Type v} (T B : C → Prop) : Prop :=
  ∀ c, T c → B c

theorem residual_hit_iff {R : Type u} {C : Type v}
    (reach : R → R → Prop) (inc : C → R → Prop)
    (F X : R → Prop) (T : C → Prop) :
    Covers T (Blast reach inc (Union F X)) ↔
      ∀ c, T c → ¬ Blast reach inc F c →
        ∃ r, X r ∧ Blast reach inc (fun a => a = r) c := by
  classical
  constructor
  · intro h c hc hn
    rcases h c hc with ⟨b, hb, a, ha, hab⟩
    cases ha with
    | inl hf => exact False.elim (hn ⟨b, hb, a, hf, hab⟩)
    | inr hx => exact ⟨a, hx, b, hb, a, rfl, hab⟩
  · intro h c hc
    by_cases hf : Blast reach inc F c
    · rcases hf with ⟨b, hb, a, ha, hab⟩
      exact ⟨b, hb, a, Or.inl ha, hab⟩
    · rcases h c hc hf with ⟨r, hx, b, hb, a, har, hab⟩
      subst a
      exact ⟨b, hb, r, Or.inr hx, hab⟩

def Candidate {R : Type u} (F A : R → Prop) (xs : List R) : Prop :=
  xs.Nodup ∧ ∀ r, r ∈ xs → A r ∧ ¬ F r

def FamilyFeasible {R : Type u} {C : Type v}
    (reach : R → R → Prop) (inc : C → R → Prop)
    (F A : R → Prop) (targets : (C → Prop) → Prop) (xs : List R) : Prop :=
  Candidate F A xs ∧ ∃ T, targets T ∧
    Covers T (Blast reach inc (Union F (fun r => r ∈ xs)))

def FamilyHit {R : Type u} {C : Type v}
    (reach : R → R → Prop) (inc : C → R → Prop)
    (F A : R → Prop) (targets : (C → Prop) → Prop) (xs : List R) : Prop :=
  Candidate F A xs ∧ ∃ T, targets T ∧
    ∀ c, T c → ¬ Blast reach inc F c →
      ∃ r, r ∈ xs ∧ Blast reach inc (fun a => a = r) c

def Extremum {X : Type u} {V : Type v} (better : V → V → Prop)
    (P : X → Prop) (score : X → V) (k : V) : Prop :=
  (∃ x, P x ∧ score x = k) ∧ ∀ x, P x → better k (score x)

/-- none = positive infinity, exactly when no feasible candidate exists. -/
def ExactCut {X : Type u} (P : X → Prop) (cost : X → Nat) :
    Option Nat → Prop
  | none => ∀ x, ¬ P x
  | some k => Extremum (fun a b : Nat => a ≤ b) P cost k

theorem residual_cut_equiv {R : Type u} {C : Type v}
    (reach : R → R → Prop) (inc : C → R → Prop)
    (F A : R → Prop) (targets : (C → Prop) → Prop) (k : Option Nat) :
    ExactCut (FamilyFeasible reach inc F A targets) List.length k ↔
    ExactCut (FamilyHit reach inc F A targets) List.length k := by
  have eq : FamilyFeasible reach inc F A targets =
      FamilyHit reach inc F A targets := by
    funext xs
    apply propext
    constructor
    · intro h
      rcases h with ⟨hc, T, ht, hp⟩
      exact ⟨hc, T, ht, (residual_hit_iff reach inc F
        (fun r => r ∈ xs) T).mp hp⟩
    · intro h
      rcases h with ⟨hc, T, ht, hp⟩
      exact ⟨hc, T, ht, (residual_hit_iff reach inc F
        (fun r => r ∈ xs) T).mpr hp⟩
  rw [eq]

def CutLE : Option Nat → Option Nat → Prop
  | _, none => True
  | none, some _ => False
  | some a, some b => a ≤ b

def CutMin : Option Nat → Option Nat → Option Nat
  | none, b => b
  | a, none => a
  | some a, some b => some (min a b)

theorem exact_cut_unique {X : Type u} (P : X → Prop)
    (cost : X → Nat) (a b : Option Nat)
    (ha : ExactCut P cost a) (hb : ExactCut P cost b) : a = b := by
  cases a with
  | none =>
    cases b with
    | none => rfl
    | some n =>
      rcases hb.1 with ⟨x, hx, _⟩
      exact False.elim (ha x hx)
  | some m =>
    cases b with
    | none =>
      rcases ha.1 with ⟨x, hx, _⟩
      exact False.elim (hb x hx)
    | some n =>
      rcases ha.1 with ⟨x, hx, hxm⟩
      rcases hb.1 with ⟨y, hy, hyn⟩
      have hmn := ha.2 y hy
      have hnm := hb.2 x hx
      rw [hyn] at hmn
      rw [hxm] at hnm
      exact congrArg some (Nat.le_antisymm hmn hnm)

theorem exact_cut_antitone {X : Type u} (P Q : X → Prop)
    (cost : X → Nat) (a b : Option Nat)
    (sub : ∀ x, P x → Q x)
    (ha : ExactCut P cost a) (hb : ExactCut Q cost b) : CutLE b a := by
  cases a with
  | none => cases b <;> exact True.intro
  | some m =>
    rcases ha.1 with ⟨x, hx, hxm⟩
    cases b with
    | none => exact False.elim (hb x (sub x hx))
    | some n =>
      have h := hb.2 x (sub x hx)
      rw [hxm] at h
      exact h

theorem exact_cut_union {X : Type u} (P Q : X → Prop) (cost : X → Nat)
    (a b : Option Nat) (ha : ExactCut P cost a) (hb : ExactCut Q cost b) :
    ExactCut (fun x => P x ∨ Q x) cost (CutMin a b) := by
  cases a with
  | none =>
    cases b with
    | none =>
      intro x hx
      exact hx.elim (ha x) (hb x)
    | some n =>
      rcases hb.1 with ⟨x, hx, hxn⟩
      exact ⟨⟨x, Or.inr hx, hxn⟩, fun y hy =>
        hy.elim (fun hp => False.elim (ha y hp)) (hb.2 y)⟩
  | some m =>
    cases b with
    | none =>
      rcases ha.1 with ⟨x, hx, hxm⟩
      exact ⟨⟨x, Or.inl hx, hxm⟩, fun y hy =>
        hy.elim (ha.2 y) (fun hq => False.elim (hb y hq))⟩
    | some n =>
      change Extremum (fun a b : Nat => a ≤ b)
        (fun x => P x ∨ Q x) cost (min m n)
      constructor
      · by_cases h : m ≤ n
        · rcases ha.1 with ⟨x, hx, hxm⟩
          exact ⟨x, Or.inl hx, hxm.trans (Nat.min_eq_left h).symm⟩
        · rcases hb.1 with ⟨x, hx, hxn⟩
          have hn : n ≤ m := by omega
          exact ⟨x, Or.inr hx, hxn.trans (Nat.min_eq_right hn).symm⟩
      · intro x hx
        cases hx with
        | inl hp => exact Nat.le_trans (Nat.min_le_left m n) (ha.2 x hp)
        | inr hq => exact Nat.le_trans (Nat.min_le_right m n) (hb.2 x hq)

def Total {X : Type u} (value : X → Nat) : List X → Nat
  | [] => 0
  | x :: xs => value x + Total value xs

def PendingTotal {X : Type u} (value : X → Nat) (pending : X → Bool) :
    List X → Nat
  | [] => 0
  | x :: xs => (if pending x then value x else 0) + PendingTotal value pending xs

theorem lineage_value_conservation {X : Type u} {Y : Type v}
    (initial : List X) (live : X → Y) (v₀ : X → Nat) (v₁ : Y → Nat)
    (preserve : ∀ x, v₁ (live x) = v₀ x) :
    Total v₁ (initial.map live) = Total v₀ initial := by
  induction initial with
  | nil => rfl
  | cons x xs ih =>
    simp only [List.map_cons, Total, preserve, ih]

theorem pending_le_tracked {X : Type u} (xs : List X)
    (value : X → Nat) (pending : X → Bool) :
    PendingTotal value pending xs ≤ Total value xs := by
  induction xs with
  | nil => exact Nat.le_refl 0
  | cons x xs ih =>
    cases h : pending x <;> simp [PendingTotal, Total, h] <;> omega

/-- Generic attained extremum monotonicity, in either objective orientation. -/
theorem nested_extremum {X : Type u} {V : Type v}
    (better : V → V → Prop) (P Q : X → Prop) (score : X → V)
    (a b : V) (sub : ∀ x, P x → Q x)
    (ha : Extremum better P score a) (hb : Extremum better Q score b) :
    better b a := by
  rcases ha.1 with ⟨x, hx, hxa⟩
  rw [← hxa]
  exact hb.2 x (sub x hx)

/-- One-step optimal-prefix extension: a monotone map preserves an attained optimum. -/
theorem extremum_transform {X : Type u} {V : Type v} {W : Type w}
    (better : V → V → Prop) (better' : W → W → Prop)
    (P : X → Prop) (score : X → V) (f : V → W) (a : V)
    (mono : ∀ x y, better x y → better' (f x) (f y))
    (ha : Extremum better P score a) :
    Extremum better' P (fun x => f (score x)) (f a) := by
  rcases ha.1 with ⟨x, hx, hxa⟩
  exact ⟨⟨x, hx, congrArg f hxa⟩, fun y hy => mono a (score y) (ha.2 y hy)⟩

/-- Partition by predecessor or final state, retaining an attaining witness. -/
theorem extremum_over_fibers {S : Type u} {X : Type v} {V : Type w}
    (better : V → V → Prop)
    (trans : ∀ a b c, better a b → better b c → better a c)
    (allowed : S → Prop) (P : S → X → Prop) (score : S → X → V)
    (best : S → V) (k : V)
    (localBest : ∀ s, allowed s → Extremum better (P s) (score s) (best s))
    (outerBest : Extremum better allowed best k) :
    Extremum better (fun p : S × X => allowed p.1 ∧ P p.1 p.2)
      (fun p => score p.1 p.2) k := by
  rcases outerBest.1 with ⟨s, hs, hsk⟩
  rcases (localBest s hs).1 with ⟨x, hx, hxs⟩
  constructor
  · exact ⟨(s, x), ⟨hs, hx⟩, hxs.trans hsk⟩
  · intro p hp
    exact trans k (best p.1) (score p.1 p.2)
      (outerBest.2 p.1 hp.1) ((localBest p.1 hp.1).2 p.2 hp.2)

theorem cut_min_monotone (a b c : Option Nat) (h : CutLE a b) :
    CutLE (CutMin a c) (CutMin b c) := by
  cases a <;> cases b <;> cases c <;> simp [CutLE, CutMin] at * <;> omega

theorem prefix_cut_step {X : Type u} (P : X → Prop)
    (score : X → Option Nat) (a c : Option Nat)
    (h : Extremum CutLE P score a) :
    Extremum CutLE P (fun x => CutMin (score x) c) (CutMin a c) :=
  extremum_transform CutLE CutLE P score (fun x => CutMin x c) a
    (fun x y hxy => cut_min_monotone x y c hxy) h

theorem prefix_exposure_step {X : Type u} (P : X → Prop)
    (score : X → Nat) (a r : Nat)
    (h : Extremum (fun x y : Nat => y ≤ x) P score a) :
    Extremum (fun x y : Nat => y ≤ x) P (fun x => score x + r) (a + r) :=
  extremum_transform (fun x y : Nat => y ≤ x) (fun x y : Nat => y ≤ x)
    P score (fun x => x + r) a (fun _ _ hxy => Nat.add_le_add_right hxy r) h

theorem exposure_scaling {X : Type u} (P : X → Prop)
    (score : X → Nat) (a factor : Nat)
    (h : Extremum (fun x y : Nat => y ≤ x) P score a) :
    Extremum (fun x y : Nat => y ≤ x) P (fun x => factor * score x) (factor * a) :=
  extremum_transform (fun x y : Nat => y ≤ x) (fun x y : Nat => y ≤ x)
    P score (fun x => factor * x) a (fun _ _ hxy => Nat.mul_le_mul_left factor hxy) h

/-- A finite horizon, with only indices below n part of the modeled trace. -/
def Trace {S : Type u} (n : Nat) (states : S → Prop)
    (edges : Nat → S → S → Prop) (f : Nat → S) : Prop :=
  (∀ i, i < n → states (f i)) ∧
  ∀ i, 0 < i → i < n → edges i (f (i - 1)) (f i)

theorem trace_inclusion_iff {S : Type u} (n : Nat) (hn : 0 < n)
    (P Q : S → Prop) (E D : Nat → S → S → Prop)
    (endP : ∀ i a b, E i a b → P a ∧ P b)
    (loops : ∀ i a, 0 < i → i < n → P a → E i a a) :
    (∀ f, Trace n P E f → Trace n Q D f) ↔
    ((∀ a, P a → Q a) ∧
      ∀ i a b, 0 < i → i < n → E i a b → D i a b) := by
  constructor
  · intro sub
    constructor
    · intro a ha
      have hp : Trace n P E (fun _ => a) :=
        ⟨fun _ _ => ha, fun i hi hlt => loops i a hi hlt ha⟩
      exact (sub _ hp).1 0 hn
    · intro t a b ht htn hab
      have hs := endP t a b hab
      let f : Nat → S := fun i => if i < t then a else b
      have hp : Trace n P E f := by
        constructor
        · intro i _
          by_cases h : i < t
          · simpa [f, h] using hs.1
          · simpa [f, h] using hs.2
        · intro i hi hin
          by_cases h : i < t
          · have hprev : i - 1 < t := by omega
            simpa [f, h, hprev] using loops i a hi hin hs.1
          · by_cases heq : i = t
            · subst i
              have hprev : t - 1 < t := by omega
              have hnlt : ¬ t < t := by omega
              simpa [f, hprev, hnlt] using hab
            · have hprev : ¬ i - 1 < t := by omega
              simpa [f, h, hprev] using loops i b hi hin hs.2
      have hd := (sub f hp).2 t ht htn
      have hprev : t - 1 < t := by omega
      have hnlt : ¬ t < t := by omega
      simpa [f, hprev, hnlt] using hd
  · intro h f hf
    exact ⟨fun i hi => h.1 _ (hf.1 i hi),
      fun i hi hin => h.2 i _ _ hi hin (hf.2 i hi hin)⟩

/-- Residual-query implication is required on augmented candidates, not just current states. -/
theorem timing_residual_order {X : Type u} (early late : X → Prop)
    (cost : X → Nat) (ke kl : Option Nat)
    (imp : ∀ x, early x → late x)
    (he : ExactCut early cost ke) (hl : ExactCut late cost kl) :
    CutLE kl ke := exact_cut_antitone early late cost ke kl imp he hl

def Dominates {I : Type u} (x y : I → Int) : Prop :=
  (∀ i, x i ≤ y i) ∧ ∃ i, x i < y i

theorem dominance_irreflexive {I : Type u} (x : I → Int) :
    ¬ Dominates x x := by
  intro h
  rcases h.2 with ⟨i, hi⟩
  omega

theorem dominance_transitive {I : Type u} (x y z : I → Int)
    (hxy : Dominates x y) (hyz : Dominates y z) : Dominates x z := by
  constructor
  · intro i
    exact Int.le_trans (hxy.1 i) (hyz.1 i)
  · rcases hxy.2 with ⟨i, hi⟩
    have h := hyz.1 i
    exact ⟨i, by omega⟩

theorem tied_dominators {I : Type u} (x y r : I → Int)
    (h : ∀ i, x i = y i) : Dominates r x ↔ Dominates r y := by
  have eq : x = y := funext h
  rw [eq]

/-- Fixed lower/upper extrema contract on a nonempty retained subfamily. -/
theorem completion_refinement {X : Type u} (P Q : X → Prop)
    (score : X → Nat) (lo hi lo' hi' : Nat)
    (sub : ∀ x, Q x → P x)
    (hlo : Extremum (fun a b : Nat => a ≤ b) P score lo)
    (hhi : Extremum (fun a b : Nat => b ≤ a) P score hi)
    (hlo' : Extremum (fun a b : Nat => a ≤ b) Q score lo')
    (hhi' : Extremum (fun a b : Nat => b ≤ a) Q score hi') :
    lo ≤ lo' ∧ lo' ≤ hi' ∧ hi' ≤ hi := by
  rcases hlo'.1 with ⟨x, hx, hxl⟩
  have mid := hhi'.2 x hx
  rw [hxl] at mid
  exact ⟨nested_extremum (fun a b : Nat => a ≤ b) Q P score lo' lo sub hlo' hlo,
    mid, nested_extremum (fun a b : Nat => b ≤ a) Q P score hi' hi sub hhi' hhi⟩

end CRV

#print axioms CRV.closure_extensive
#print axioms CRV.closure_monotone
#print axioms CRV.closure_idempotent
#print axioms CRV.closure_indexed_union
#print axioms CRV.blast_indexed_union
#print axioms CRV.residual_hit_iff
#print axioms CRV.residual_cut_equiv
#print axioms CRV.exact_cut_unique
#print axioms CRV.exact_cut_antitone
#print axioms CRV.exact_cut_union
#print axioms CRV.lineage_value_conservation
#print axioms CRV.pending_le_tracked
#print axioms CRV.nested_extremum
#print axioms CRV.extremum_transform
#print axioms CRV.extremum_over_fibers
#print axioms CRV.cut_min_monotone
#print axioms CRV.prefix_cut_step
#print axioms CRV.prefix_exposure_step
#print axioms CRV.exposure_scaling
#print axioms CRV.trace_inclusion_iff
#print axioms CRV.timing_residual_order
#print axioms CRV.dominance_irreflexive
#print axioms CRV.dominance_transitive
#print axioms CRV.tied_dominators
#print axioms CRV.completion_refinement
