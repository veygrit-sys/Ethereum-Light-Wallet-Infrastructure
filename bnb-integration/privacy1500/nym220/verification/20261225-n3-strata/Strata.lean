import Std

namespace StratifiedMissing
def count : List Nat → Nat
  | [] => 0
  | cap :: caps => cap + count caps

inductive Fits : List Nat → Nat → Prop where
  | nil : Fits [] 0
  | cons {cap k total caps} : k ≤ cap → Fits caps total → Fits (cap :: caps) (k + total)

theorem upper {caps : List Nat} {k : Nat} (h : Fits caps k) : k ≤ count caps := by
  induction h with
  | nil => simp [count]
  | cons hcap htail ih =>
    simp only [count]
    omega

theorem construct (caps : List Nat) (k : Nat) (h : k ≤ count caps) : Fits caps k := by
  induction caps generalizing k with
  | nil =>
    simp [count] at h
    subst k
    exact Fits.nil
  | cons cap rest ih =>
    simp only [count] at h
    let a := min k cap
    let b := k - a
    have ha : a ≤ cap := Nat.min_le_right _ _
    have hab : a + b = k := by
      dsimp [b]
      have := Nat.min_le_left k cap
      dsimp [a] at *
      omega
    have hb : b ≤ count rest := by
      change k - min k cap ≤ count rest
      by_cases hk : k ≤ cap
      · rw [Nat.min_eq_left hk, Nat.sub_self]
        exact Nat.zero_le _
      · rw [Nat.min_eq_right (by omega)]
        omega
    rw [← hab]
    exact Fits.cons ha (ih b hb)

theorem exactBound {caps : List Nat} {global k : Nat} :
    (Fits caps k ∧ k ≤ global) ↔ k ≤ min global (count caps) := by
  constructor
  · intro h
    exact Nat.le_min.mpr ⟨h.2, upper h.1⟩
  · intro h
    exact ⟨construct caps k (Nat.le_min.mp h).2, (Nat.le_min.mp h).1⟩

#print axioms exactBound
end StratifiedMissing
