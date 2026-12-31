import Moment

namespace Cover
def hit (C : List X) (x : X) := L C fun c => rad (d 10 c x)
def inner (C : List X) (x : X) := L C fun c => small (d 10 c x)
def t (C : List X) (x : X) := hit C x - 1
def Covers (C : List X) := ∀ x : X, ∃ c ∈ C, d 10 c x ≤ 2
def good (C : List X) (x : X) : Int :=
  if hit C x = 1 ∧ inner C x = 0 then 1 else 0
def Q (C : List X) := S 10 fun x => t C x * (t C x - 1)

variable {α : Type} {C : List X}
theorem l_nn (D : List α) (f : α → Int) (h : ∀ x, 0 ≤ f x) : 0 ≤ L D f := by
  have p := l_le D h
  simpa [l_const] using p

theorem l_one (D : List α) (f : α → Int) (h : ∀ x, 0 ≤ f x)
    (c : α) (mem : c ∈ D) : f c ≤ L D f := by
  induction D with
  | nil => contradiction
  | cons a D ih =>
    rw [L]
    rcases List.mem_cons.mp mem with he|ht
    · subst a; have := l_nn D f h; omega
    · have := ih ht; have := h a; omega

theorem nn_rad (j : Nat) : 0 ≤ rad j := by unfold rad; split <;> decide
theorem nn_small (j : Nat) : 0 ≤ small j := by unfold small; split <;> decide

theorem inn_nn (C : List X) (x : X) : 0 ≤ inner C x := l_nn C _ (fun _ => nn_small _)
theorem t_nn (h : Covers C) (x : X) : 0 ≤ t C x := by
  obtain ⟨c,hc,p⟩ := h x
  have e := l_one C (fun a => rad (d 10 a x)) (fun _ => nn_rad _) c hc
  change rad (d 10 c x) ≤ hit C x at e
  simp only [rad,p,↓reduceIte] at e
  unfold t; omega

theorem s10 (a : Int) : S 10 (fun _ => a) = 59049*a := by
  rw [s_const]; rfl
theorem vol (C : List X) : S 10 (hit C) = (C.length:Int)*201 := by
  unfold hit
  rw [sl C (fun x c => rad (d 10 c x))]
  simp only [total_rad,l_const]
theorem inside (C : List X) : S 10 (inner C) = (C.length:Int)*21 := by
  unfold inner
  rw [sl C (fun x c => small (d 10 c x))]
  simp only [total_small,l_const]
theorem excess (C : List X) : S 10 (t C) = (C.length:Int)*201-59049 := by
  unfold t
  rw [s_sub,vol,s10]; omega

theorem diagonal (C : List X) (f : X → X → Int) (h : ∀ a b, 0 ≤ f a b)
    (diag : ∀ a, f a a = 1) :
    (C.length:Int) ≤ L C (fun i => L C (fun j => f i j)) := by
  induction C with
  | nil => simp [L]
  | cons a cs ih =>
    have h1 := l_nn cs (fun j => f a j) (h a)
    have h2 := l_nn cs (fun i => f i a) (fun i => h i a)
    simp only [L,l_add,diag,List.length_cons,Int.natCast_add,Int.natCast_one]
    omega

theorem energy (C : List X) :
    S 10 (fun x => hit C x * hit C x) = L C (fun i => L C fun j => gram (d 10 i j)) := by
  calc
    _ = S 10 (fun x => L C (fun i => L C fun j => rad (d 10 i x) * rad (d 10 j x))) := by
      apply s_congr; intro x
      simp only [l_mul,l_right,hit]
    _ = _ := by
      rw [sl C (fun x i => L C fun j => rad (d 10 i x) * rad (d 10 j x))]
      apply l_congr; intro i
      rw [sl C (fun x j => rad (d 10 i x) * rad (d 10 j x))]
      simp only [pair_count]

theorem moment_bound (C : List X) :
    40320*(C.length:Int)*C.length ≤ 59049*(Q C + 582*(C.length:Int) - 118098) := by
  have p := positive C 10 (fun _ => 1) (fun i => i) dual dual_ok
  have p0 := diagonal C (fun i j => eq0 (d 10 i j))
    (fun i j => by unfold eq0; split <;> decide) (by simp [d_self,eq0])
  have p1 := l_nn C (fun i => L C (fun j => eq1 (d 10 i j)))
    (fun i => l_nn C _ (fun j => by unfold eq1; split <;> decide))
  have q : Q C = S 10 (fun x => hit C x * hit C x) - 3 * S 10 (hit C) + 118098 := by
    have e (x : X) : t C x * (t C x - 1) = hit C x * hit C x - 3 * hit C x + 2 := by
      unfold t; grind
    simp only [Q,e,s_add,s_sub,s_mul,s10]
    rfl
  rw [energy,vol] at q
  simp only [form,dual,Int.one_mul,l_sub,l_mul,l_const] at p
  rw [Int.mul_assoc,Int.mul_comm 40320]
  rw [show (C.length:Int)*C.length * 40320 = (C.length:Int) * ((C.length:Int) * 40320) by grind]
  omega
end Cover
