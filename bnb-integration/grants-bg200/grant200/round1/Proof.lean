import Std
namespace Grant200
def fits (limit used req : Nat) : Prop := used + req ≤ limit
theorem reserveBound {l u r : Nat} (h : fits l u r) : u + r ≤ l := h
theorem remainingExact {l u r : Nat} (h : fits l u r) : u + r + (l-u-r) = l := by
  unfold fits at h
  omega
theorem secondRejected {l u a b : Nat} (h : l < u+a+b) : ¬ fits l (u+a) b := by
  unfold fits
  omega
theorem capacityMonotone {l u v r : Nat} (h : u ≤ v) (f : fits l v r) : fits l u r := by
  unfold fits at *
  omega
def validAt (start finish now : Nat) : Prop := start ≤ now ∧ now < finish
theorem expiryRejected (s e n : Nat) (h : e ≤ n) : ¬ validAt s e n := by
  unfold validAt
  omega
theorem futureRejected (s e n : Nat) (h : n < s) : ¬ validAt s e n := by
  unfold validAt
  omega
theorem identicalKey (a b c d : Nat) : (a,c) = (b,d) ↔ a=b ∧ c=d := by simp
def checking (scope fresh available : Bool) := scope && fresh && available
theorem noMissing (a b : Bool) : checking a b false = false := by cases a <;> cases b <;> decide
theorem noMismatch (a b : Bool) : checking false a b = false := by cases a <;> cases b <;> decide
theorem noStale (a b : Bool) : checking a false b = false := by cases a <;> cases b <;> decide
theorem completeCheck (a b c : Bool) : checking a b c = true ↔ a=true ∧ b=true ∧ c=true := by cases a <;> cases b <;> cases c <;> decide
theorem quotientLaw (n d : Nat) : n % d + d * (n / d) = n := Nat.mod_add_div n d
theorem remainderBound (n d : Nat) (h : 0 < d) : n % d < d := Nat.mod_lt n h
theorem valueNonnegative (a b c : Nat) : 0 ≤ a*b/c := Nat.zero_le _
theorem pastCutoff {known cutoff : Nat} (h : cutoff < known) : ¬ known ≤ cutoff := by omega
theorem futureNeverVisible {effective known cutoff : Nat} (h : known > cutoff) : ¬ (effective ≤ cutoff ∧ known ≤ cutoff) := by omega
def canceled (a b : Bool) := a || b
theorem cancelComm (a b : Bool) : canceled a b = canceled b a := by cases a <;> cases b <;> decide
theorem cancelIdem (a : Bool) : canceled a a = a := by cases a <;> decide
theorem canceledOnce (a : Bool) : canceled a true = true := by cases a <;> decide
theorem noConflictingEquality (x : Bool) : ¬ (x = true ∧ x = false) := by cases x <;> decide
#print axioms reserveBound
#print axioms remainingExact
#print axioms secondRejected
#print axioms capacityMonotone
#print axioms expiryRejected
#print axioms futureRejected
#print axioms identicalKey
#print axioms noMissing
#print axioms noMismatch
#print axioms noStale
#print axioms completeCheck
#print axioms quotientLaw
#print axioms remainderBound
#print axioms valueNonnegative
#print axioms pastCutoff
#print axioms futureNeverVisible
#print axioms cancelComm
#print axioms cancelIdem
#print axioms canceledOnce
#print axioms noConflictingEquality
end Grant200
