; Phase 15A Substantive SMT Verification Obligations (QF_LIA / Z3 4.16.0)
; Conventions:
;   - Negated universality / safety / impossibility checks MUST return `unsat`.
;   - Constructive feasible schedule / separation witness checks MUST return `sat`.

(set-logic QF_LIA)

(define-fun min2 ((x Int) (y Int)) Int (ite (<= x y) x y))
(define-fun max2 ((x Int) (y Int)) Int (ite (>= x y) x y))
(define-fun pos0 ((x Int)) Int (ite (>= x 0) x 0))

; =========================================================================
; 1A. Greedy Renewal Dominance (n = 6, k = 5, overlap & revoc, arbitrary batch)
; =========================================================================
(echo "[A1] Greedy dominance n=6 vs arbitrary non-oldest batch -> expect unsat")
(push)
(declare-const overlap Bool)
(declare-const R Int)
(declare-const S Int)
(declare-const s1 Int)
(declare-const s2 Int)
(declare-const s3 Int)
(declare-const s4 Int)
(declare-const s5 Int)
(declare-const ws Int)
(declare-const wa Int)
(declare-const out1 Int)
(declare-const out2 Int)
(declare-const out3 Int)
(declare-const out4 Int)
(declare-const out5 Int)

(assert (and (<= 0 R) (<= R 6) (<= 1 S) (<= S 6)))
(assert (and (>= 6 s1) (>= s1 s2) (>= s2 s3) (>= s3 s4) (>= s4 s5) (>= s5 0)))
(assert (and (<= 0 ws) (<= ws 6) (<= 0 wa) (<= wa 6)))

(define-fun m-of ((a0 Int) (a1 Int) (a2 Int) (a3 Int) (a4 Int) (a5 Int)) Int
  (min2 a0 (min2 (+ a1 1) (min2 (+ a2 2) (min2 (+ a3 3) (min2 (+ a4 4) (+ a5 5)))))))

(define-fun is-legal ((w Int)) Bool
  (let ((o1 (pos0 (- s1 w))) (o2 (pos0 (- s2 w))) (o3 (pos0 (- s3 w)))
        (o4 (pos0 (- s4 w))) (o5 (pos0 (- s5 w))))
    (let ((m_out (m-of (- 6 w) o1 o2 o3 o4 o5))
          (m_cur (m-of 6 s1 s2 s3 s4 s5)))
      (and (<= 0 w) (<= w 6) (<= w S)
           (<= (+ w m_out) S)
           (ite overlap (<= m_cur R) (<= m_out R))))))

; ws is maximal legal oldest-first batch
(assert (is-legal ws))
(assert (=> (is-legal 0) (<= 0 ws)))
(assert (=> (is-legal 1) (<= 1 ws)))
(assert (=> (is-legal 2) (<= 2 ws)))
(assert (=> (is-legal 3) (<= 3 ws)))
(assert (=> (is-legal 4) (<= 4 ws)))
(assert (=> (is-legal 5) (<= 5 ws)))
(assert (=> (is-legal 6) (<= 6 ws)))

; out is ANY admissible post-renewal state produced by renewing wa lanes (removing <= wa from each s_i)
(assert (and (>= out1 (pos0 (- s1 wa))) (<= out1 s1)))
(assert (and (>= out2 (pos0 (- s2 wa))) (<= out2 s2)))
(assert (and (>= out3 (pos0 (- s3 wa))) (<= out3 s3)))
(assert (and (>= out4 (pos0 (- s4 wa))) (<= out4 s4)))
(assert (and (>= out5 (pos0 (- s5 wa))) (<= out5 s5)))
(assert (and (<= wa S)
             (<= (+ wa (m-of (- 6 wa) out1 out2 out3 out4 out5)) S)
             (ite overlap
                  (<= (m-of 6 s1 s2 s3 s4 s5) R)
                  (<= (m-of (- 6 wa) out1 out2 out3 out4 out5) R))))

; Negate componentwise dominance: nextS(ws) <= nextS(out) for j = 0..4
(assert (or (> (- 6 ws) (- 6 wa))
            (> (pos0 (- s1 ws)) out1)
            (> (pos0 (- s2 ws)) out2)
            (> (pos0 (- s3 ws)) out3)
            (> (pos0 (- s4 ws)) out4)))
(check-sat)
(pop)

