import Std

/- Exact natural-number certificate inequalities after clearing denominators.
   No LP existence, Bitcoin semantics or correspondence to the Python parser
   is assumed to be verified by this file. -/
namespace HistoryTransfer

variable {I J : Type}

def dot (w x : I → Nat) : List I → Nat
  | [] => 0
  | i :: is => w i * x i + dot w x is

theorem dotMono (is : List I) (w x y : I → Nat)
    (h : ∀ i ∈ is, x i ≤ y i) : dot w x is ≤ dot w y is := by
  induction is with
  | nil => exact Nat.le_refl 0
  | cons i tail ih =>
    exact Nat.add_le_add (Nat.mul_le_mul_left _ (h i (by simp)))
      (ih (fun j hj => h j (by simp [hj])))

theorem dotLinear (is : List I) (w x y : I → Nat) (s : Nat) :
    dot w (fun i => s * x i + y i) is = s * dot w x is + dot w y is := by
  induction is with
  | nil => simp [dot]
  | cons i tail ih =>
    simp only [dot, ih, Nat.mul_add]
    rw [Nat.mul_left_comm (w i) s (x i)]
    omega

theorem dotZero (is : List I) (w : I → Nat) : dot w (fun _ => 0) is = 0 := by
  induction is with
  | nil => rfl
  | cons i tail ih => simp [dot, ih]

theorem dotScale (is : List I) (w x : I → Nat) (s : Nat) :
    dot w (fun i => s * x i) is = s * dot w x is := by
  simpa only [dotZero, Nat.add_zero] using dotLinear is w x (fun _ => 0) s

theorem interchange (is : List I) (js : List J) (w : I → Nat)
    (c : J → Nat) (m : J → I → Nat) :
    dot w (fun i => dot c (fun j => m j i) js) is =
    dot c (fun j => dot w (m j) is) js := by
  induction js with
  | nil => exact dotZero is w
  | cons j tail ih =>
    simp only [dot]
    rw [dotLinear is w (m j) (fun i => dot c (fun k => m k i) tail) (c j), ih]

/-- For any nonnegative integer prices, a scaled cover upper-bounds the demand. -/
theorem coverBound (is : List I) (js : List J) (w d : I → Nat)
    (c : J → Nat) (m : J → I → Nat) (s cap : Nat)
    (cover : ∀ i ∈ is, s * d i ≤ dot c (fun j => m j i) js)
    (price : ∀ j ∈ js, dot w (m j) is ≤ cap) :
    s * dot w d is ≤ cap * dot c (fun _ => 1) js := by
  calc
    _ = dot w (fun i => s * d i) is := (dotScale is w d s).symm
    _ ≤ dot w (fun i => dot c (fun j => m j i) js) is := dotMono is w _ _ cover
    _ = dot c (fun j => dot w (m j) is) js := interchange is js w c m
    _ ≤ dot c (fun _ => cap) js := dotMono js c _ _ price
    _ = cap * dot c (fun _ => 1) js := by
      simpa only [Nat.mul_one] using dotScale js c (fun _ => 1) cap

/-- A tight price excludes every strictly cheaper scaled cover. -/
theorem priceLower (is : List I) (js : List J) (w d : I → Nat)
    (c : J → Nat) (m : J → I → Nat) (s cap num den : Nat)
    (cover : ∀ i ∈ is, s * d i ≤ dot c (fun j => m j i) js)
    (price : ∀ j ∈ js, dot w (m j) is ≤ cap)
    (pos : 0 < cap) (tight : den * dot w d is = cap * num) :
    s * num ≤ den * dot c (fun _ => 1) js := by
  have h : cap * (s * num) ≤ cap * (den * dot c (fun _ => 1) js) := by
    calc
      _ = s * (cap * num) := Nat.mul_left_comm cap s num
      _ = s * (den * dot w d is) := by rw [tight]
      _ = den * (s * dot w d is) := Nat.mul_left_comm _ _ _
      _ ≤ den * (cap * dot c (fun _ => 1) js) :=
        Nat.mul_le_mul_left den (coverBound is js w d c m s cap cover price)
      _ = _ := Nat.mul_left_comm _ _ _
  exact Nat.le_of_mul_le_mul_left h pos

/-- One scalar component of the prefix invariant. Applied to gross and tag separately. -/
theorem stockStep (kept spent before entered created fees exits priorFees priorExits funded : Nat)
    (split : kept + spent = before)
    (prior : before + priorFees + priorExits = funded)
    (balance : spent + entered = created + fees + exits) :
    kept + created + (priorFees + fees) + (priorExits + exits) = funded + entered := by
  omega

/-- Recomputed suffix replacement and operational accumulation are different operations. -/
theorem suffixChange (shared oldPart newPart : Nat) :
    (shared + oldPart) - oldPart + newPart = shared + newPart ∧
    shared + oldPart ≤ shared + oldPart + newPart := by
  omega

#print axioms dotMono
#print axioms dotLinear
#print axioms dotZero
#print axioms dotScale
#print axioms interchange
#print axioms coverBound
#print axioms priceLower
#print axioms stockStep
#print axioms suffixChange
end HistoryTransfer

namespace HistoryTransfer

variable {I J K W : Type}

def Contained (x y : I → Prop) := ∀ i, x i → y i
def Fits (m : J → I → Prop) (x : I → Prop) := ∃ j, Contained x (m j)

/-- Given an exact family of minimal obstructions, the tested projections
    suffice for *every* candidate support iff every obstruction is tested whole. -/
theorem windowCriterion (m : J → I → Prop) (bad : K → I → Prop) (window : W → I → Prop)
    (complete : ∀ x, Fits m x ↔ ∀ k, ¬ Contained (bad k) x)
    (minimal : ∀ k x, Contained x (bad k) → ¬ Contained (bad k) x → Fits m x) :
    (∀ x : I → Prop, (∀ w, Fits m (fun i => x i ∧ window w i)) → Fits m x) ↔
    (∀ k, ∃ w, Contained (bad k) (window w)) := by
  constructor
  · intro sufficient k
    apply Classical.byContradiction
    intro missing
    have ok : Fits m (bad k) := by
      apply sufficient
      intro w
      apply minimal k
      · exact fun _ h => h.1
      · intro contains
        exact missing ⟨w, fun i hi => (contains i hi).2⟩
    exact ((complete (bad k)).mp ok k) (fun _ hi => hi)
  · intro covered x tests
    apply (complete x).mpr
    intro k subset
    obtain ⟨w, hw⟩ := covered k
    exact ((complete _).mp (tests w) k) (fun i hi => ⟨subset i hi, hw i hi⟩)

/-- Prefix causes compose by set union when persistent requirements are upward closed. -/
theorem combineGenerators (left : J → I → Prop) (right : K → I → Prop)
    (active : I → Prop) :
    ((∃ j, Contained (left j) active) ∧ (∃ k, Contained (right k) active)) ↔
      ∃ j k, Contained (fun i => left j i ∨ right k i) active := by
  constructor
  · rintro ⟨⟨j, hj⟩, ⟨k, hk⟩⟩
    exact ⟨j, k, fun i hi => hi.elim (hj i) (hk i)⟩
  · rintro ⟨j, k, h⟩
    exact ⟨⟨j, fun i hi => h i (Or.inl hi)⟩, ⟨k, fun i hi => h i (Or.inr hi)⟩⟩

#print axioms windowCriterion
#print axioms combineGenerators
end HistoryTransfer
