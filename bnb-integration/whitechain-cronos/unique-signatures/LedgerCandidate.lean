import Std

-- Abstract natural-number budget, exact nonce equality model.
-- Does not prove SQLite, C++/Rust implementations, cryptography, crash durability or concurrency.
structure Ledger where
  left : Nat
  spent : Nat
  seen : List Nat
  deriving Repr

def step (s : Ledger) (nonce amount : Nat) : Ledger :=
  if nonce ∈ s.seen then s
  else if 0 < amount ∧ amount ≤ s.left then
    {left := s.left - amount, spent := s.spent + amount, seen := nonce :: s.seen}
  else s

def applyAll (s : Ledger) (xs : List (Nat × Nat)) : Ledger :=
  match xs with
  | [] => s
  | (n,a) :: rest => applyAll (step s n a) rest

theorem duplicate_no_change (s : Ledger) (n a : Nat) (h : n ∈ s.seen) :
    step s n a = s := by simp [step, h]

theorem step_conservation (s : Ledger) (n a : Nat) :
    (step s n a).left + (step s n a).spent = s.left + s.spent := by
  unfold step
  split
  · rfl
  · split
    · rename_i h
      simp only
      omega
    · rfl

theorem step_no_overdraft (s : Ledger) (n a : Nat) :
    (step s n a).left ≤ s.left := by
  unfold step
  split
  · exact Nat.le_refl _
  · split
    · exact Nat.sub_le _ _
    · exact Nat.le_refl _

theorem batch_conservation (s : Ledger) (xs : List (Nat × Nat)) :
    (applyAll s xs).left + (applyAll s xs).spent = s.left + s.spent := by
  induction xs generalizing s with
  | nil => rfl
  | cons pair rest ih =>
    cases pair with
    | mk n a =>
      simp only [applyAll]
      rw [ih (step s n a), step_conservation]

theorem batch_no_overdraft (s : Ledger) (xs : List (Nat × Nat)) :
    (applyAll s xs).left ≤ s.left := by
  induction xs generalizing s with
  | nil => exact Nat.le_refl _
  | cons pair rest ih =>
    cases pair with
    | mk n a =>
      simp only [applyAll]
      exact Nat.le_trans (ih (step s n a)) (step_no_overdraft s n a)

#print axioms duplicate_no_change
#print axioms step_conservation
#print axioms step_no_overdraft
#print axioms batch_conservation
#print axioms batch_no_overdraft
