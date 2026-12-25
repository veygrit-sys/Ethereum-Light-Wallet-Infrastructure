import Std

namespace OperationBounds

/-- A completion can spoil up to k clean operations and resolve any ambiguous
operations as all-protected. Operations already known direct cannot succeed. -/
def possible (clean ambiguous cap successes : Nat) : Prop :=
  ∃ spoiled resolved : Nat,
    spoiled ≤ clean ∧ spoiled ≤ cap ∧ resolved ≤ ambiguous ∧
    successes = clean - spoiled + resolved

theorem exact_counts (clean ambiguous cap successes : Nat) :
    possible clean ambiguous cap successes ↔
      clean - cap ≤ successes ∧ successes ≤ clean + ambiguous := by
  constructor
  · rintro ⟨spoiled, resolved, hs, hk, hr, h⟩
    omega
  · intro ⟨hl, hu⟩
    refine ⟨clean - successes, successes - clean, ?_⟩
    omega

theorem endpoints (clean ambiguous cap : Nat) :
    possible clean ambiguous cap (clean - cap) ∧
    possible clean ambiguous cap (clean + ambiguous) := by
  constructor <;> apply (exact_counts _ _ _ _).mpr <;> omega

#print axioms exact_counts
#print axioms endpoints

end OperationBounds
