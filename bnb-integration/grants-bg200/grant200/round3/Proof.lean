import Std

namespace ReservationLifecycle

theorem settle_preserves_committed (other settled reserved : Nat) :
    other + (settled + reserved) = (other + reserved) + settled := by omega

theorem release_preserves_cap (other settled reserved cap : Nat)
    (h : (other + reserved) + settled ≤ cap) : other + settled ≤ cap := by omega

theorem freed_budget_iff (other settled amount cap : Nat) :
    other + settled + amount ≤ cap ↔ amount ≤ cap - (other + settled) ∧ other + settled ≤ cap := by
  omega

theorem expiry_complement (now expiry : Nat) : ¬ now < expiry ↔ expiry ≤ now := by omega

theorem settled_amount_still_limits (other settled amount cap : Nat)
    (h : other + settled + amount > cap) : ¬ (other + settled + amount ≤ cap) := by omega

end ReservationLifecycle
#print axioms ReservationLifecycle.settle_preserves_committed
#print axioms ReservationLifecycle.release_preserves_cap
#print axioms ReservationLifecycle.freed_budget_iff
#print axioms ReservationLifecycle.expiry_complement
#print axioms ReservationLifecycle.settled_amount_still_limits
