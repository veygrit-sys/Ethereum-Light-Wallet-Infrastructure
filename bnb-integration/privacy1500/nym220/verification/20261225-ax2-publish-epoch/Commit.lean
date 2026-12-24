import Std

namespace CompletionGate

def publishable (admission current : Nat) (isOpen : Bool) : Bool :=
  isOpen && decide (admission = current)

theorem current_open (gen : Nat) : publishable gen gen true = true := by
  simp [publishable]

theorem closed (admission current : Nat) : publishable admission current false = false := by
  simp [publishable]

theorem stale (admission current : Nat) (h : admission < current) (isOpen : Bool) :
    publishable admission current isOpen = false := by
  have hn : admission ≠ current := by omega
  simp [publishable, hn]

theorem cannot_reopen_old (admission before after : Nat)
    (h₁ : admission ≤ before) (h₂ : before < after) :
    publishable admission after true = false := stale _ _ (by omega) _

#print axioms current_open
#print axioms closed
#print axioms stale
#print axioms cannot_reopen_old

end CompletionGate
