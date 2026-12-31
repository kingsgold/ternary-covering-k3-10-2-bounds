import Shell

namespace Cover
def dual (i : Nat) : Int := 59049*(gram i - 21*eq0 i - 3*eq1 i) - 40320

def high (k : Nat → Int) (i : Nat) := k i - k (i+1)
def low (k : Nat → Int) (i : Nat) := k i + 2*k (i+1)
def test : Nat → (Nat → Int) → Bool
  | 0,k => decide (0 ≤ k 0)
  | n+1,k => test n (low k) && test n (high k)

def sig (i j t : T) : Int := (if t=i then 1 else 0) - (if t=j then 1 else 0)
def ab := sig .a .b
def ac := sig .a .c
def bc := sig .b .c

theorem digit (i j : T) (m : Nat) (k : Nat → Int) (x y : Int) :
  3 * (x * y * k (bit i j + m)) =
    x*y*low k m + (x * ab i)*(y * ab j)*high k m +
    (x * ac i)*(y * ac j)*high k m + (x * bc i)*(y * bc j)*high k m := by
  have e : ab i*ab j + ac i*ac j + bc i*bc j = if i=j then 2 else -1 := by
    cases i <;> cases j <;> decide
  unfold bit low high
  split <;> simp only [Nat.zero_add,Nat.add_comm 1] <;> grind

theorem sq (x : Int) : 0 ≤ x*x := by
  by_cases h : 0 ≤ x
  · exact Int.mul_nonneg h h
  · have := Int.mul_nonneg (show 0 ≤ -x by omega) (show 0 ≤ -x by omega)
    rw [show x*x = -x * -x by grind]
    exact this

variable {α : Type}
def form (C : List α) (n : Nat) (w : α → Int) (v : α → W n) (k : Nat → Int) :=
  L C fun i => L C fun j => w i * w j * k (d n (v i) (v j))

theorem split_form (C : List α) (n : Nat) (w : α → Int) (v : α → W (n+1)) (k : Nat → Int) :
    3 * form C (n+1) w v k =
      form C n w (fun i => (v i).2) (low k) +
      form C n (fun i => w i * ab (v i).1) (fun i => (v i).2) (high k) +
      form C n (fun i => w i * ac (v i).1) (fun i => (v i).2) (high k) +
      form C n (fun i => w i * bc (v i).1) (fun i => (v i).2) (high k) := by
  unfold form
  simp only [← l_add]
  rw [← l_mul]
  apply l_congr
  intro i
  rw [← l_mul]
  apply l_congr
  intro j
  exact digit (v i).1 (v j).1 (d n (v i).2 (v j).2) k (w i) (w j)

theorem positive (C : List α) (n : Nat) (w : α → Int) (v : α → W n) (k : Nat → Int)
    (h : test n k = true) : 0 ≤ form C n w v k := by
  induction n generalizing w k with
  | zero =>
    have p : 0 ≤ k 0 := of_decide_eq_true h
    have e : form C 0 w v k = (L C w * L C w) * k 0 := by
      simp only [form,d,l_right,l_mul]
    rw [e]
    exact Int.mul_nonneg (sq _) p
  | succ n ih =>
    rw [test,Bool.and_eq_true] at h
    let r : α → W n := fun i => (v i).2
    have h0 := ih w r (low k) h.1
    have h1 := ih (fun i => w i * ab (v i).1) r (high k) h.2
    have h2 := ih (fun i => w i * ac (v i).1) r (high k) h.2
    have h3 := ih (fun i => w i * bc (v i).1) r (high k) h.2
    have p := Int.add_nonneg (Int.add_nonneg (Int.add_nonneg h0 h1) h2) h3
    unfold r at p
    rw [← split_form] at p
    omega

set_option maxRecDepth 4000 in
theorem dual_ok : test 10 dual = true := by decide

end Cover
