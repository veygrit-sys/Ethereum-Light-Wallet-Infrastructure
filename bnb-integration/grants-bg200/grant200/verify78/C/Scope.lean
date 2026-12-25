import Std
namespace AssetScope

def ageOK (issued now bound : Nat) : Bool :=
  decide (issued ≤ now ∧ now - issued ≤ bound)

theorem age_iff (i n b : Nat) :
    ageOK i n b = true ↔ i ≤ n ∧ n ≤ i + b := by
  simp [ageOK]
  omega

theorem two_clocks (p r n a b : Nat) :
    (ageOK p n a && ageOK r n b) = true ↔
      p ≤ n ∧ r ≤ n ∧ n ≤ p + a ∧ n ≤ r + b := by
  simp only [Bool.and_eq_true, age_iff]
  omega

theorem exact_remainder (u m d : Nat) (h : d > 0) :
    (u*m)%d + d*((u*m)/d) = u*m ∧ (u*m)%d < d := by
  exact ⟨Nat.mod_add_div _ _, Nat.mod_lt _ h⟩

theorem single_difference (rest omitted : Nat) :
    (rest + omitted) - rest = omitted := by omega

theorem refund_asof (credit refund cutoff posted : Nat) (h : cutoff < posted) :
    (credit : Int) - (if posted ≤ cutoff then (refund : Int) else 0) = credit := by
  simp [Nat.not_le.mpr h]

#print axioms age_iff
#print axioms two_clocks
#print axioms exact_remainder
#print axioms single_difference
#print axioms refund_asof
end AssetScope
