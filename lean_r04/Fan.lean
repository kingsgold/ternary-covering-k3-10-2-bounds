import Flip

namespace Cover
theorem line_cap (i j k : Nat) (h : triple i j k) (p : i = 2) :
    rad j = rad k ∧ rad j ≤ small j + small k := by
  unfold triple at h
  unfold rad small
  grind

theorem g_bounds (C : List X) (y : X) :
    0 ≤ good C y ∧ good C y ≤ 1 ∧
    (good C y = 1 → hit C y = 1 ∧ inner C y = 0) := by
  unfold good; split <;> grind

theorem fan_pair (C : List X) (x a b y : X) (pa : a ∈ C) (pb : b ∈ C)
    (ha : d 10 a x = 2) (hb : d 10 b x = 2)
    (h : ∀ z, rad (d 10 a z)+rad (d 10 b z) ≤ hit C z)
    (hy : d 10 x y = 1) :
    good C y + good C (flip 10 x y) + (rad (d 10 a y) + rad (d 10 b y)) ≤ 2 := by
  let z := flip 10 x y
  have la := line_cap _ _ _ (line x y a hy) ha
  have lb := line_cap _ _ _ (line x y b hy) hb
  have n (c w : X) (hc : c ∈ C) : small (d 10 c w) ≤ inner C w :=
    l_one C (fun q => small (d 10 q w)) (fun _ => nn_small _) c hc
  have ay := n a y pa
  have az := n a z pa
  have by' := n b y pb
  have bz := n b z pb
  have r (c : X) : rad (d 10 c y) ≤ 1 := by unfold rad; split <;> decide
  have ra := r a
  have rb := r b
  have yy := h y
  have zz := h z
  have u := g_bounds C y
  have v := g_bounds C z
  unfold z at az bz zz v
  by_cases gy : good C y = 1
  · have h1 := u.2.2 gy
    by_cases gz : good C (flip 10 x y) = 1
    · have h2 := v.2.2 gz; omega
    · omega
  · by_cases gz : good C (flip 10 x y) = 1
    · have h2 := v.2.2 gz; omega
    · omega

theorem one_fan (x a : X) (h : d 10 a x ≤ 2) :
    4 ≤ near 10 x (fun y => rad (d 10 a y)) := by
  simp only [d_symm a _, radial _ _ rad]
  rw [d_symm x a]
  have : d 10 a x = 0 ∨ d 10 a x = 1 ∨ d 10 a x = 2 := by omega
  rcases this with e|e|e <;> rw [e] <;> decide

theorem fan (C : List X) (x : X) (h : 2 ≤ hit C x) : near 10 x (good C) ≤ 16 := by
  obtain ⟨a,pa,b,pb,ha,hb,h2⟩ := two C x h
  have a1 := one_fan x a ha
  have b1 := one_fan x b hb
  have shortcut (i j : X) (hi : d 10 i x ≤ 1)
      (hj : 4 ≤ near 10 x (fun y => rad (d 10 j y)))
      (both : ∀ y, rad (d 10 i y) + rad (d 10 j y) ≤ hit C y) : near 10 x (good C) ≤ 16 := by
    have e (y : X) (p : d 10 x y = 1) : good C y + rad (d 10 j y) ≤ 1 := by
      have r := line x y i p
      unfold triple at r
      have g := g_bounds C y
      have t0 := both y
      have : rad (d 10 i y) = 1 := by simp [rad,show d 10 i y ≤ 2 by omega]
      have : rad (d 10 j y) ≤ 1 := by unfold rad; split <;> decide
      omega
    have cut := n_le x (fun y => good C y + rad (d 10 j y)) (fun _ => 1) e
    rw [n_add,n_const] at cut
    have key : near 10 x (good C) + 4 ≤ 20*1 :=
      Int.le_trans (Int.add_le_add (Int.le_refl _) hj) cut
    omega
  by_cases ai : d 10 a x ≤ 1
  · exact shortcut a b ai b1 h2
  by_cases bi : d 10 b x ≤ 1
  · exact shortcut b a bi a1 (fun y => by rw [Int.add_comm]; exact h2 y)
  have bound := n_le x
    (fun y => good C y + good C (flip 10 x y) + (rad (d 10 a y) + rad (d 10 b y)))
    (fun _ => 2) (fun y hy => fan_pair C x a b y pa pb (by omega) (by omega) h2 hy)
  simp only [n_add,n_flip,n_const] at bound
  omega

theorem residual (C : List X) (x : X) (cover : Covers C) (h : good C x = 1) :
    2 ≤ near 10 x (t C) := by
  have shift (c : X) : step 10 rad (d 10 x c) =
      4*rad (d 10 c x) + 16*small (d 10 c x) + 3*(if d 10 c x = 3 then 1 else 0) := by
    rw [d_symm c x]
    exact ten (p:=fun j => step 10 rad j =
      4*rad j + 16*small j + 3*(if j = 3 then 1 else 0)) _ (d_le x c) (by decide)
  have a : near 10 x (hit C) = 4*hit C x + 16*inner C x +
       3*L C (fun c => if d 10 c x = 3 then 1 else 0) := by
    unfold hit inner
    rw [n_list x C (fun y c => rad (d 10 c y))]
    simp only [← l_mul,← l_add]
    apply l_congr; intro c
    rw [← shift]
    simp only [d_symm c _,radial _ _ rad]
  have p := (g_bounds C x).2.2 h
  have nn := n_le x (fun _ => 0) (t C) (fun y _ => t_nn cover y)
  unfold t at nn ⊢
  rw [n_const,n_sub,n_const] at nn
  rw [n_sub,n_const]
  omega
end Cover
