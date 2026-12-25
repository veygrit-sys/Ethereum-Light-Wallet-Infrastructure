import Std

theorem cachedThirtyIff (fixed baselineFetch candidateFetch setup : Nat) :
    10 * (fixed + candidateFetch + setup) ≤ 7 * (fixed + baselineFetch) ↔
      3 * fixed + 10 * candidateFetch + 10 * setup ≤ 7 * baselineFetch := by
  omega

theorem coldThirtySpecialization (requests unique : Nat) :
    10 * (256 * requests + 1024 * unique) ≤ 7 * (1280 * requests) ↔
      8 * unique ≤ 5 * requests := by
  omega

#print axioms cachedThirtyIff
#print axioms coldThirtySpecialization
