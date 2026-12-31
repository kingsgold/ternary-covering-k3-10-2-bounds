import Init

namespace Cover
inductive T | a | b | c deriving DecidableEq
def W : Nat → Type
  | 0 => Unit
  | n+1 => T × W n
def bit (u v : T) : Nat := if u = v then 0 else 1
def d : (n : Nat) → W n → W n → Nat
  | 0, _, _ => 0
  | n+1, (u,x), (v,y) => bit u v + d n x y
def S : (n : Nat) → (W n → Int) → Int
  | 0, f => f ()
  | n+1, f => S n (fun x => f (.a,x)) + S n (fun x => f (.b,x)) + S n (fun x => f (.c,x))

def L {α : Type} (C : List α) (f : α → Int) : Int :=
  match C with
  | [] => 0
  | x::cs => f x + L cs f

variable {n : Nat} {α : Type}
theorem s_congr {f g : W n → Int} (h : ∀ x, f x = g x) : S n f = S n g :=
  congrArg (S n) (funext h)

theorem s_le {f g : W n → Int} (h : ∀ x, f x ≤ g x) : S n f ≤ S n g := by
  induction n with
  | zero => exact h ()
  | succ n ih =>
    simp only [S]
    exact Int.add_le_add (Int.add_le_add (ih fun x => h (.a,x)) (ih fun x => h (.b,x)))
      (ih fun x => h (.c,x))

theorem s_add (f g : W n → Int) :
    S n (fun x => f x + g x) = S n f + S n g := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [S,ih]; omega

theorem s_sub (f g : W n → Int) :
    S n (fun x => f x - g x) = S n f - S n g := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [S,ih]; omega

theorem s_mul (a : Int) (f : W n → Int) :
    S n (fun x => a * f x) = a * S n f := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [S,ih,Int.mul_add]

theorem s_const (n : Nat) (a : Int) : S n (fun _ => a) = 3^n * a := by
  induction n with
  | zero => simp [S]
  | succ n ih => rw [S,ih,Int.pow_succ]; grind

theorem l_const (C : List α) (a : Int) : L C (fun _ => a) = C.length * a := by
  induction C with
  | nil => simp [L]
  | cons x xs ih => simp [L,ih,Int.add_mul,Int.add_comm]

theorem l_congr (C : List α) {f g : α → Int} (h : ∀ x, f x = g x) : L C f = L C g :=
  congrArg (L C) (funext h)

theorem l_le (C : List α) {f g : α → Int} (h : ∀ x, f x ≤ g x) : L C f ≤ L C g := by
  induction C with
  | nil => exact Int.le_refl 0
  | cons x xs ih => exact Int.add_le_add (h x) ih

theorem l_add (C : List α) (f g : α → Int) :
    L C (fun x => f x + g x) = L C f + L C g := by
  induction C with
  | nil => rfl
  | cons x xs ih => simp only [L,ih]; omega

theorem l_sub (C : List α) (f g : α → Int) :
    L C (fun x => f x - g x) = L C f - L C g := by
  induction C with
  | nil => rfl
  | cons x xs ih => simp only [L,ih]; omega

theorem l_mul (C : List α) (a : Int) (f : α → Int) :
    L C (fun x => a * f x) = a * L C f := by
  induction C with
  | nil => simp [L]
  | cons x xs ih => simp only [L,ih,Int.mul_add]

theorem l_right (C : List α) (a : Int) (f : α → Int) :
    L C (fun x => f x * a) = L C f * a := by
  simp only [Int.mul_comm _ a,l_mul]

theorem sl (C : List α) (f : W n → α → Int) :
    S n (fun x => L C (f x)) = L C (fun c => S n (fun x => f x c)) := by
  induction C with
  | nil => simp [L,s_const]
  | cons a cs ih => simp only [L,s_add,ih]

theorem exchange {k : Nat} (f : W n → W k → Int) :
    S n (fun x => S k (f x)) = S k (fun y => S n (fun x => f x y)) := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [S,ih,s_add]

theorem d_le (x y : W n) : d n x y ≤ n := by
  induction n with
  | zero => exact Nat.le_refl 0
  | succ n ih =>
    obtain ⟨u,x⟩ := x
    obtain ⟨v,y⟩ := y
    have h := ih x y
    simp only [d,bit]
    split <;> omega

theorem d_symm (x y : W n) : d n x y = d n y x := by
  induction n with
  | zero => rfl
  | succ n ih =>
    obtain ⟨u,x⟩ := x
    obtain ⟨v,y⟩ := y
    rw [d,d,ih x y]
    simp [bit,eq_comm]

theorem d_self (x : W n) : d n x x = 0 := by
  induction n with
  | zero => rfl
  | succ n ih =>
    obtain ⟨u,x⟩ := x
    simp [d,bit,ih]

theorem d_zero (x y : W n) (h : d n x y = 0) : x = y := by
  induction n with
  | zero => cases x; cases y; rfl
  | succ n ih =>
    obtain ⟨u,x⟩ := x
    obtain ⟨v,y⟩ := y
    simp [d,bit] at h
    exact Prod.ext h.1 (ih x y h.2)

def eq0 (k : Nat) : Int := if k = 0 then 1 else 0
def eq1 (k : Nat) : Int := if k = 1 then 1 else 0
def eq2 (k : Nat) : Int := if k = 2 then 1 else 0
def small (k : Nat) : Int := if k ≤ 1 then 1 else 0
def rad (k : Nat) : Int := if k ≤ 2 then 1 else 0

theorem unit_sum (x : W n) (f : W n → Int) :
    S n (fun y => eq0 (d n x y) * f y) = f x := by
  induction n with
  | zero => simp [S,d,eq0]; rfl
  | succ n ih =>
    obtain ⟨u,x⟩ := x
    have kill (j : Nat) : eq0 (1+j) = 0 := by simp [eq0]
    cases u <;> simp [S,d,bit,kill,ih,s_const]
end Cover
