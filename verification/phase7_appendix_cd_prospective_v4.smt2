; ============================================================================
; AILEE Trust Layer — Prospective Appendix C & D Formal Model (v4, Proposed)
; Logic: QF_LIA (tested target: Z3 4.16.0, invoked via `z3 -smt2`)
;
; Status: Proposed / Modeled only. Not part of archived v10.8.0 Observed runs.
; Expected query sequence (12 checks):
;   1. Q1_dissem_no_inflation         -> unsat  (Prop. C.2(ii), Eq. (C.2a))
;   2. Q2_dissem_no_rollback          -> unsat  (Prop. C.2(ii), Eq. (C.2))
;   3. Q3_dissem_liveness_under_byz   -> sat    (Non-vacuity under f=1)
;   4. Q4_unfiltered_max_stall        -> sat    (Prop. C.1 counterexample)
;   5. Q5_release_coupled_safety      -> unsat  (Eqs. (C.11)-(C.11a))
;   6. Q6_l1_dominance_witness        -> sat    (Prop. B.6 / Eq. (B.11))
;   7. Q7_release_liveness            -> sat    (Non-vacuity of Eq. (C.11a))
;   8. Q8_thm_D1_residual_safety      -> unsat  (Theorem D.1, Eq. (D.3))
;   9. Q9_eq_D12_conjunctive_accept   -> unsat  (Eq. (D.12) strictness)
;   11. Q11_missing_epoch_guard       -> sat    (negative control)
;   12. Q12_below_floor_witness       -> sat    (bounded necessity witness)
;  10. Q10_abstract_envelope_nonvacuity     -> sat    (abstract acceptance feasibility, k_min=2, b=1)
; ============================================================================

(set-logic QF_LIA)

; ----------------------------------------------------------------------------
; PART A: Authenticated Dissemination Quorum (N = 4, q_W = 3, q_R = 3, f = 1)
; Abstracts distinct identities, bounded faults, retention and commit soundness; does not implement cryptographic certificates or network progress.
; ----------------------------------------------------------------------------
(push 1)

(declare-const seq_star Int)
(declare-const nonce_star Int)
(declare-const spent_star Int)
(assert (>= seq_star 1))
(assert (>= nonce_star 0))
(assert (>= spent_star 0))

; Per-witness status & reported checkpoint tuples (N = 4)
(declare-const honest_1 Bool) (declare-const honest_2 Bool)
(declare-const honest_3 Bool) (declare-const honest_4 Bool)

(declare-const in_qw_1 Bool)  (declare-const in_qw_2 Bool)
(declare-const in_qw_3 Bool)  (declare-const in_qw_4 Bool)

(declare-const in_qr_1 Bool)  (declare-const in_qr_2 Bool)
(declare-const in_qr_3 Bool)  (declare-const in_qr_4 Bool)

(declare-const cert_1 Bool)   (declare-const cert_2 Bool)
(declare-const cert_3 Bool)   (declare-const cert_4 Bool)

(declare-const seq_1 Int)     (declare-const seq_2 Int)
(declare-const seq_3 Int)     (declare-const seq_4 Int)

(declare-const nonce_1 Int)   (declare-const nonce_2 Int)
(declare-const nonce_3 Int)   (declare-const nonce_4 Int)

(declare-const spent_1 Int)   (declare-const spent_2 Int)
(declare-const spent_3 Int)   (declare-const spent_4 Int)

; Restored atomic checkpoint CP_rest = argmax_{CP in S_ver} seq(CP)
(declare-const sel_1 Bool)    (declare-const sel_2 Bool)
(declare-const sel_3 Bool)    (declare-const sel_4 Bool)
(declare-const rest_seq Int)
(declare-const rest_nonce Int)
(declare-const rest_spent Int)

; A2: Fault budget f <= 1 across write-read interval
(assert (<= (+ (ite honest_1 0 1) (ite honest_2 0 1)
               (ite honest_3 0 1) (ite honest_4 0 1)) 1))

; A8: Quorum sizes q_W >= 3 and q_R >= 3 (N = 4 >= 3f + 1)
(assert (>= (+ (ite in_qw_1 1 0) (ite in_qw_2 1 0)
               (ite in_qw_3 1 0) (ite in_qw_4 1 0)) 3))
(assert (>= (+ (ite in_qr_1 1 0) (ite in_qr_2 1 0)
               (ite in_qr_3 1 0) (ite in_qr_4 1 0)) 3))

