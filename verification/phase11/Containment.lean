import Std

/- Natural counts and predicates. Matching existence, semantics of the concrete
   ledger and faithful extraction of the world family are separate obligations. -/
namespace QuantumContainment

variable {I R W P : Type}

def supplied (src : I → R → Prop) (b : R → Prop) (i : I) :=
  ∃ r, b r ∧ src i r

/-- Given Hall's feasibility criterion on the mobile resource graph, the
    residual requirements are matchable iff every deficient set has a supplier. -/
theorem deficitCover (src : I → R → Prop) (b : R → Prop)
    (deficient schedulable : (I → Prop) → Prop)
    (hall : ∀ x, schedulable x ↔ ∀ s : I → Prop, (∀ i, s i → x i) → ¬ deficient s) :
    schedulable (fun i => ¬ supplied src b i) ↔
      ∀ s, deficient s → ∃ r, b r ∧ ∃ i, s i ∧ src i r := by
  constructor
  · intro ok s bad
    apply Classical.byContradiction
    intro h
    refine (hall _).mp ok s ?_ bad
    intro i hi source
    obtain ⟨r, br, ir⟩ := source
    exact h ⟨r, br, i, hi, ir⟩
  · intro hits
    apply (hall _).mpr
    intro s subset bad
    obtain ⟨r, br, i, hi, ir⟩ := hits s bad
    exact subset i hi ⟨r, br, ir⟩

/-- The cover condition composes with evidence, budget and alternatives.
    The path index can include world, time and a joint selection of routes. -/
theorem universalCut (fits : P → W → Prop) (admitted : W → Prop)
    (cost : W → Nat) (budget : Nat) (need : P → I → Prop)
    (hits : P → W → I → Prop)
    (bridge : ∀ p w, fits p w ↔ ∀ i, need p i → hits p w i) :
    (¬ ∃ p w, admitted w ∧ cost w ≤ budget ∧ fits p w) ↔
    ∀ p w, admitted w → (∀ i, need p i → hits p w i) → budget < cost w := by
  constructor
  · intro safe p w ok h
    exact Nat.lt_of_not_le (fun le => safe ⟨p, w, ok, le, (bridge p w).mpr h⟩)
  · rintro test ⟨p, w, ok, le, found⟩
    exact Nat.not_lt_of_le le (test p w ok ((bridge p w).mp found))

/-- A direct classical-only path remains enabled whatever the external gate says. -/
theorem knownRoute (known : I → Prop) (required : P → I → Prop) (direct : P)
    (broken : ∀ i, required direct i → known i) (external : Prop) :
    (∃ p, ∀ i, required p i → known i) ∨ external := by
  exact Or.inl ⟨direct, broken⟩

/-- A public deterministic state update preserves exact simulation. -/
theorem publicUpdate (update : I → W → I) (state copy : I) (signal : W)
    (same : copy = state) : update copy signal = update state signal := by
  rw [same]

/-- In the homogeneous lane model, one common threshold must serve
    legitimate requests under outages and exclude adversarial authority. -/
theorem quorumWindow (n controlled unavailable visits : Nat) :
    (∃ q : Nat, controlled + visits < q ∧ q + unavailable ≤ n) ↔
      controlled + visits + unavailable < n := by
  constructor
  · rintro ⟨q, _, _⟩
    omega
  · intro h
    exact ⟨controlled + visits + 1, by omega, by omega⟩

/-- After the persistent lanes are accounted for, each use of an effective
    version consumes at most one of that version's remaining safe uses. -/
theorem visitBalance (r k : Nat) : min r k + (k - r) = k := by
  omega

def excess (r : Nat) : List Nat → Nat
  | [] => 0
  | x :: xs => (x - r) + excess r xs

theorem reuseFloor (r : Nat) (uses : List Nat) :
    uses.sum ≤ uses.length * r + excess r uses := by
  induction uses with
  | nil => simp [excess]
  | cons x xs ih =>
    simp only [List.sum_cons, List.length_cons, Nat.succ_mul, excess]
    omega

theorem finiteReuse (r : Nat) (uses : List Nat)
    (tooMany : uses.length * r < uses.sum) : 0 < excess r uses := by
  have h := reuseFloor r uses
  omega

/-- All dangerous suffixes ending at one decision must be intercepted.
    The last refresh is an initial sentinel or a real boundary. -/
theorem suffixBarrier (danger reset : Nat → Prop) (last t : Nat)
    (recent : last ≤ t)
    (realReset : 0 < last → reset last)
    (latest : ∀ j, reset j → j ≤ t → j ≤ last)
    (mono : ∀ s u, s ≤ u → u ≤ t → danger u → danger s) :
    (¬ danger last) ↔
    ∀ s, s ≤ t → danger s → ∃ j, reset j ∧ s < j ∧ j ≤ t := by
  constructor
  · intro safe s leT bad
    have lt : s < last := Nat.lt_of_not_le (fun h => safe (mono last s h leT bad))
    exact ⟨last, realReset (by omega), lt, recent⟩
  · intro allHit bad
    obtain ⟨j, selected, gt, before⟩ := allHit last recent bad
    exact Nat.not_lt_of_le (latest j selected before) gt

/-- Operational exposure survives switching back to a prior view. -/
theorem elapsed (old newPart : Nat) : old ≤ old + newPart := by
  omega


/-- A chain starts at U = request union captures and adds one element per step.
    m, r and h are the two ranks and the largest common independent size.
    The exchange premise says a simultaneous rank rise extends a common set.
    'naive' is request nullity in m and 'seen' is r of the chosen captures.
    The conclusion bounds the excess exponent by the full-set defect. -/
theorem projectionBound (m r h : Nat → Int) (size naive seen : Int) (steps : Nat)
    (request : naive ≤ size - m 0) (captures : seen ≤ h 0)
    (growth : ∀ i, i < steps →
        m (i+1) ≤ m i + 1 ∧ r (i+1) ≤ r i + 1 ∧ h i ≤ h (i+1) ∧
        (m i < m (i+1) → r i < r (i+1) → h i < h (i+1))) :
    naive - (r 0 - seen) ≤ size + (steps : Int) - m steps - r steps + h steps := by
  induction steps with
  | zero => omega
  | succ n ih =>
    have prev := ih (fun i hi => growth i (by omega))
    obtain ⟨a, b, c, both⟩ := growth n (by omega)
    by_cases hm : m n < m (n+1)
    · by_cases hr : r n < r (n+1)
      · have inc := both hm hr
        omega
      · omega
    · omega

#print axioms projectionBound
#print axioms deficitCover
#print axioms universalCut
#print axioms knownRoute
#print axioms publicUpdate
#print axioms quorumWindow
#print axioms visitBalance
#print axioms reuseFloor
#print axioms finiteReuse
#print axioms suffixBarrier
#print axioms elapsed
end QuantumContainment
