import Std

/- Schoolbook subtraction on equal-length, little-endian limb lists.
   Shorter operands can be padded with leading zeroes at the high end.
   All arithmetic here is exact Nat arithmetic. -/
namespace LimbReview

def carry (x y c : Nat) : Nat := if x < y+c then 1 else 0

def digit (b x y c : Nat) : Nat :=
  if x < y+c then x+b-(y+c) else x-(y+c)

def value (b : Nat) : List Nat → Nat
 | [] => 0
 | d::ds => d+b*value b ds

def subtract (b : Nat) : Nat → List (Nat × Nat) → List Nat × Nat
 | c, [] => ([],c)
 | c, (x,y)::ps =>
   let t := subtract b (carry x y c) ps
   (digit b x y c :: t.1,t.2)

def Valid (b : Nat) (ps : List (Nat × Nat)) : Prop :=
  ∀ p ∈ ps, p.1 < b ∧ p.2 < b

theorem carryBound (x y c : Nat) : carry x y c ≤ 1 := by
  unfold carry
  split <;> omega

theorem digitBound (b x y c : Nat) (hx : x < b) (hy : y < b) (hc : c ≤ 1) :
    digit b x y c < b := by
  unfold digit
  split <;> omega

theorem digitConservation (b x y c : Nat) (hy : y < b) (hc : c ≤ 1) :
    x+b*carry x y c = y+c+digit b x y c := by
  unfold carry digit
  split <;> simp <;> omega

theorem valueBound (b : Nat) (ds : List Nat) (h : ∀ d ∈ ds, d < b) :
    value b ds < b^ds.length := by
  induction ds with
  | nil => simp [value]
  | cons d ds ih =>
    have hd := h d (by simp)
    have hi := ih (fun y hy => h y (List.mem_cons_of_mem _ hy))
    have hm := Nat.mul_le_mul_left b (Nat.succ_le_of_lt hi)
    simp only [Nat.mul_succ] at hm
    simp only [value,List.length_cons,Nat.pow_succ']
    omega

theorem resultShape (b : Nat) (ps : List (Nat × Nat)) (c : Nat)
    (h : Valid b ps) (hc : c ≤ 1) :
    (subtract b c ps).1.length = ps.length ∧
    (∀ d ∈ (subtract b c ps).1, d < b) ∧ (subtract b c ps).2 ≤ 1 := by
  induction ps generalizing c with
  | nil => simp [subtract,hc]
  | cons p ps ih =>
    obtain ⟨x,y⟩ := p
    have hp := h (x,y) (by simp)
    have ht := ih (carry x y c) (fun z hz => h z (List.mem_cons_of_mem _ hz)) (carryBound x y c)
    simp only [subtract,List.length_cons,ht.1]
    exact ⟨True.intro, by
      intro d hd
      rcases List.mem_cons.mp hd with h'|h'
      · rw [h']
        exact digitBound b x y c hp.1 hp.2 hc
      · exact ht.2.1 d h',ht.2.2⟩

theorem conservation (b : Nat) (ps : List (Nat × Nat)) (c : Nat)
    (h : Valid b ps) (hc : c ≤ 1) :
    value b (ps.map Prod.fst) + b^ps.length * (subtract b c ps).2 =
      value b (ps.map Prod.snd) + c + value b (subtract b c ps).1 := by
  induction ps generalizing c with
  | nil => simp [subtract,value]
  | cons p ps ih =>
    obtain ⟨x,y⟩ := p
    have hp := h (x,y) (by simp)
    have hd := digitConservation b x y c hp.2 hc
    have hi := ih (carry x y c) (fun z hz => h z (List.mem_cons_of_mem _ hz)) (carryBound x y c)
    have hm := congrArg (fun z => b*z) hi
    simp only [Nat.mul_add] at hm
    simp only [List.map_cons,List.length_cons,subtract,value,Nat.pow_succ',Nat.mul_assoc]
    omega

theorem exactDifference (b : Nat) (ps : List (Nat × Nat)) (c : Nat)
    (h : Valid b ps) (hc : c ≤ 1)
    (fit : value b (ps.map Prod.snd) + c ≤ value b (ps.map Prod.fst)) :
    (subtract b c ps).2 = 0 ∧
    value b (subtract b c ps).1 = value b (ps.map Prod.fst) - (value b (ps.map Prod.snd)+c) := by
  have hcns := conservation b ps c h hc
  have sh := resultShape b ps c h hc
  have bound := valueBound b (subtract b c ps).1 sh.2.1
  rw [sh.1] at bound
  have bor := sh.2.2
  have zero : (subtract b c ps).2 = 0 := by
    by_cases nz : (subtract b c ps).2 = 0
    · exact nz
    rw [show (subtract b c ps).2 = 1 by omega,Nat.mul_one] at hcns
    omega
  rw [zero,Nat.mul_zero] at hcns
  exact ⟨zero,by omega⟩

#print axioms carryBound
#print axioms digitBound
#print axioms digitConservation
#print axioms valueBound
#print axioms resultShape
#print axioms conservation
#print axioms exactDifference
end LimbReview