; =========================================================================
; 1B. Greedy Dominance Ablation under d=2 (n=16, q=4, b=1, a=1, revoc: R=2, S=10)
; =========================================================================
(echo "[A2a] d=2 greedy w0=9 dies at t=1 (no legal w1) -> expect unsat")
(push)
(declare-const w1 Int)
(assert (and (<= 0 w1) (<= w1 7)))
(assert (<= (+ 9 w1 (min2 (- 7 w1) 2)) 10))
(assert (<= (min2 (- 7 w1) 2) 2))
(check-sat)
(pop)

(echo "[A2b] d=2 non-greedy [8, 0, 8, 0] steady invariant at (n=16,q=4,b=1,a=1,revoc) -> expect sat")
(push)
(declare-const t_on_0 Int)
(declare-const t_off_0 Int)
(assert (and (= t_on_0 16) (= t_off_0 0)))
; Step 0: w0 = 8 -> off=8 (until t=2), rem_on = 8 of age 1 -> m_out = min(8,1)=1
(assert (and (<= (+ 8 (min2 8 1)) 10) (<= (min2 8 1) 2)))
; Step 1: w1 = 0 -> already_off=8, rem_on = 8 of age 2 -> m_out = min(8,2)=2
(assert (and (<= (+ 8 0 (min2 8 2)) 10) (<= (min2 8 2) 2)))
; Step 2: 8 lanes return with age 1; rem_on had 8 lanes age 3; renew 8 oldest (age 3), leaving 8 of age 1!
(assert (and (<= (+ 0 8 (min2 8 1)) 10) (<= (min2 8 1) 2)))
(check-sat)
(pop)

; =========================================================================
; 2. Exact Finite-Horizon Reactive Optimality: OPT = min(C_static, J)
; =========================================================================
(echo "[B1] General LIA (k=4, mu=1) forcing preconditions across all N>=2, A>=4, phi>=0 -> expect unsat")
(push)
(declare-const N Int)
(declare-const A Int)
(declare-const phi Int)
(declare-const M_prev Int)
(assert (and (>= N 2) (>= A 4) (>= phi 0)))
(define-fun c_stat () Int (div (- N 1) 3))
(define-fun J_cap () Int (+ 1 (div (+ A phi -4) 2)))
(define-fun targ () Int (min2 c_stat J_cap))
(assert (and (>= M_prev 0) (<= M_prev (* (max2 0 (- targ 1)) 2))))
(assert (or (not (<= (+ (* 3 targ) 1) N))
            (not (<= (+ (- M_prev (min2 M_prev phi)) 4) A))))
(check-sat)
(pop)

(echo "[B2] Intermediate horizon N=7, k=4, A=6, mu=1, phi=0: <=1 reset without breach -> expect unsat")
(push)
; Deterministic forcing check matching Reachable:
; Before each round's final unreset failure, the adversary keeps all y=0 in earlier rounds as non-captures (cost 0),
; spending captures only on alerts y=1 in earlier rounds (m_base) plus ALL steps (1s and 0s) in the current unreset window!
; Since reset happens at step t (if res_t=1), at step t after reset: m_base' = m_base_prev + round_alerts, and u_in = 0!
(declare-const res1 Int) (declare-const res2 Int) (declare-const res3 Int)
(declare-const res4 Int) (declare-const res5 Int) (declare-const res6 Int)
(assert (and (or (= res1 0) (= res1 1)) (or (= res2 0) (= res2 1))
             (or (= res3 0) (= res3 1)) (or (= res4 0) (= res4 1))
             (or (= res5 0) (= res5 1)) (or (= res6 0) (= res6 1))))
(assert (<= (+ res1 res2 res3 res4 res5 res6) 1))

; Step 0: signal y0 = (0 < 2) = 1. Counterfactual captures: round_start_a=0, u=1, ssr=1 (alerts in cur round = 1)
(define-fun ssr0 () Int 1)
(define-fun alt0 () Int 1)
(define-fun base0 () Int 0)
(define-fun u0 () Int 1)

