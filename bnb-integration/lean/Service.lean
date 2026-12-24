-- Minimal Boolean service invariant, not the full Report 6 privacy theorem.
def coverSlot (real cover : Bool) : Bool := real || cover

theorem neverDrop (real cover : Bool) (h : real = true) :
    coverSlot real cover = true := by
  subst real
  rfl

theorem skipImpliesIdle (real cover : Bool)
    (h : coverSlot real cover = false) : real = false := by
  cases real <;> simp [coverSlot] at *

#print axioms neverDrop
#print axioms skipImpliesIdle
