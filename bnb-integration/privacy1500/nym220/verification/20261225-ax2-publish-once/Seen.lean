import Std

namespace CompletionLog

def mark (live : Bool) (accepted current key : Nat) (seen : List Nat) : List Nat :=
  if live = true ∧ accepted = current ∧ key ∉ seen then key :: seen else seen

theorem monotone (live : Bool) (accepted current key entry : Nat) (seen : List Nat)
    (h : entry ∈ seen) : entry ∈ mark live accepted current key seen := by
  unfold mark
  split <;> simp_all

theorem preserve (live : Bool) (accepted current key : Nat) (seen : List Nat)
    (h : seen.Nodup) : (mark live accepted current key seen).Nodup := by
  unfold mark
  split
  · rename_i admission
    exact List.nodup_cons.mpr ⟨admission.2.2, h⟩
  · exact h

theorem replay (live : Bool) (accepted current key : Nat) (seen : List Nat)
    (h : key ∈ seen) : mark live accepted current key seen = seen := by
  simp [mark, h]

theorem stale (live : Bool) (accepted current key : Nat) (seen : List Nat)
    (h : accepted ≠ current) : mark live accepted current key seen = seen := by
  simp [mark, h]

#print axioms monotone
#print axioms preserve
#print axioms replay
#print axioms stale

end CompletionLog
