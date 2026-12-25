import Std

namespace SnapshotRecovery
def committed (renamed : Bool) (capacity bytes : Nat) : Bool :=
  renamed && decide (bytes ≤ capacity)

theorem committed_iff (renamed : Bool) (capacity bytes : Nat) :
    committed renamed capacity bytes = true ↔ renamed = true ∧ bytes ≤ capacity := by
  cases renamed <;> simp [committed]

theorem shortfall_blocks (renamed : Bool) (capacity bytes : Nat)
    (h : capacity < bytes) : committed renamed capacity bytes = false := by
  have h' : ¬ bytes ≤ capacity := Nat.not_le_of_lt h
  cases renamed <;> simp [committed, h']
end SnapshotRecovery
#print axioms SnapshotRecovery.committed_iff
#print axioms SnapshotRecovery.shortfall_blocks