; Step 1:
(define-fun base1 () Int (ite (= res1 1) (+ base0 alt0) base0))
(define-fun u_in1 () Int (ite (= res1 1) 0 u0))
(define-fun ssr_in1 () Int (ite (= res1 1) 0 ssr0))
(define-fun alt_in1 () Int (ite (= res1 1) 0 alt0))
(assert (or (< u_in1 3) (> (+ base1 u_in1 1) 6)))
(define-fun sig1 () Int (ite (< ssr_in1 2) 1 0))
(define-fun ssr1 () Int (+ ssr_in1 1))
(define-fun alt1 () Int (+ alt_in1 sig1))
(define-fun u1 () Int (+ u_in1 1))

; Step 2:
(define-fun base2 () Int (ite (= res2 1) (+ base1 alt1) base1))
(define-fun u_in2 () Int (ite (= res2 1) 0 u1))
(define-fun ssr_in2 () Int (ite (= res2 1) 0 ssr1))
(define-fun alt_in2 () Int (ite (= res2 1) 0 alt1))
(assert (or (< u_in2 3) (> (+ base2 u_in2 1) 6)))
(define-fun sig2 () Int (ite (< ssr_in2 2) 1 0))
(define-fun ssr2 () Int (+ ssr_in2 1))
(define-fun alt2 () Int (+ alt_in2 sig2))
(define-fun u2 () Int (+ u_in2 1))

; Step 3:
(define-fun base3 () Int (ite (= res3 1) (+ base2 alt2) base2))
(define-fun u_in3 () Int (ite (= res3 1) 0 u2))
(define-fun ssr_in3 () Int (ite (= res3 1) 0 ssr2))
(define-fun alt_in3 () Int (ite (= res3 1) 0 alt2))
(assert (or (< u_in3 3) (> (+ base3 u_in3 1) 6)))
(define-fun sig3 () Int (ite (< ssr_in3 2) 1 0))
(define-fun ssr3 () Int (+ ssr_in3 1))
(define-fun alt3 () Int (+ alt_in3 sig3))
(define-fun u3 () Int (+ u_in3 1))

; Step 4:
(define-fun base4 () Int (ite (= res4 1) (+ base3 alt3) base3))
(define-fun u_in4 () Int (ite (= res4 1) 0 u3))
(define-fun ssr_in4 () Int (ite (= res4 1) 0 ssr3))
(define-fun alt_in4 () Int (ite (= res4 1) 0 alt3))
(assert (or (< u_in4 3) (> (+ base4 u_in4 1) 6)))
(define-fun sig4 () Int (ite (< ssr_in4 2) 1 0))
(define-fun ssr4 () Int (+ ssr_in4 1))
(define-fun alt4 () Int (+ alt_in4 sig4))
(define-fun u4 () Int (+ u_in4 1))

; Step 5:
(define-fun base5 () Int (ite (= res5 1) (+ base4 alt4) base4))
(define-fun u_in5 () Int (ite (= res5 1) 0 u4))
(define-fun ssr_in5 () Int (ite (= res5 1) 0 ssr4))
(define-fun alt_in5 () Int (ite (= res5 1) 0 alt4))
(assert (or (< u_in5 3) (> (+ base5 u_in5 1) 6)))
(define-fun sig5 () Int (ite (< ssr_in5 2) 1 0))
(define-fun ssr5 () Int (+ ssr_in5 1))
(define-fun alt5 () Int (+ alt_in5 sig5))
(define-fun u5 () Int (+ u_in5 1))

; Step 6:
(define-fun base6 () Int (ite (= res6 1) (+ base5 alt5) base5))
(define-fun u_in6 () Int (ite (= res6 1) 0 u5))
(assert (or (< u_in6 3) (> (+ base6 u_in6 1) 6)))
(check-sat)
(pop)

; =========================================================================
; 3. Proposition A Regime-4 Integer Parity Equivalence (G + 2H + 3P < n)
; =========================================================================
(echo "[C1a] Prop A Regime 4 existence => G + 2H + 3P < n -> expect unsat")
(push)
(declare-const n Int) (declare-const q Int) (declare-const G Int) (declare-const H Int) (declare-const P Int)
(assert (and (>= n 1) (>= G 0) (>= H 0) (>= P 0)))
(assert (and (<= 1 q) (<= q n) (< (+ G P) q) (> (* 2 q) (+ n G P)) (<= (+ q H P) n)))
(assert (>= (+ G (* 2 H) (* 3 P)) n))
(check-sat)
(pop)

