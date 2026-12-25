import Std
namespace Audit
def admit (limit reserved request : Nat) : Bool :=
  decide (reserved ≤ limit && request ≤ limit - reserved && 0 < request)
theorem admit_spec (l r x : Nat) :
  admit l r x = true ↔ 0 < x ∧ r + x ≤ l := by
  simp [admit]
  omega
def quant (x : Nat) := (3*x+2)/4
theorem quant_spec (x y : Nat) :
    quant x = y ↔ 4*y ≤ 3*x+2 ∧ 3*x+2 < 4*(y+1) := by
  unfold quant
  omega
def scale (raw multiplier : Nat) := (raw*multiplier)/1000000000000000000
theorem scale_spec (r m y : Nat) :
    scale r m = y ↔ 1000000000000000000*y ≤ r*m ∧ r*m < 1000000000000000000*(y+1) := by
  unfold scale
  omega
def visible (effective known cutoff : Nat) : Bool :=
  decide (effective ≤ known ∧ known ≤ cutoff)
theorem visible_spec (e k c : Nat) :
    visible e k c = true ↔ e ≤ k ∧ e ≤ c ∧ k ≤ c := by
  simp [visible]
  omega
#print axioms admit_spec
#print axioms quant_spec
#print axioms scale_spec
#print axioms visible_spec
end Audit
open Audit
def main : IO Unit := do
  let stdin ← IO.getStdin
  repeat
    let line ← stdin.getLine
    if line.isEmpty then break
    match (line.trimAscii.toString.splitOn " ").map String.toNat? with
    | [some a, some b, some c] =>
      IO.println s!"{admit a b c} {quant c} {scale a b} {visible a b c}"
    | _ => IO.println "invalid"
