import Std

namespace DetailedBudget
theorem subtraction_in_range (cap left units maxExact : Nat)
  (hcap : cap ≤ maxExact) (hleft : left ≤ cap) (hunit : units ≤ left) :
  left - units ≤ maxExact ∧ (left - units) + units = left := by omega

theorem one_two_digits_bound (first second : Nat)
  (hfirst : first ≤ 9) (hsecond : second ≤ 9) :
  first * 10 + second ≤ 99 := by omega

theorem remaining_is_equivalent (supplied remaining units : Nat) (h : units ≤ supplied) :
  remaining = supplied - units ↔ remaining + units = supplied := by omega
end DetailedBudget
#print axioms DetailedBudget.subtraction_in_range
#print axioms DetailedBudget.one_two_digits_bound
#print axioms DetailedBudget.remaining_is_equivalent
