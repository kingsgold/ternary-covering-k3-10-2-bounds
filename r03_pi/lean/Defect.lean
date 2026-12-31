import Init

/- Arithmetic cut for the exceptional columns. A 'shift' counted here has
   nonzero-sum suffix and prefix distance one from a fixed exception. -/
namespace Defect

structure Budget where
  a : Nat
  b : Nat
  c : Nat
  f : Nat
  sa : Nat
  sb : Nat
  sc : Nat

def Near (n s : Nat) : Prop := 2 ≤ n ∧ s ≤ n ∧ (n ≤ 4 → s < n)
def Good (b : Budget) : Prop :=
  b.a + b.b + b.c + b.f ≤ 9 ∧ Near b.a b.sa ∧ Near b.b b.sb ∧ Near b.c b.sc

theorem atLeastTwo (n remote : Nat)
    (other : n + remote + 2*2 ≤ 9) (enough : 18 ≤ 13*n + remote) : 2 ≤ n := by
  omega

theorem shift (n s f : Nat) (n2 : 2 ≤ n) (hs : s ≤ n)
    (budget : n + f + 4 ≤ 9) (load : 18 ≤ 13*(n-s) + 4*s + f) :
    Near n s := by
  unfold Near
  omega

-- The first two entries are any two groups at distance 3 from a chosen target.
theorem narrow (b : Budget) (good : Good b) :
    b.f ≤ 3 ∧ (0 < b.f → b.f + b.sa + b.sb ≤ 5) ∧
    (b.f = 3 → b.sa ≤ 1) ∧ (b.f = 2 → b.sa ≤ 2) := by
  unfold Good Near at good
  omega

-- A double defect leaves at most one internal suffix at the prefix.
-- All h hosts have nonzero-sum suffix. Remaining far words are weak at x.
def host1 (h : Nat) := min (6 + 4*h) 16
def host2 (h : Nat) := min (12 + 2*h) 18

theorem double_loss (b : Budget) (good : Good b) (h : Nat) (hh : h ≤ b.f)
    (tight : h = 3 → b.sb = 0) :
    host1 h + (b.f - h) + b.sa + b.sb < 18 := by
  have := narrow b good
  unfold Good Near at good
  unfold host1
  omega

theorem unhosted (b : Budget) (good : Good b) (single : b.f = 0 → b.sb = 0) :
    host2 0 + b.f + b.sa + b.sb < 18 := by
  have := narrow b good
  unfold Good Near at good
  unfold host2
  omega

theorem two_hosts (b : Budget) (good : Good b) (h k : Nat)
    (one : 1 ≤ h) (two : 1 ≤ k) (sum : h + k ≤ b.f)
    (least : h ≤ k) : h = 1 ∧ host2 h + (b.f - h) + b.sa < 18 := by
  have := narrow b good
  unfold host2
  omega

theorem forced_three (u f pinned : Nat) (six : 6 ≤ u) (hit : u ≤ 2 * (f - pinned))
    (few : f ≤ 3) (ok : pinned ≤ f) : f = 3 ∧ pinned = 0 ∧ u = 6 := by omega

theorem deficit (r t n : Nat) (small : r + t ≤ 554)
    (external : 16 ≤ t) (account : 540 ≤ r + n) : 2 ≤ n := by omega
end Defect

#print axioms Defect.atLeastTwo
#print axioms Defect.shift
#print axioms Defect.narrow
#print axioms Defect.double_loss
#print axioms Defect.unhosted
#print axioms Defect.two_hosts
#print axioms Defect.forced_three
#print axioms Defect.deficit
