; ============================================================================
; Phase 15B Formal SMT Verification Obligations (Z3 4.16.0)
; ============================================================================
(set-logic QF_LIA)

; [M1] Lossless age truncation sufficiency for general R, S (QF_LIA)
; Prove: for any cutoff j > K = max(R, S) + 1 and suffix count s_j >= 0,
; s_j + (j - 1) <= min(R, S) is UNSAT (cannot witness matching threshold).
(push)
(declare-const R Int)
(declare-const S Int)
(declare-const K Int)
(declare-const j Int)
(declare-const s_j Int)
(assert (>= R 0)) (assert (>= S 0)) (assert (>= s_j 0))
(assert (= K (+ (ite (>= R S) R S) 1)))
(assert (> j K))
(assert (or (<= (+ s_j (- j 1)) R) (<= (+ s_j (- j 1)) S)))
(check-sat) ; expected: unsat
(pop)

; [M2] Greedy d=1 unit-cost non-optimality & d=3 lookahead_1 failure (QF_LIA)
; Check d=3 R3 revoc (n=20, q=5 -> R=3, S=13): lookahead_1 picks w_0=11 which
; passes step 0 and step 1 (w_1=0, 9 online, m_out=2, 11+2<=13) then fails step 2
; (even w_2=0 gives 9 online at age >= 3 -> m_out=3, 11+3=14 > 13) -> UNSAT!
(push)
(declare-const w0 Int) (declare-const w1 Int) (declare-const w2 Int)
(assert (= w0 11))
(assert (>= w1 0)) (assert (<= (+ w0 w1 2) 13))
(assert (>= w2 0)) (assert (<= (+ w0 w1 w2 3) 13))
(check-sat) ; expected: unsat
(pop)

; [R1] Constructive reactivePi Safety Invariant (unbounded N, k, A, mu, phi) (QF_LIA)
(push)
(declare-const k Int) (declare-const A Int) (declare-const mu Int) (declare-const phi Int)
(declare-const a_prior Int) (declare-const fn_prior Int) (declare-const fn_cur Int)
(declare-const fp_prior Int) (declare-const fp_cur Int)
(declare-const u Int) (declare-const prior Int) (declare-const cur Int)
(assert (>= k 2)) (assert (>= A k)) (assert (>= mu 0)) (assert (<= mu (- k 2))) (assert (>= phi 0))
(assert (>= a_prior 0)) (assert (>= fn_prior 0)) (assert (>= fn_cur 0))
(assert (>= fp_prior 0)) (assert (>= fp_cur 0))
(assert (<= (+ fn_prior fn_cur) mu))
(assert (<= (+ fp_prior fp_cur) phi))
(assert (<= fn_prior a_prior)) (assert (<= fn_cur u))
(assert (= prior (+ (- a_prior fn_prior) fp_prior)))
(assert (= cur (+ (- u fn_cur) fp_cur)))
(assert (= u (- k 1)))
(assert (<= (+ a_prior u 1) A))
(assert (or (< cur (- k 1 mu)) (> prior (- (+ A phi) k))))
(check-sat) ; expected: unsat
(pop)

; [R2] Mutation check: omitting +phi in prior threshold IS UNSAFE (sat)!
(push)
(declare-const k Int) (declare-const A Int) (declare-const mu Int) (declare-const phi Int)
(declare-const a_prior Int) (declare-const fn_prior Int) (declare-const fn_cur Int)
(declare-const fp_prior Int) (declare-const fp_cur Int)
(declare-const u Int) (declare-const prior Int) (declare-const cur Int)
(assert (= k 4)) (assert (= A 5)) (assert (= mu 1)) (assert (= phi 1))
(assert (>= a_prior 0)) (assert (>= fn_prior 0)) (assert (>= fn_cur 0))
(assert (>= fp_prior 0)) (assert (>= fp_cur 0))
(assert (<= (+ fn_prior fn_cur) mu)) (assert (<= (+ fp_prior fp_cur) phi))
(assert (<= fn_prior a_prior)) (assert (<= fn_cur u))
(assert (= prior (+ (- a_prior fn_prior) fp_prior)))
(assert (= cur (+ (- u fn_cur) fp_cur)))
(assert (= u (- k 1))) (assert (<= (+ a_prior u 1) A))
(assert (> prior (- A k)))
(check-sat) ; expected: sat
(pop)

; [MS1] General-d R3 immediate-revocation periodic family (n=4d+8, q=d+2) validity for ALL d >= 1
(push)
(declare-const d Int) (declare-const n Int) (declare-const q Int) (declare-const R Int) (declare-const S Int)
(declare-const W Int) (declare-const m_out Int)
(assert (>= d 1))
(assert (= n (+ (* 4 d) 8)))
(assert (= q (+ d 2)))
(assert (= R (- q 2)))
(assert (= S (- n q 2)))
(assert (= W (+ (* 2 d) 4)))
(assert (and (>= m_out 1) (<= m_out d) (<= m_out (- n W))))
(assert (or (> m_out R) (> (+ W m_out) S) (not (= (* 2 W) n))))
(check-sat) ; expected: unsat
(pop)

; [AS1] Strictly positive-price infinite approximation ratio family: [[1,1],[1],[M,M,M]], b=1, q=6
(reset)
(set-logic QF_NIA)
; [AS1] Strictly positive-price infinite approximation ratio family: [[1,1],[1],[M,M,M]], b=1, q=6
(declare-const M Int) (declare-const tau Int) (declare-const cheap_taken Int) (declare-const exp_taken Int)
(assert (>= M 1))
(assert (<= 1 tau)) (assert (<= tau 3))
(define-fun cap ((s Int) (t Int)) Int (ite (<= t s) t s))
(assert (>= (+ (cap 2 tau) (cap 1 tau) (cap 3 tau)) (+ 2 tau)))
(assert (= cheap_taken (ite (<= (+ 2 tau) (+ (cap 2 tau) (cap 1 tau))) (+ 2 tau) (+ (cap 2 tau) (cap 1 tau)))))
(assert (= exp_taken (- (+ 2 tau) cheap_taken)))
(assert (< (+ cheap_taken (* M exp_taken)) (+ M 2)))
(check-sat) ; expected: unsat