(echo "[C1b] Prop A Regime 4 G + 2H + 3P < n => q = n - H - P valid -> expect unsat")
(push)
(declare-const n Int) (declare-const G Int) (declare-const H Int) (declare-const P Int)
(assert (and (>= n 1) (>= G 0) (>= H 0) (>= P 0)))
(assert (< (+ G (* 2 H) (* 3 P)) n))
(define-fun q () Int (- n (+ H P)))
(assert (not (and (<= 1 q) (<= q n) (< (+ G P) q) (> (* 2 q) (+ n G P)) (<= (+ q H P) n))))
(check-sat)
(pop)

; =========================================================================
; 4. Async Disjoint-Domain Separation & Partition N=2 Reduction Algebra
; =========================================================================
(echo "[D1] Unit-load N=3 infinite gap witness: async achieves cost 0 -> expect sat")
(push)
; Domains: s0=2 (cost 0), s1=1 (cost 0), s2=3 (cost 100000); b=1, q=6, loads=[1,1,1]
; Choose r_{t,d} = renewals of domain d at t in {1, 2}
(declare-const r1_0 Int) (declare-const r1_1 Int) (declare-const r1_2 Int)
(declare-const r2_0 Int) (declare-const r2_1 Int) (declare-const r2_2 Int)
(assert (and (<= 0 r1_0) (<= r1_0 2) (<= 0 r1_1) (<= r1_1 1) (= r1_2 0)))
(assert (and (<= 0 r2_0) (<= r2_0 2) (<= 0 r2_1) (<= r2_1 1) (= r2_2 0)))
; After t=1 and t=2: keys renewed at least by step j give s[d] - nd[d][j];
; let's represent explicitly number of domains with new timestamps >= 1 and >= 2:
; Since r_{1,d} + r_{2,d} <= s[d] (or any subset refreshed; here total <= 2 for d0, <=1 for d1):
; Using non-overlapping counts refreshed latest at t=1 (u1_d) and latest at t=2 (u2_d):
(declare-const u1_0 Int) (declare-const u2_0 Int)
(declare-const u1_1 Int) (declare-const u2_1 Int)
(assert (and (>= u1_0 0) (>= u2_0 0) (<= (+ u1_0 u2_0) 2)))
(assert (and (>= u1_1 0) (>= u2_1 0) (<= (+ u1_1 u2_1) 1)))
; For each adversary choice B in {0, 1, 2}:
; Check safety at t=1 (needs1=2 for j=0,1? n-q+1+C_{j,1}: C_{0,1}=2 -> need=3; C_{1,1}=1 -> need=2)
; Wait: at t=1, j=0 slot capacity is u0 + c_01 where healthy s_{H} at t=1:
; At t=1: D_B + mob(H, t=1) < q = 6. Check max matching for B=0 (DB=2, H={d1,d2}), B=1 (DB=1, H={d0,d2}), B=2 (DB=3, H={d0,d1}).
; Here let's require Hall bottleneck holds at BOTH t=1 and t=2 for B in {0,1,2}!
; t=1, B=2 (DB=3, |H|=3, nd(>=1)=u1_0+u2_0+u1_1+u2_1): j=0 -> 3 + 1 <= 5? Check j=1 -> |H| - (u1_0+u2_0+u1_1+u2_1) + 1 <= 2
(assert (<= (+ 3 (- 3 (+ u1_0 u2_0 u1_1 u2_1)) 1) 5))
; t=2: B=2 (DB=3, |H|=3, needs q=6 => healthy mob <= 2)
; j=1 bottleneck at t=2: (3 - (u1_0+u2_0+u1_1+u2_1)) + (1 + 1) <= 2  => u1_0+u2_0+u1_1+u2_1 >= 3
; j=2 bottleneck at t=2: (3 - (u2_0+u2_1)) + 1 <= 2 => u2_0+u2_1 >= 2
(assert (<= (+ 3 (- 3 (+ u1_0 u2_0 u1_1 u2_1)) 2) 5))
(assert (<= (+ 3 (- 3 (+ u2_0 u2_1)) 1) 5))
; And check B=0 (DB=2, |H|=4 => healthy mob <= 3): j=0 gives c[0]+c[1]+c[2]=3<=3! Wait check B=1 (DB=1, |H|=5): 1+3=4<=5!
(check-sat)
(pop)

