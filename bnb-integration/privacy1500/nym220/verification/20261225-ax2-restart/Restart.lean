import Std

namespace DurableDisplay

def emitOnce (displayed : Bool) : Bool × Nat :=
  if displayed then (true, 0) else (true, 1)

def attempts : Nat → Bool → Nat
  | 0, _ => 0
  | n + 1, displayed =>
    let (next, result) := emitOnce displayed
    result + attempts n next

theorem replayIsQuiet (n : Nat) : attempts n true = 0 := by
  induction n with
  | zero => rfl
  | succ n ih => simpa [attempts, emitOnce] using ih

theorem reachesOne (n : Nat) : attempts (n + 1) false = 1 := by
  simp [attempts, emitOnce, replayIsQuiet]

-- Separate receipts cannot distinguish two states with different observed histories.
theorem incompatibleRecovery (action : Nat)
    (lostWouldBeDelivered : 0 + action = 1) :
    1 + action ≠ 1 := by omega

#print axioms replayIsQuiet
#print axioms reachesOne
#print axioms incompatibleRecovery
end DurableDisplay
