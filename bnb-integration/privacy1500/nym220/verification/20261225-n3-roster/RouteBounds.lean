import Std

namespace RouteBounds

/-- Count bounds on the fixed roster. Each unresolved dispatch contributes at most one. -/
theorem roster_count (p u resolved : Nat) (h : resolved ≤ u) :
    p ≤ p + resolved ∧ p + resolved ≤ p + u := by
  omega

/-- The two endpoint assignments for a fixed roster. -/
theorem roster_endpoints (p u : Nat) :
    (∃ x ≤ u, p + x = p) ∧ (∃ x ≤ u, p + x = p + u) := by
  exact ⟨⟨0, by omega, by omega⟩, ⟨u, Nat.le_refl _, rfl⟩⟩

/-- Rate bounds by cross multiplication, with a certified cap on unlisted dispatches.
The lower numerator is protected confirmations. The upper numerator is the full
capped population less direct confirmations. -/
theorem capped_rates (p d yes no n k cap : Nat)
    (hp : p ≤ yes) (hd : d ≤ no) (hk : k ≤ cap)
    (hn : 0 < n + k) (ht : yes + no = n + k) :
    0 < n + cap ∧
    p * (n + k) ≤ yes * (n + cap) ∧
    yes * (n + cap) ≤ (n + cap - d) * (n + k) := by
  have hpop : n + k ≤ n + cap := by omega
  have hdpop : d ≤ n + cap := by omega
  have hlo : p * (n + k) ≤ yes * (n + cap) :=
    Nat.mul_le_mul hp hpop
  have hno : d * (n + k) ≤ no * (n + cap) :=
    Nat.mul_le_mul hd hpop
  have he : (yes + no) * (n + cap) = ((n + cap - d) + d) * (n + k) := by
    rw [ht, Nat.sub_add_cancel hdpop, Nat.mul_comm (n + k)]
  rw [Nat.add_mul, Nat.add_mul] at he
  omega

/-- Endpoint completions use the certified cap if that count is feasible. -/
theorem capped_endpoints (p d u cap : Nat) :
    p + (d + u + cap) = p + d + u + cap ∧
    (p + u + cap) + d = p + d + u + cap ∧
    p + u + cap = p + d + u + cap - d := by
  omega

#print axioms roster_count
#print axioms roster_endpoints
#print axioms capped_rates
#print axioms capped_endpoints

end RouteBounds