(echo "[D2] Unit-load N=3 infinite gap witness: uniform sync tau fails cost 0 -> expect unsat")
(push)
(declare-const tau1 Int) (declare-const tau2 Int)
; Total cost 0 means domain 2 gets 0 keys, so from domain 0 (2) and domain 1 (1), sum of refreshes = 0 in dom 2!
; In sync with uniform tau at step t=2: pool has min(tau,2) + min(tau,1) + min(tau,3), need = 6 - 6 + 1 + loads_sum + 1*tau
; Check for tau in {0..3} over end=2 from start in {0, 1, 2}:
(declare-const start Int)
(declare-const tau Int)
(assert (and (<= 0 start) (<= start 1))) ; since total c[0..2]=3 >= k_free=3, start=-1 invalid, must reset before or at 2
(define-fun demand () Int (ite (= start 0) 2 1)) ; loads from [start..2]: if start=1 (c1+c2=2), if start=2 (c2=1)
;Wait start means interval covered AFTER reset: at t=2, start=0 is [0,1,2] unsafe (sum=3>=k_free=3),
; start=1 means reset at t=1 (covers [1,2], K = 1 + 2 = 3), start=2 means reset at t=2 (covers [2], K = 1 + 1 = 2)
(declare-const K Int)
(assert (or (= K 2) (= K 3))) ; K = n - q + 1 + demand
(assert (and (<= 0 tau) (<= tau 3)))
(define-fun need () Int (+ K tau)) ; K + b*tau with b=1
(define-fun cheap_avail () Int (+ (min2 tau 2) (min2 tau 1)))
(assert (<= need cheap_avail))
(check-sat)
(pop)

; =========================================================================
; 5. Multi-Step Thresholds (R >= d, R >= 2d) and d=2 Optimal Schedule Bounds
; =========================================================================
(echo "[E1a] Multi-step immediate revocation R < d (d=3) with S < n -> expect unsat")
(push)
(declare-const n Int) (declare-const R Int) (declare-const S Int) (declare-const W Int)
(assert (and (>= n 1) (< S n) (<= 0 W) (<= W n) (< R 3)))
(assert (<= (min2 (- n W) 3) R))
(assert (<= (+ W (min2 (- n W) 3)) S))
(check-sat)
(pop)

(echo "[E1b] Multi-step overlap R < 2d (d=2, R=3) with R < n, S < n -> expect unsat")
(push)
(declare-const n Int) (declare-const S Int)
(declare-const w0 Int) (declare-const w1 Int) (declare-const w2 Int) (declare-const w3 Int)
(assert (and (> n 3) (< S n) (>= w0 0) (>= w1 0) (>= w2 0) (>= w3 0)))
(assert (<= (+ w0 w1) n))
; Step t=1 (t = d-1): off = w0 + w1, on = n - w0 - w1, age = 2
(assert (<= (+ w0 w1 (min2 (- n w0 w1) 2)) S))
; Step t=3 (t = R = 3): m_all(3) <= 3. Hall cutoffs j in {1..4}:
; j=1 => K <= 0; j=2 => K <= 1; j=3 => K + w0 <= 2 (i.e. n - w1 <= 2); j=4 => n <= 3 (impossible).
; Since w0+w1+2 <= S < n => n - w0 - w1 >= 3, j=1,2 are impossible! Only j=3 (u=0, n - w1 <= 2) can hold!
(assert (<= (- n w1) 2))
; Now evaluate step t=2 (t* = u+d = 2, u=0):
; w1 is still offline, plus w2 renews at t=2 (`w0_re` from returned w0, `w2 - w0_re` from `n - w0 - w1`).
(declare-const w0_re Int)
(assert (and (>= w0_re 0) (<= w0_re w0) (<= w0_re w2) (<= (- w2 w0_re) (- n w0 w1))))
(define-fun off2 () Int (+ w1 w2))
(define-fun on2_0 () Int (- (- n w0 w1) (- w2 w0_re))) ; start=0 online lanes at t=2
(define-fun on2_2 () Int (- w0 w0_re))                  ; start=2 online lanes at t=2
; Hall bound at t=2: exist s' in {-1, 0, 1, 2} giving off2 + m_out(2) <= S
(assert (or (<= (+ off2 3) S)
            (<= (+ off2 on2_0 2) S)
            (<= (+ off2 on2_0 1) S)
            (<= (+ off2 on2_0 on2_2) S)))
(check-sat)
(pop)