; A3, A5, A8: Honest members of Q_W retain committed checkpoint CP*
(assert (=> (and honest_1 in_qw_1) (and cert_1 (= seq_1 seq_star) (= nonce_1 nonce_star) (= spent_1 spent_star))))
(assert (=> (and honest_2 in_qw_2) (and cert_2 (= seq_2 seq_star) (= nonce_2 nonce_star) (= spent_2 spent_star))))
(assert (=> (and honest_3 in_qw_3) (and cert_3 (= seq_3 seq_star) (= nonce_3 nonce_star) (= spent_3 spent_star))))
(assert (=> (and honest_4 in_qw_4) (and cert_4 (= seq_4 seq_star) (= nonce_4 nonce_star) (= spent_4 spent_star))))

; A6, A7, Eq. (C.2a): Commit soundness & unique commitment per seq identifier
(assert (=> cert_1 (and (<= seq_1 seq_star)
                        (=> (= seq_1 seq_star) (and (= nonce_1 nonce_star) (= spent_1 spent_star)))
                        (=> (< seq_1 seq_star) (and (<= nonce_1 nonce_star) (<= spent_1 spent_star))))))
(assert (=> cert_2 (and (<= seq_2 seq_star)
                        (=> (= seq_2 seq_star) (and (= nonce_2 nonce_star) (= spent_2 spent_star)))
                        (=> (< seq_2 seq_star) (and (<= nonce_2 nonce_star) (<= spent_2 spent_star))))))
(assert (=> cert_3 (and (<= seq_3 seq_star)
                        (=> (= seq_3 seq_star) (and (= nonce_3 nonce_star) (= spent_3 spent_star)))
                        (=> (< seq_3 seq_star) (and (<= nonce_3 nonce_star) (<= spent_3 spent_star))))))
(assert (=> cert_4 (and (<= seq_4 seq_star)
                        (=> (= seq_4 seq_star) (and (= nonce_4 nonce_star) (= spent_4 spent_star)))
                        (=> (< seq_4 seq_star) (and (<= nonce_4 nonce_star) (<= spent_4 spent_star))))))

; Eq. (C.2): Atomic selection of highest-seq verified checkpoint in Q_R
(assert (= (+ (ite sel_1 1 0) (ite sel_2 1 0) (ite sel_3 1 0) (ite sel_4 1 0)) 1))
(assert (=> sel_1 (and in_qr_1 cert_1 (= rest_seq seq_1) (= rest_nonce nonce_1) (= rest_spent spent_1))))
(assert (=> sel_2 (and in_qr_2 cert_2 (= rest_seq seq_2) (= rest_nonce nonce_2) (= rest_spent spent_2))))
(assert (=> sel_3 (and in_qr_3 cert_3 (= rest_seq seq_3) (= rest_nonce nonce_3) (= rest_spent spent_3))))
(assert (=> sel_4 (and in_qr_4 cert_4 (= rest_seq seq_4) (= rest_nonce nonce_4) (= rest_spent spent_4))))

(assert (=> (and in_qr_1 cert_1) (<= seq_1 rest_seq)))
(assert (=> (and in_qr_2 cert_2) (<= seq_2 rest_seq)))
(assert (=> (and in_qr_3 cert_3) (<= seq_3 rest_seq)))
(assert (=> (and in_qr_4 cert_4) (<= seq_4 rest_seq)))

; Q1: Inflation impossibility under Prop. C.2(ii) -> expected UNSAT
(push 1)
(assert (or (> rest_nonce nonce_star) (> rest_spent spent_star)))
(check-sat)
(pop 1)

; Q2: Rollback impossibility under Prop. C.2(ii) -> expected UNSAT
(push 1)
(assert (or (< rest_nonce nonce_star) (< rest_spent spent_star)))
(check-sat)
(pop 1)

; Q3: Feasibility & non-vacuity with active Byzantine witness 1 attempting inflation -> expected SAT
(push 1)
(assert (not honest_1))
(assert in_qr_1)
(assert (not cert_1))
(assert (> nonce_1 nonce_star))
(assert (= rest_nonce nonce_star))
(assert (= rest_spent spent_star))
(check-sat)
(pop 1)

(pop 1)

; ----------------------------------------------------------------------------
; PART B: Unfiltered Maximum Counterexample (Prop. C.1, N = 3, q = 2, f = 1)
; ----------------------------------------------------------------------------
(push 1)

(declare-const w_star Int)
(declare-const w_acc Int)
(declare-const w_mem Int)
(declare-const w_floor_B Int)
(declare-const w_b1 Int)
(declare-const w_h2 Int)
(declare-const w_unfiltered Int)

