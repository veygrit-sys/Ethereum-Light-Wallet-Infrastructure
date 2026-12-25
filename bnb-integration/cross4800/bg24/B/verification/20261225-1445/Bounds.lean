import Std

namespace MissingRoutes
theorem feasible_iff (a b cap : Nat) :
    (∃ pr dr : Nat, a ≤ pr ∧ b ≤ dr ∧ pr + dr ≤ cap)
      ↔ a+b ≤ cap := by
  constructor
  · rintro ⟨p,d,hp,hd,hc⟩
    omega
  · intro h
    exact ⟨a,b,Nat.le_refl _,Nat.le_refl _,h⟩

theorem lower_cross_product (floor count observed missing cap : Nat)
  (hp : floor ≤ count) (hm : missing ≤ cap) :
    floor * (observed + missing) ≤ count * (observed + cap) := by
  apply Nat.le_trans (Nat.mul_le_mul_right _ hp)
  exact Nat.mul_le_mul_left _ (Nat.add_le_add_left hm _)

theorem extreme_assignments (a b cap : Nat) (h : a+b ≤ cap) :
    a + (cap-a) = cap ∧ (cap-b) + b = cap ∧ b ≤ cap-a ∧ a ≤ cap-b := by omega
end MissingRoutes
#print axioms MissingRoutes.feasible_iff
#print axioms MissingRoutes.lower_cross_product
#print axioms MissingRoutes.extreme_assignments
