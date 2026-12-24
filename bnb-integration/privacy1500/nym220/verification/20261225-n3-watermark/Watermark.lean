import Std

namespace Watermark
def observed : List Bool → Nat
  | [] => 0
  | true :: rest => observed rest + 1
  | false :: rest => observed rest

def missing : List Bool → Nat
  | [] => 0
  | true :: rest => missing rest
  | false :: rest => missing rest + 1

theorem split (rows : List Bool) : observed rows + missing rows = rows.length := by
  induction rows with
  | nil => rfl
  | cons head rest ih =>
    cases head <;> simp [observed, missing, ← ih, Nat.add_assoc, Nat.add_left_comm, Nat.add_comm]

theorem exactMissing (rows : List Bool) (terminal : Nat)
    (covers : rows.length = terminal) :
    missing rows = terminal - observed rows := by
  have := split rows
  omega

theorem complete_iff (rows : List Bool) (terminal : Nat)
    (covers : rows.length = terminal) :
    (missing rows = 0 ↔ observed rows = terminal) := by
  have := split rows
  omega

#print axioms exactMissing
#print axioms complete_iff
end Watermark
