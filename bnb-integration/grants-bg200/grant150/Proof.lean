import Std
-- Mathematical specification, not a compiled JS equivalence theorem.
def permit (received agreed unique : Bool) : Bool := received && agreed && unique
theorem no_missing (a u : Bool) : permit false a u = false := by cases a <;> cases u <;> decide
theorem no_disagreement (r u : Bool) : permit r false u = false := by cases r <;> cases u <;> decide
theorem no_ambiguity (r a : Bool) : permit r a false = false := by cases r <;> cases a <;> decide
theorem all_required (r a u : Bool) :
    permit r a u = true ↔ r = true ∧ a = true ∧ u = true := by
  cases r <;> cases a <;> cases u <;> decide
def canceled (a b : Bool) : Bool := a || b
theorem cancellation_order (a b : Bool) : canceled a b = canceled b a := by
  cases a <;> cases b <;> decide
theorem cancellation_idempotent (a : Bool) : canceled a a = a := by cases a <;> decide
#print axioms no_missing
#print axioms no_disagreement
#print axioms no_ambiguity
#print axioms all_required
#print axioms cancellation_order
#print axioms cancellation_idempotent
