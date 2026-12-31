import Counts

namespace Cover
def other : T → T → T
  | .a,.a => .a | .a,.b => .c | .a,.c => .b
  | .b,.a => .c | .b,.b => .b | .b,.c => .a
  | .c,.a => .b | .c,.b => .a | .c,.c => .c

def flip : (n : Nat) → W n → W n → W n
  | 0,_,_ => ()
  | n+1,(u,x),(v,y) => (other u v,flip n x y)

variable {n : Nat}
theorem flip_dist (x y : W n) : d n x (flip n x y) = d n x y := by
  induction n with
  | zero => rfl
  | succ n ih =>
    obtain ⟨u,x⟩ := x
    obtain ⟨v,y⟩ := y
    cases u <;> cases v <;> simp [d,flip,other,bit,ih]

theorem flip_id (x : W n) : flip n x x = x :=
  d_zero _ _ (by rw [d_symm,flip_dist,d_self])

theorem flip_sum (x : W n) (f : W n → Int) :
    S n (fun y => f (flip n x y)) = S n f := by
  induction n with
  | zero => rfl
  | succ n ih =>
    obtain ⟨u,x⟩ := x
    have eq (u' : T) : S n (fun y => f (u',flip n x y)) = S n (fun y => f (u',y)) :=
      ih x (fun z => f (u',z))
    cases u <;> simp only [S,flip,other,eq] <;> omega

theorem n_flip (x : X) (f : X → Int) :
    near 10 x (fun y => f (flip 10 x y)) = near 10 x f := by
  have h := flip_sum x (fun y => eq1 (d 10 x y) * f y)
  simp only [flip_dist] at h
  exact h

def triple (i j k : Nat) : Prop :=
  (j=i+1 ∧ k=i+1) ∨ (i=j+1 ∧ k=j+1) ∨ (i=k+1 ∧ j=k+1)

theorem line (x y c : W n) (h : d n x y = 1) :
    triple (d n c x) (d n c y) (d n c (flip n x y)) := by
  induction n with
  | zero => contradiction
  | succ n ih =>
    obtain ⟨u,x⟩ := x
    obtain ⟨v,y⟩ := y
    obtain ⟨w,c⟩ := c
    simp only [d,bit] at h
    by_cases e : u=v
    · subst v
      have z := ih x y c (by simpa using h)
      have p : other u u = u := by cases u <;> rfl
      simp only [flip,p,d,triple] at z ⊢
      omega
    · have he : x=y := d_zero x y (by simp [e] at h; omega)
      subst y
      simp only [flip,flip_id,d,triple]
      have g : triple (bit w u) (bit w v) (bit w (other u v)) := by
        cases u <;> cases v <;> cases w <;> first | contradiction | simp [bit,triple,other]
      unfold triple at g
      omega

theorem n_le (x : X) (f g : X → Int) (h : ∀ y, d 10 x y = 1 → f y ≤ g y) :
    near 10 x f ≤ near 10 x g := by
  apply s_le
  intro y
  by_cases e : d 10 x y = 1
  · simpa [eq1,e] using h y e
  · simp [eq1,e]

theorem two (C : List X) (x : X) (h : 2 ≤ hit C x) :
    ∃ a ∈ C, ∃ b ∈ C, d 10 a x ≤ 2 ∧ d 10 b x ≤ 2 ∧
        ∀ y, rad (d 10 a y) + rad (d 10 b y) ≤ hit C y := by
  induction C with
  | nil => simp [hit,L] at h
  | cons a C ih =>
    have e (y : X) : hit (a::C) y = rad (d 10 a y)+hit C y := by simp [hit,L]
    rw [e] at h
    by_cases p : d 10 a x ≤ 2
    · have u : 1 ≤ hit C x := by simp [rad,p] at h; omega
      have b : ∃ b ∈ C, d 10 b x ≤ 2 := by
        by_cases ex : ∃ b ∈ C, d 10 b x ≤ 2
        · exact ex
        · have emp : hit C x = 0 := by
            clear ih h u e
            induction C with
            | nil => rfl
            | cons j D rec =>
              have far : ¬d 10 j x ≤ 2 := fun q => ex ⟨j,by simp,q⟩
              have rem := rec (fun ⟨b,hb,q⟩ => ex ⟨b,List.mem_cons_of_mem j hb,q⟩)
              change rad (d 10 j x) + hit D x = 0
              simp [rad,far,rem]
          omega
      obtain ⟨b,hb,q⟩ := b
      refine ⟨a,by simp,b,List.mem_cons_of_mem _ hb,p,q,fun y => ?_⟩
      rw [e]
      exact Int.add_le_add (Int.le_refl _) (l_one C (fun c => rad (d 10 c y)) (fun _ => nn_rad _) b hb)
    · simp [rad,p] at h
      obtain ⟨i,hi,j,hj,di,dj,hl⟩ := ih h
      refine ⟨i,List.mem_cons_of_mem _ hi,j,List.mem_cons_of_mem _ hj,di,dj,fun y => ?_⟩
      rw [e]
      have := hl y
      have hp := nn_rad (d 10 a y)
      omega
end Cover
