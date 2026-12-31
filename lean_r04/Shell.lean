import Cube

namespace Cover
variable {n : Nat}

def near (n : Nat) (x : W n) (f : W n → Int) :=
  S n fun y => eq1 (d n x y) * f y

theorem n_add (x : W n) (f g : W n → Int) :
    near n x (fun z => f z + g z) = near n x f + near n x g := by
  simp only [near,Int.mul_add,s_add]

theorem n_sub (x : W n) (f g : W n → Int) :
    near n x (fun z => f z - g z) = near n x f - near n x g := by
  simp only [near,Int.mul_sub,s_sub]

theorem n_mul (x : W n) (a : Int) (f : W n → Int) :
    near n x (fun z => a * f z) = a * near n x f := by
  unfold near
  rw [← s_mul]
  exact s_congr fun y => by grind

theorem n_list {α : Type} (x : W n) (C : List α) (f : W n → α → Int) :
    near n x (fun z => L C (f z)) = L C (fun c => near n x fun z => f z c) := by
  simp only [near,← l_mul,sl]

def step (n : Nat) (f : Nat → Int) (j : Nat) : Int :=
  (2*n-2*(j:Int))*f (j+1)+(j:Int)*(f (j-1)+f j)

theorem radial (x c : W n) (f : Nat → Int) :
    (near n x fun y => f (d n y c)) = step n f (d n x c) := by
  induction n generalizing f with
  | zero => simp [near,S,d,eq1,step]
  | succ n ih =>
    obtain ⟨u,x⟩ := x
    obtain ⟨v,c⟩ := c
    have delta (j : Nat) : eq1 (1+j) = eq0 j := by simp [eq1,eq0]
    have e (i : Nat) :
        S n (fun y => eq1 (d n x y) * f (i + d n y c)) =
        step n (fun j => f (i+j)) (d n x c) := ih x c (fun j => f (i+j))
    have e0 : S n (fun y => eq1 (d n x y) * f (d n y c)) =
        step n f (d n x c) := ih x c f
    have same : step n f (d n x c) + 2 * f (1+d n x c) =
        step (n+1) f (d n x c) := by
      simp only [step,Nat.add_comm 1,Int.natCast_add,Int.natCast_one]
      grind
    have diff : step n (fun j => f (1+j)) (d n x c) + f (d n x c) + f (1+d n x c) =
        step (n+1) f (1+d n x c) := by
      unfold step
      cases d n x c with
      | zero => simp; grind
      | succ j =>
        simp only [show 1+(j+1-1)=j+1 by omega,show 1+(j+1)-1=j+1 by omega,
          Int.natCast_add,Int.natCast_one]
        grind
    cases u <;> cases v <;>
      simp only [near,S,d,bit,reduceCtorEq,↓reduceIte,Nat.zero_add,delta,e0,e,unit_sum] <;> omega

abbrev X := W 10

theorem ten {p : Nat → Prop} (j : Nat) (hj : j ≤ 10)
    (hp : p 0 ∧ p 1 ∧ p 2 ∧ p 3 ∧ p 4 ∧ p 5 ∧ p 6 ∧ p 7 ∧ p 8 ∧ p 9 ∧ p 10) : p j := by
  have : j=0 ∨ j=1 ∨ j=2 ∨ j=3 ∨ j=4 ∨ j=5 ∨ j=6 ∨ j=7 ∨ j=8 ∨ j=9 ∨ j=10 := by omega
  rcases this with h|h|h|h|h|h|h|h|h|h|h <;> subst j <;> simp_all

theorem n_const (x : X) (a : Int) : near 10 x (fun _ => a) = 20*a := by
  have h := radial x x (fun _ => a)
  rw [d_self] at h
  simpa [step] using h

def bd (x : X) (f : X → Int) := S 10 fun y => rad (d 10 x y) * f y

theorem paths (x z : X) : near 10 x (fun y => eq1 (d 10 y z)) =
    2*rad (d 10 x z) - eq1 (d 10 x z) + 18*eq0 (d 10 x z) := by
  rw [radial x z eq1]
  exact ten (p:=fun i => step 10 eq1 i = 2*rad i-eq1 i+18*eq0 i) _ (d_le x z) (by decide)

theorem twice (x : X) (f : X → Int) :
    near 10 x (fun y => near 10 y f) = 2*bd x f - near 10 x f + 18*f x := by
  calc
    _ = S 10 (fun z => (near 10 x fun y => eq1 (d 10 y z))*f z) := by
        unfold near
        simp only [← s_mul]
        rw [exchange (fun y z => eq1 (d 10 x y) * (eq1 (d 10 y z) * f z))]
        apply s_congr
        intro z
        rw [Int.mul_comm _ (f z),← s_mul]
        apply s_congr
        intro y
        grind
    _ = _ := by
        simp only [paths,Int.add_mul,Int.sub_mul,Int.mul_assoc,s_add,s_sub,unit_sum,s_mul]
        rfl

theorem total_rad (x : X) : S 10 (fun y => rad (d 10 x y)) = 201 := by
  have h := twice x (fun _ => 1)
  simp only [n_const,bd,Int.mul_one] at h
  omega

theorem total_small (x : X) : S 10 (fun y => small (d 10 x y)) = 21 := by
  have g (j : Nat) : small j = eq0 j + eq1 j := by
    unfold small eq0 eq1; grind
  have z := unit_sum x (fun _ => 1)
  have o := n_const x 1
  simp only [near,Int.mul_one] at z o
  simp only [g,s_add,z,o]
  decide

def gram (i : Nat) : Int :=
  match i with
  | 0 => 201
  | 1 => 57
  | 2 => 41
  | 3 => 12
  | 4 => 6
  | _ => 0

theorem overlap (x c : X) : bd x (fun y => rad (d 10 y c)) = gram (d 10 x c) := by
  have h := twice x (fun y => rad (d 10 y c))
  simp only [radial _ _ rad,radial _ _ (step 10 rad)] at h
  have z := ten (p:=fun i => step 10 (step 10 rad) i =
      2*gram i - step 10 rad i + 18*rad i) _ (d_le x c) (by decide)
  omega

theorem pair_count (x c : X) :
    S 10 (fun y => rad (d 10 x y) * rad (d 10 c y)) = gram (d 10 x c) := by
  rw [← overlap]
  exact s_congr (fun y => by rw [d_symm c y])
end Cover
