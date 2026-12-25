import Std
namespace Evidence
def q (x : Nat) := (3*x+2)/4
theorem error (x : Nat) : 3*x ≤ 4*q x+1 ∧ 4*q x ≤ 3*x+2 := by
 unfold q
 omega
theorem residue (x : Nat) :
 q x = 3*(x/4) + (if x%4 = 0 then 0 else if x%4 = 1 then 1 else 2) := by
 unfold q
 split <;> try split
 all_goals omega
theorem fresh (issued t exp : Nat) :
 (issued ≤ t ∧ t < exp) ↔ issued < exp ∧ issued ≤ t ∧ t-issued < exp-issued := by omega
theorem ledger (x y cap : Nat) :
 x + y ≤ cap ↔ x ≤ cap ∧ y ≤ cap - x := by omega
#print axioms error
#print axioms residue
#print axioms fresh
#print axioms ledger
end Evidence
