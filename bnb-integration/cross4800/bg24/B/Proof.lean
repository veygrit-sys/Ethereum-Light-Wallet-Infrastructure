import Std
namespace Light
theorem network (a b c d : Nat) : (a,c) = (b,d) ↔ a=b ∧ c=d := by simp
theorem goal30 (raw cost : Int) : 10*(raw-cost) ≥ 3*raw ↔ 10*cost ≤ 7*raw := by omega
theorem snapshot (a b : Nat) (ok : Bool) :
    (if ok then b else a) = a ∨ (if ok then b else a) = b := by cases ok <;> simp
theorem unknown (p d u k i j t : Nat) (hi : i ≤ u) (hj : j ≤ t) (ht : t ≤ k) :
    p ≤ p+i+j ∧ p+i+j ≤ p+u+k ∧ p+i+j+d ≤ p+d+u+t := by omega
theorem classifier (x : Nat) : (x+1)/2 ≥ 3 ↔ x ≥ 5 := by omega
theorem metadata (s : Bool) : (false,s).2 = s := rfl
#print axioms network
#print axioms goal30
#print axioms snapshot
#print axioms unknown
#print axioms classifier
#print axioms metadata
end Light

-- Every repeated lookup avoids the base 1024 bytes only.
theorem cold30 (n unique : Nat) (h : unique ≤ n) :
    10*(1280*n-(1024*unique+256*n)) ≥ 3*(1280*n) ↔
    8*unique ≤ 5*n := by omega
#print axioms cold30
