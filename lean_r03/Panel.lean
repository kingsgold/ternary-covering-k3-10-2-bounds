import Init

/- Necessary marginal capacities for the three diagonal demands.
   The finite suffix mask test discharges the last 16/18/18 case. -/
namespace Panel

theorem shifts (d b s w : Nat) (size : d+b+s+w=6)
    (vol : 54 ≤ 15*d+12*b+6*s+2*w)
    (col : d=2 → s=4 → ∃ i j : Nat, 18 = 2 + 12*i + 6*j) :
    w ≤ 2 ∧ s+w ≤ 3 := by
  by_cases bad : d=2 ∧ s=4
  · obtain ⟨i,j,h⟩ := col bad.1 bad.2
    omega
  · omega

theorem four (k0 k1 k2 l0 l1 l2 : Nat)
    (units : k0+k1+k2 ≤ 8)
    (capacities : l0 ≤ 4+6*k0 ∧ l1 ≤ 4+6*k1 ∧ l2 ≤ 4+6*k2)
    (order : l0 ≤ l1 ∧ l1 ≤ l2 ∧ l2 ≤ 18)
    (many : 52 ≤ l0+l1+l2) :
    k0=2 ∧ k1=3 ∧ k2=3 ∧ l0=16 ∧ l1=18 ∧ l2=18 := by omega

theorem rigid (di b s w : Nat)
    (four : di+b+s+w=4)
    (two : 2*di+b+s=2)
    (sat : 16 ≤ 13*di+6*b+6*s+w) :
    di=1 ∧ b=0 ∧ s=0 ∧ w=3 := by omega

theorem last_three (b j k : Nat)
    (z : b+j+k=3) (mid : 2*j+b=3)
    (cap : 18 ≤ 1+13*j+k+4*b) : b=1 ∧ j=1 ∧ k=1 := by omega

-- u contributors to the private slice, h of them close. A close one
-- contributes nothing to the opposite diagonal. For m=6, u=5 is possible
-- in this capacity relaxation, but only at h=0.
theorem opposite (m u h : Nat) (budget : m ≤ 6) (part : u ≤ m)
    (load : 18+h ≤ u + 13*(m-u)) :
    u+1 ≤ m ∧ (m ≤ 5 ∨ 0 < h → u+2 ≤ m) := by omega

theorem hosted (m u h z : Nat) (size : m ≤ 6) (foreign : h ≤ 2)
    (internal : z ≤ 2) (slots : h ≤ u) (part : u ≤ m)
    (load : 18+h ≤ u + 13*(m-u))
    (cap : 18 ≤ min (6*z+4*h) (12+2*h) + (u-h)) :
    h=2 ∧ z=2 ∧ u=4 := by
  have ⟨base, tight⟩ := opposite m u h size part load
  by_cases hh : 0 < h
  · have := tight (Or.inr hh)
    omega
  · omega

theorem typeT (main peers localN : Nat) (tight : main ≤ 3) (pair : peers ≤ 1)
    (host : localN ≤ 1) (takesSlot : localN ≤ main) :
    12 + 2*localN + (main-localN) + peers < 18 := by omega

theorem account (outside z loss : Nat) (removed : 540 ≤ z+loss)
    (budget : outside+z ≤ 554) (few : loss ≤ 1) : outside ≤ 15 := by omega
end Panel
#print axioms Panel.shifts
#print axioms Panel.four
#print axioms Panel.rigid
#print axioms Panel.last_three
#print axioms Panel.opposite
#print axioms Panel.hosted
#print axioms Panel.typeT
#print axioms Panel.account
