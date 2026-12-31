import Lower

/- Public statement in ordinary Lean types; no auxiliary predicates in its type. -/
namespace Cover

def readT (v : Fin 3) : T := if v = 0 then .a else if v = 1 then .b else .c
def writeT : T → Fin 3 | .a => 0 | .b => 1 | .c => 2

theorem leftT (i : Fin 3) : writeT (readT i) = i := by
  have : i = 0 ∨ i = 1 ∨ i = 2 := by omega
  rcases this with h|h|h <;> rw [h] <;> decide

theorem rightT (u : T) : readT (writeT u) = u := by cases u <;> rfl

def encode : (n : Nat) → (Fin n → Fin 3) → W n
  | 0,_ => ()
  | n+1,x => (readT (x 0),encode n fun i => x i.succ)

def decode : (n : Nat) → W n → Fin n → Fin 3
  | 0, _ => Fin.elim0
  | n+1, (u,x) => Fin.cases (writeT u) (decode n x)

theorem onto {n : Nat} (x : W n) : encode n (decode n x) = x := by
  induction n with
  | zero => cases x; rfl
  | succ n ih =>
    obtain ⟨u,x⟩ := x
    simp [encode,decode,Fin.cases_zero,Fin.cases_succ,rightT,ih]
    rfl

theorem distance {n : Nat} (c x : Fin n → Fin 3) :
    d n (encode n c) (encode n x) =
      (List.ofFn fun i => if c i = x i then 0 else 1).sum := by
  induction n with
  | zero => simp [d]
  | succ n ih =>
    have e : readT (c 0) = readT (x 0) ↔ c 0 = x 0 := by
      constructor
      · intro h
        exact (leftT _).symm.trans ((congrArg writeT h).trans (leftT _))
      · exact congrArg readT
    rw [List.ofFn_succ,List.sum_cons,encode,encode,d,bit,ih]
    simp only [e]

end Cover

theorem ternary_covering_10_2 (C : List (Fin 10 → Fin 3))
    (h : ∀ x : Fin 10 → Fin 3, ∃ c ∈ C,
      (List.ofFn fun i => if c i = x i then 0 else 1).sum ≤ (2 : Nat)) :
    324 ≤ C.length := by
  have cover (x : Cover.W 10) :
      ∃ c ∈ C.map (Cover.encode 10), Cover.d 10 c x ≤ 2 := by
    obtain ⟨c,mem,p⟩ := h (Cover.decode 10 x)
    refine ⟨Cover.encode 10 c,List.mem_map.mpr ⟨c,mem,rfl⟩,?_⟩
    rw [← Cover.distance,Cover.onto] at p
    exact p
  simpa only [List.length_map] using Cover.ternary_radius_two _ cover

#print axioms ternary_covering_10_2
