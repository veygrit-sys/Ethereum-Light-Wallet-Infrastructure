import Std

namespace WeightedAudit

-- Each row gives the weight gap and two nested-prefix counts.
structure Layer where
  gap : Nat
  lowerCount : Nat
  upperCount : Nat

def value (useUpper : Bool) (layers : List Layer) : Nat :=
  (layers.map fun item => item.gap * if useUpper then item.upperCount else item.lowerCount).sum

theorem dominance (layers : List Layer)
    (h : ∀ row ∈ layers, row.lowerCount ≤ row.upperCount) :
    value false layers ≤ value true layers := by
  induction layers with
  | nil => simp [value]
  | cons item rest ih =>
    have head := h item (by simp)
    have tail := ih (fun row hr => h row (by simp [hr]))
    simp only [value, List.map_cons, List.sum_cons, Bool.false_eq_true, if_false, if_true] at tail ⊢
    exact Nat.add_le_add (Nat.mul_le_mul_left _ head) tail

#print axioms dominance

end WeightedAudit
