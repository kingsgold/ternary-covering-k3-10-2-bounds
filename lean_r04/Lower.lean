import Loss

/- No hypothesis on the support, multiplicities, coordinates or symmetry of C. -/
namespace Cover

theorem intersection (j : Nat) (hj : j ≤ 10) : 41*rad j ≤ gram j :=
  ten (p:=fun i => 41*rad i ≤ gram i) j hj (by decide)

theorem crowded (C : List X) (x : X) :
    41 * hit C x ≤ bd x (hit C) := by
  have b (c : X) : 41 * rad (d 10 c x) ≤ gram (d 10 x c) := by
    rw [d_symm c x]
    exact intersection _ (d_le x c)
  have s := l_le C b
  rw [l_mul] at s
  have z : bd x (hit C) = L C (fun c => gram (d 10 x c)) := by
    simp only [bd,hit,← l_mul]
    rw [sl C (fun y c => rad (d 10 x y) * rad (d 10 c y))]
    simp only [pair_count]
  rw [z]
  exact s

theorem peak {C : List X} (h : Covers C) (limit : budget C ≤ 1200) (x : X) :
    t C x ≤ 14 := by
  have z (y : X) :
      rad (d 10 x y) * (18*hit C y-52) ≤ loss (t C y) := by
    by_cases p : d 10 x y ≤ 2
    · simp only [rad,p,↓reduceIte,Int.one_mul]
      unfold loss pos t
      split <;> omega
    · simp only [rad,p,↓reduceIte,Int.zero_mul]
      exact l0 _ (t_nn h y)
  have bound := s_le z
  have e : 18*bd x (hit C) - 52*S 10 (fun y => rad (d 10 x y)) ≤ budget C := by
    unfold bd budget
    rw [← s_mul,← s_mul,← s_sub]
    refine Int.le_trans ?_ bound
    apply s_le
    intro y
    exact Int.le_of_eq (by grind)
  rw [total_rad] at e
  have b := crowded C x
  unfold t
  omega

theorem quadratic (i : Int) (hn : 0 ≤ i) (hi : i ≤ 14) :
    i * (i-1) ≤ loss i := by
  by_cases small : i ≤ 1
  · have e : i=0 ∨ i=1 := by omega
    rcases e with e|e <;> rw [e] <;> decide
  · have z := Int.mul_nonneg (show 0 ≤ i-2 by omega) (show 0 ≤ 17-i by omega)
    have a : loss i = 18*i-34 := by unfold loss pos; split <;> omega
    rw [a]
    grind

theorem local_bound {C : List X} (h : Covers C) (limit : budget C ≤ 1200) :
    Q C ≤ budget C :=
  s_le fun x => quadratic _ (t_nn h x) (peak h limit x)

theorem lower (C : List X) (h : Covers C) : 324 ≤ C.length := by
  by_cases done : 324 ≤ C.length
  · exact done
  have b := allowance h
  have l : budget C ≤ 1200 := by omega
  have a := local_bound h l
  have zero : 0 ≤ budget C := by
    have w := s_le (f:=fun _ => 0) (g:=fun x => loss (t C x)) (fun x => l0 _ (t_nn h x))
    rw [s10] at w
    exact w
  have m : (C.length:Int) = 323 := by omega
  have r := moment_bound C
  rw [m] at r
  omega

theorem ternary_radius_two (C : List (W 10))
    (coverage : ∀ x : W 10, ∃ c ∈ C, d 10 c x ≤ 2) :
    324 ≤ C.length := lower C coverage

end Cover

#print axioms Cover.pair_count
#print axioms Cover.positive
#print axioms Cover.dual_ok
#print axioms Cover.moment_bound
#print axioms Cover.fan
#print axioms Cover.residual
#print axioms Cover.allowance
#print axioms Cover.peak
#print axioms Cover.local_bound
#print axioms Cover.ternary_radius_two
