import Std

namespace PairedLedger
abbrev Slot := Bool × Bool

def observed (test : Slot → Bool) : List Slot → Nat
  | [] => 0
  | x :: xs => (if test x then 1 else 0) + observed test xs

def leftCount := observed Prod.fst
def rightCount := observed Prod.snd
def overlap := observed (fun x => x.1 && x.2)
def missing := observed (fun x => !(x.1 || x.2))

theorem balance (rows : List Slot) :
    leftCount rows + rightCount rows + missing rows = rows.length + overlap rows := by
  induction rows with
  | nil => rfl
  | cons row rest ih =>
    rcases row with ⟨a,b⟩
    cases a <;> cases b <;>
      simp [leftCount, rightCount, overlap, missing, observed] at * <;> omega

theorem exactMissing (rows : List Slot) (expected : Nat) (size : rows.length = expected) :
    missing rows = expected + overlap rows - (leftCount rows + rightCount rows) := by
  have h := balance rows
  omega

theorem complete_iff (rows : List Slot) :
    (missing rows = 0 ↔ leftCount rows + rightCount rows = rows.length + overlap rows) := by
  have h := balance rows
  omega

theorem countMono (f g : Slot → Bool) (pointwise : ∀ x, f x = true → g x = true)
    (rows : List Slot) : observed f rows ≤ observed g rows := by
  induction rows with
  | nil => simp [observed]
  | cons x rest ih =>
    cases fx : f x
    · simp [observed, fx]
      omega
    · simp [observed, fx, pointwise x fx, ih]

theorem boundsFromTotals (rows : List Slot) :
    rows.length - (leftCount rows + rightCount rows) ≤ missing rows ∧
    missing rows ≤ rows.length - max (leftCount rows) (rightCount rows) := by
  have leftWithin : overlap rows ≤ leftCount rows :=
    countMono _ _ (fun _ h => (Bool.and_eq_true_iff.mp h).1) rows
  have rightWithin : overlap rows ≤ rightCount rows :=
    countMono _ _ (fun _ h => (Bool.and_eq_true_iff.mp h).2) rows
  have h := balance rows
  constructor
  · omega
  · have hl : missing rows + leftCount rows ≤ rows.length := by omega
    have hr : missing rows + rightCount rows ≤ rows.length := by omega
    by_cases cmp : leftCount rows ≤ rightCount rows
    · rw [Nat.max_eq_right cmp]
      omega
    · rw [Nat.max_eq_left (by omega)]
      omega

#print axioms exactMissing
#print axioms complete_iff
#print axioms boundsFromTotals
end PairedLedger
