-- Candidate only: compile and audit using the existing sealed Lean gate.
-- Natural-number model of a single budget step; not equivalence of native code.
def reserveStep (remaining requested : Nat) : Nat × Nat :=
  if requested ≤ remaining then (remaining - requested, requested) else (remaining, 0)

theorem reserveStep_conservation (remaining requested : Nat) :
    (reserveStep remaining requested).1 + (reserveStep remaining requested).2 = remaining := by
  unfold reserveStep
  split
  next h => exact Nat.sub_add_cancel h
  next _ => exact Nat.add_zero remaining

theorem reserveStep_no_overdraft (remaining requested : Nat) :
    (reserveStep remaining requested).1 ≤ remaining := by
  unfold reserveStep
  split
  next _ => exact Nat.sub_le remaining requested
  next _ => exact Nat.le_refl remaining

#print axioms reserveStep_conservation
#print axioms reserveStep_no_overdraft
