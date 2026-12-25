import Std

namespace RouteErrors
def feasible (p d u ep ed total : Nat) : Prop :=
  ∃ a b c : Nat, p - ep ≤ a ∧ a ≤ p ∧ b ≤ d ∧ b ≤ ed ∧ c ≤ u ∧ a + b + c = total

theorem addIntervals (low width extra t : Nat) (lo : low ≤ t)
    (hi : t ≤ low + width + extra) :
    ∃ x y : Nat, low ≤ x ∧ x ≤ low + width ∧ y ≤ extra ∧ x + y = t := by
  refine ⟨min t (low + width), t - min t (low + width), ?_, ?_, ?_, ?_⟩
  · exact Nat.le_min.mpr ⟨lo, by omega⟩
  · exact Nat.min_le_right _ _
  · by_cases h : t ≤ low + width
    · simp [Nat.min_eq_left h]
    · rw [Nat.min_eq_right (by omega)]
      omega
  · have h := Nat.min_le_left t (low + width)
    omega

theorem exactInterval (p d u ep ed total : Nat) :
    feasible p d u ep ed total ↔
      p - ep ≤ total ∧ total ≤ p + min d ed + u := by
  constructor
  · rintro ⟨a, b, c, aLo, aHi, bHi, bErr, cHi, sum⟩
    have hb := Nat.le_min.mpr ⟨bHi, bErr⟩
    omega
  · rintro ⟨lo, hi⟩
    let lower := p - ep
    let cap := min d ed
    have expanded : lower + (p - lower) = p := by dsimp [lower]; omega
    obtain ⟨a, rest, al, ah, rh, join⟩ :=
      addIntervals lower (p - lower) (cap + u) total lo (by dsimp [cap]; omega)
    obtain ⟨b, c, _, bh, ch, pair⟩ := addIntervals 0 cap u rest (by omega) (by omega)
    have bd : b ≤ d := Nat.le_trans (by omega : b ≤ cap) (Nat.min_le_left _ _)
    have be : b ≤ ed := Nat.le_trans (by omega : b ≤ cap) (Nat.min_le_right _ _)
    exact ⟨a,b,c,al,by omega,bd,be,ch,by omega⟩

#print axioms exactInterval
end RouteErrors
