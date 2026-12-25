import Std

namespace Ax2Stored
inductive Outcome where
  | inserted | repeated | conflict
  deriving DecidableEq

def apply (stored : Option Nat) (value : Nat) : Option Nat × Outcome :=
  match stored with
  | none => (some value, .inserted)
  | some prior => (some prior, if value = prior then .repeated else .conflict)

theorem durableFirst (first later : Nat) : (apply (some first) later).1 = some first := rfl

theorem repeatIff (first later : Nat) :
    (apply (some first) later).2 = .repeated ↔ later = first := by
  simp [apply]

theorem conflictIff (first later : Nat) :
    (apply (some first) later).2 = .conflict ↔ later ≠ first := by
  simp [apply]

def replay : List Nat → Option Nat → Option Nat
  | [], state => state
  | v :: vs, state => replay vs (apply state v).1

theorem unchangedOnReplay (first : Nat) (later : List Nat) :
    replay later (some first) = some first := by
  induction later with
  | nil => rfl
  | cons v vs ih => simpa [replay, durableFirst] using ih

#print axioms durableFirst
#print axioms repeatIff
#print axioms conflictIff
#print axioms unchangedOnReplay
end Ax2Stored