(assert (>= w_star 1))
(assert (> w_acc w_star))
(assert (= w_mem w_star))
(assert (= w_floor_B w_star))
(assert (= w_h2 w_star))
(assert (and (> w_b1 w_star) (<= w_b1 w_acc))) ; syntactically accepted Byzantine payload
(assert (>= w_unfiltered w_mem))
(assert (>= w_unfiltered w_floor_B))
(assert (>= w_unfiltered w_b1))
(assert (>= w_unfiltered w_h2))

(assert (or (= w_unfiltered w_mem) (= w_unfiltered w_floor_B)
            (= w_unfiltered w_b1) (= w_unfiltered w_h2)))

; Q4: Single Byzantine witness inflates restored watermark -> expected SAT
(assert (> w_unfiltered w_star))
(check-sat)

(pop 1)

; ----------------------------------------------------------------------------
; PART C: Release-Coupled Containment & Layer-1 Boundary (Eqs. (C.11)-(C.11a), Prop. B.6)
; ----------------------------------------------------------------------------
(push 1)

(declare-const K_t Bool)
(declare-const K_next Bool)
(declare-const Release_t Bool)

(declare-const e_lock Int)
(declare-const e_next Int)
(declare-const TrustedRecovery Bool)
(declare-const RevocationComplete Bool)
(declare-const ReplacementValid Bool)
(declare-const ContinuityValid Bool)
(declare-const k_min_c Int)
(declare-const kappa_gov_act Int)
(declare-const kappa_l1_act Int)
(declare-const kappa_total_act Int)
(declare-const RecoveryValid_next Bool)

(assert (= Release_t (and K_t (not K_next))))
(assert (= RecoveryValid_next
           (and TrustedRecovery
                (> e_next e_lock)
                RevocationComplete
                ReplacementValid
                ContinuityValid
                (>= kappa_gov_act k_min_c))))

; Model a requested release and a guard-driven state transition, not the property itself.
; Guard inputs remain abstract evidence; no proof of real verifier or persistence behavior.
(declare-const release_requested Bool)
(define-fun release_guard () Bool
  (and TrustedRecovery (> e_next e_lock) RevocationComplete ReplacementValid
       ContinuityValid (>= kappa_gov_act k_min_c)))
(assert (= K_next (and K_t (not (and release_requested release_guard)))))

; Prop. B.6 (Eq. (B.11)): kappa_total = min(kappa_gov, kappa_l1)
(assert (= kappa_total_act (ite (<= kappa_gov_act kappa_l1_act) kappa_gov_act kappa_l1_act)))
(assert (>= k_min_c 2))
(assert (>= kappa_gov_act 0))
(assert (>= kappa_l1_act 0))

; Q5: Unrecovered containment release is impossible -> expected UNSAT
(push 1)
(assert Release_t)
(assert (or (<= e_next e_lock)
            (not TrustedRecovery)
            (not RevocationComplete)
            (not ReplacementValid)
            (not ContinuityValid)
            (< kappa_gov_act k_min_c)))
(check-sat)
(pop 1)

; Q6: Wallet-side recovery does NOT prevent Layer-1 exposed-key collapse -> expected SAT
(push 1)
(assert Release_t)
(assert RecoveryValid_next)
(assert (= kappa_l1_act 0))
(assert (= kappa_total_act 0))
(check-sat)
(pop 1)

; Q7: Abstract legitimate release with adequate Layer-1 cut is satisfiable -> expected SAT
(push 1)
(assert Release_t)
(assert RecoveryValid_next)
(assert (>= kappa_l1_act k_min_c))
(assert (>= kappa_total_act k_min_c))
(check-sat)
(pop 1)

(pop 1)

; ----------------------------------------------------------------------------
; PART D: Theorem D.1 Baseline-Cut Equivalence & Eq. (D.12) Acceptance Envelope
; ----------------------------------------------------------------------------
(push 1)

(declare-const k_min_d Int)
(declare-const budget_b Int)
(declare-const f_size Int)

; Six baseline cuts across P = {spend, rotate, recover, migrate, emergency, L1}
(declare-const k0_spend Int)     (declare-const k0_rotate Int)
(declare-const k0_recover Int)   (declare-const k0_migrate Int)
(declare-const k0_emergency Int) (declare-const k0_l1 Int)
(declare-const k0_total Int)

; Six residual cuts after |F| = f_size <= b initiating root failures (Prop. B.1(ii))
(declare-const kf_spend Int)     (declare-const kf_rotate Int)
(declare-const kf_recover Int)   (declare-const kf_migrate Int)
(declare-const kf_emergency Int) (declare-const kf_l1 Int)
(declare-const kf_total Int)

(assert (>= k_min_d 1))
(assert (>= budget_b 0))
(assert (and (>= f_size 0) (<= f_size budget_b)))

