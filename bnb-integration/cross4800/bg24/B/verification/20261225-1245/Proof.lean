import Std

namespace SnapshotLookup

def cachedPair {K V : Type} [DecidableEq K] (k₁ k₂ : K) (v₁ v₂ : V) : V × V :=
  (v₁, if k₁ = k₂ then v₁ else v₂)

theorem pair_agrees_iff {K V : Type} [DecidableEq K] (k₁ k₂ : K) (v₁ v₂ : V) :
    cachedPair k₁ k₂ v₁ v₂ = (v₁, v₂) ↔ (k₁ = k₂ → v₁ = v₂) := by
  by_cases h : k₁ = k₂
  · simp [cachedPair, h]
  · simp [cachedPair, h]

end SnapshotLookup
#print axioms SnapshotLookup.pair_agrees_iff
