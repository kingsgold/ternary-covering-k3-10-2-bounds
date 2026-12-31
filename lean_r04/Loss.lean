import Fan

namespace Cover
def pos (i : Int) : Int := if i>0 then 1 else 0
def cut (C : List X) (x : X) := min (t C x) 2
def loss (i : Int) := 18*i - 2*pos i - 16*min i 2
def budget (C : List X) := S 10 fun x => loss (t C x)

theorem l0 (i : Int) (h : 0 ≤ i) : 0 ≤ loss i := by
  unfold loss pos; split <;> omega

theorem clip {n : Nat} (f : W n → Int) (h : ∀ x, 0 ≤ f x) :
    min (S n f) 2 ≤ S n (fun x => min (f x) 2) := by
  induction n with
  | zero => exact Int.le_refl _
  | succ n ih =>
    have h0 (u : T) : 0 ≤ S n (fun x => f (u,x)) := by
      have p := s_le (n:=n) (f:=fun _ => 0) (g:=fun x => f (u,x)) (fun x => h (u,x))
      simpa [s_const] using p
    have a := ih (fun x => f (.a,x)) (fun x => h (.a,x))
    have b := ih (fun x => f (.b,x)) (fun x => h (.b,x))
    have c := ih (fun x => f (.c,x)) (fun x => h (.c,x))
    have p := h0 .a
    have q := h0 .b
    have r := h0 .c
    rw [S,S]
    omega

variable {C : List X}
theorem sufficient (h : Covers C) (x : X) (g : good C x = 1) :
    2 ≤ near 10 x (cut C) := by
  have r := residual C x h g
  have nn (y : X) : 0 ≤ eq1 (d 10 x y) * t C y :=
    Int.mul_nonneg (by unfold eq1; split <;> decide) (t_nn h _)
  have bound := clip _ nn
  have z : near 10 x (cut C) =
      S 10 (fun y => min (eq1 (d 10 x y) * t C y) 2) := by
    apply s_congr; intro y
    unfold eq1 cut
    split <;> simp [show min (0:Int) 2 = 0 by decide]
  rw [z]
  unfold near at r
  omega

theorem send (h : Covers C) (x : X) :
    2 ≤ 2*inner C x + 2*pos (t C x) + good C x * near 10 x (cut C) := by
  have p := inn_nn C x
  have q := t_nn h x
  by_cases g : good C x=1
  · rw [g,Int.one_mul]
    have u := sufficient h x g
    unfold pos; split <;> omega
  · have u : good C x=0 := by have := g_bounds C x; omega
    rw [u,Int.zero_mul]
    unfold good at g
    unfold pos t at *
    split at g <;> split <;> omega

theorem receive (h : Covers C) (x : X) :
    cut C x * near 10 x (good C) ≤ 16*cut C x := by
  have p := t_nn h x
  by_cases g : t C x=0
  · simp [cut,g,show min (0:Int) 2 = 0 by decide]
  · have b : 2 ≤ hit C x := by unfold t at g p; omega
    rw [Int.mul_comm 16]
    exact Int.mul_le_mul_of_nonneg_left (fan C x b) (by unfold cut; omega)

theorem flow (f g : X → Int) :
    S 10 (fun x => f x * near 10 x g) = S 10 (fun x => g x * near 10 x f) := by
  unfold near
  simp only [← s_mul]
  rw [exchange (fun x y => f x * (eq1 (d 10 x y) * g y))]
  apply s_congr; intro y
  apply s_congr; intro x
  rw [d_symm x y]
  grind

theorem allowance (h : Covers C) :
    budget C ≤ 3660*(C.length:Int) - 20*59049 := by
  have a := s_le (f:=fun _ => 2) (g:=fun x =>
      2*inner C x + 2*pos (t C x) + good C x * near 10 x (cut C)) (send h)
  rw [s10,s_add,s_add,s_mul,s_mul,inside,flow (good C) (cut C)] at a
  have b := s_le (f:=fun x => cut C x * near 10 x (good C)) (g:=fun x => 16*cut C x) (receive h)
  rw [s_mul] at b
  have e : budget C = 18*S 10 (t C) - 2*S 10 (fun y => pos (t C y)) - 16*S 10 (cut C) := by
    unfold budget loss cut
    simp only [s_sub,s_mul]
  rw [e,excess]
  omega
end Cover