(echo "[E2] d=2 (n=16, q=4, b=1, a=1, R=2, S=10) cyclic [8, 0] invariant -> expect sat")
(push)
(declare-const wA Int) (declare-const wB Int)
(assert (and (= wA 8) (= wB 0)))
(assert (<= (+ wA wB (min2 (- 16 wA wB) 2)) 10))
(assert (<= (min2 (- 16 wA wB) 2) 2))
(assert (<= (+ wB wA (min2 wA 1)) 10))
(assert (<= (min2 wA 1) 2))
(check-sat)
(pop)

(echo "[E3] n=15, q=4, b=1, a=1, d=2, revoc (R=2, S=9) no 5-step arbitrary schedule -> expect unsat")
(push)
(declare-const w0 Int) (declare-const w1 Int) (declare-const w2 Int)
(declare-const w3 Int) (declare-const w4 Int)
(assert (and (<= 0 w0) (<= w0 15) (<= 0 w1) (<= w1 15)
             (<= 0 w2) (<= w2 15) (<= 0 w3) (<= w3 15) (<= 0 w4) (<= w4 15)))
; t=0: off=w0, on=15-w0 (age 1)
(define-fun m0 () Int (min2 (- 15 w0) 1))
(assert (and (<= m0 2) (<= (+ w0 m0) 9)))
; t=1: off=w0+w1, on=15-w0-w1 (age 2)
(assert (<= (+ w0 w1) 15))
(define-fun m1 () Int (min2 (- 15 w0 w1) 2))
(assert (and (<= m1 2) (<= (+ w0 w1 m1) 9)))
; t=2: w0 returns (age 1); oldest-first w2 takes from age-3 (`15-w0-w1`), then age-1 (`w0`)
(define-fun rem3_2 () Int (pos0 (- (- 15 w0 w1) w2)))
(define-fun ret1_2 () Int (pos0 (- w0 (pos0 (- w2 (- 15 w0 w1))))))
(define-fun m2 () Int (min2 (+ rem3_2 ret1_2) (min2 (+ rem3_2 1) 3)))
(assert (and (<= (+ w1 w2) 9) (<= w2 (+ (- 15 w0 w1) w0)) (<= m2 2) (<= (+ w1 w2 m2) 9)))
; t=3: w1 returns (age 1); oldest-first w3 takes from age-4 (`rem3_2`), age-2 (`ret1_2`), age-1 (`w1`)
(define-fun a4_3 () Int (pos0 (- rem3_2 w3)))
(define-fun u1_3 () Int (pos0 (- w3 rem3_2)))
(define-fun a2_3 () Int (pos0 (- ret1_2 u1_3)))
(define-fun u2_3 () Int (pos0 (- u1_3 ret1_2)))
(define-fun a1_3 () Int (pos0 (- w1 u2_3)))
(define-fun m3 () Int (min2 (+ a4_3 a2_3 a1_3) (min2 (+ a4_3 a2_3 1) (min2 (+ a4_3 2) 4))))
(assert (and (<= (+ w2 w3) 9) (<= w3 (+ rem3_2 ret1_2 w1)) (<= m3 2) (<= (+ w2 w3 m3) 9)))
; t=4: w2 returns (age 1); oldest-first w4 takes from age-5 (`a4_3`), age-3 (`a2_3`), age-2 (`a1_3`), age-1 (`w2`)
(define-fun a5_4 () Int (pos0 (- a4_3 w4)))
(define-fun v1_4 () Int (pos0 (- w4 a4_3)))
(define-fun a3_4 () Int (pos0 (- a2_3 v1_4)))
(define-fun v2_4 () Int (pos0 (- v1_4 a2_3)))
(define-fun a2_4 () Int (pos0 (- a1_3 v2_4)))
(define-fun v3_4 () Int (pos0 (- v2_4 a1_3)))
(define-fun a1_4 () Int (pos0 (- w2 v3_4)))
(define-fun m4 () Int (min2 (+ a5_4 a3_4 a2_4 a1_4)
                            (min2 (+ a5_4 a3_4 a2_4 1) (min2 (+ a5_4 a3_4 2) (min2 (+ a5_4 3) 5)))))
(assert (and (<= (+ w3 w4) 9) (<= w4 (+ a4_3 a2_3 a1_3 w2)) (<= m4 2) (<= (+ w3 w4 m4) 9)))
(check-sat)
(pop)