; k0_total = min_{p in P} k0_p
(assert (<= k0_total k0_spend))     (assert (<= k0_total k0_rotate))
(assert (<= k0_total k0_recover))   (assert (<= k0_total k0_migrate))
(assert (<= k0_total k0_emergency)) (assert (<= k0_total k0_l1))
(assert (or (= k0_total k0_spend) (= k0_total k0_rotate) (= k0_total k0_recover)
            (= k0_total k0_migrate) (= k0_total k0_emergency) (= k0_total k0_l1)))

; Residual cut lower bounds from Prop. B.1(ii)
(assert (and (>= kf_spend 0)     (>= kf_spend (- k0_spend f_size))))
(assert (and (>= kf_rotate 0)    (>= kf_rotate (- k0_rotate f_size))))
(assert (and (>= kf_recover 0)   (>= kf_recover (- k0_recover f_size))))
(assert (and (>= kf_migrate 0)   (>= kf_migrate (- k0_migrate f_size))))
(assert (and (>= kf_emergency 0) (>= kf_emergency (- k0_emergency f_size))))
(assert (and (>= kf_l1 0)        (>= kf_l1 (- k0_l1 f_size))))

; kf_total = min_{p in P} kf_p (Eq. (D.2))
(assert (<= kf_total kf_spend))     (assert (<= kf_total kf_rotate))
(assert (<= kf_total kf_recover))   (assert (<= kf_total kf_migrate))
(assert (<= kf_total kf_emergency)) (assert (<= kf_total kf_l1))
(assert (or (= kf_total kf_spend) (= kf_total kf_rotate) (= kf_total kf_recover)
            (= kf_total kf_migrate) (= kf_total kf_emergency) (= kf_total kf_l1)))

; Eq. (D.12): Eight-conjunct architectural acceptance envelope
(declare-const StructuralSafe Bool)
(declare-const AvailabilityValid Bool)
(declare-const QuorumValid Bool)
(declare-const HardwareValid Bool)
(declare-const UncertaintyBounded Bool)
(declare-const TemporalSafe Bool)
(declare-const RecoveryValid Bool)
(declare-const ExposureBounded Bool)
(declare-const Accept_pi Bool)

(assert (= StructuralSafe (>= k0_total (+ k_min_d budget_b))))
(assert (= Accept_pi
           (and StructuralSafe AvailabilityValid QuorumValid HardwareValid
                UncertaintyBounded TemporalSafe RecoveryValid ExposureBounded)))

; Q8: Theorem D.1 sufficiency — baseline >= k_min + b cannot drop below k_min -> expected UNSAT
(push 1)
(assert StructuralSafe)
(assert (< kf_total k_min_d))
(check-sat)
(pop 1)

; Q9: Eq. (D.12) strictness — any single failed conjunct rejects architecture -> expected UNSAT
(push 1)
(assert Accept_pi)
(assert (or (not StructuralSafe) (not AvailabilityValid) (not QuorumValid)
            (not HardwareValid) (not UncertaintyBounded) (not TemporalSafe)
            (not RecoveryValid) (not ExposureBounded)))
(check-sat)
(pop 1)

; Q10: Abstract non-vacuity for target (k_min = 2, b = 1 => baseline >= 3) -> expected SAT
(push 1)
(assert (= k_min_d 2))
(assert (= budget_b 1))
(assert (= f_size 1))
(assert Accept_pi)
(assert (>= kf_total 2))
(check-sat)
(pop 1)

(pop 1)

; PART E: Independent mutation control. Removing the epoch guard admits a bad release.
(push 1)
(declare-const m_k Bool)
(declare-const m_next Bool)
(declare-const m_request Bool)
(declare-const m_epoch Int)
(declare-const m_lock Int)
(declare-const m_other_checks Bool)
(assert (= m_next (and m_k (not (and m_request m_other_checks)))))
(assert m_k)
(assert m_request)
(assert m_other_checks)
(assert (not m_next))
(assert (<= m_epoch m_lock))
(check-sat)
(pop 1)

; PART F: Bounded necessity witness, baseline cut 2, target 2, budget 1.
; A conjunctive two-root target is defeated by both roots; after one initiating
; failure only one additional root is needed. This is an explicit small witness,
; not a general necessity proof.
(push 1)
(declare-const f_a Bool)
(declare-const f_b Bool)
(assert (= (+ (ite f_a 1 0) (ite f_b 1 0)) 1))
(define-fun residual_count () Int (+ (ite f_a 0 1) (ite f_b 0 1)))
(assert (< residual_count 2))
(check-sat)
(pop 1)
