import Std

/- Stable batch policy and time. IDs and recipients are injectively encoded labels.
   Scope and field validity are inputs, not the result of a verified wire decoder. -/
namespace BudgetReview

structure Policy where
  cap : Nat
  single : Nat
  recipients : List Nat

structure Row where
  ident : Nat
  recipient : Nat
  amount : Nat
  scope : Bool
  wellFormed : Bool

inductive Reason where
 | accept | replay | scope | policy | budget
 deriving DecidableEq

structure Event where
  row : Row
  reason : Reason
  remaining : Nat

abbrev Ledger := Nat × List Nat -- booked total and accepted IDs, newest first
abbrev Cache := Nat × (Nat → Bool) -- remaining and a membership oracle

def member (xs : List Nat) (i : Nat) : Bool := decide (i ∈ xs)
def cache (p : Policy) (a : Ledger) : Cache := (p.cap-a.1, member a.2)

def reason (p : Policy) (a : Ledger) (r : Row) : Reason :=
  if r.ident ∈ a.2 then .replay
  else if !r.scope then .scope
  else if r.wellFormed ∧ r.recipient ∈ p.recipients then
    if 0 < r.amount ∧ r.amount ≤ p.single ∧ a.1+r.amount ≤ p.cap then .accept else .budget
  else .policy

def indexedReason (allowed : Nat → Bool) (s : Nat) (a : Cache) (r : Row) : Reason :=
  if a.2 r.ident then .replay
  else if !r.scope then .scope
  else if !(r.wellFormed && allowed r.recipient) then .policy
  else if 0 < r.amount ∧ r.amount ≤ min s a.1 then .accept else .budget

def step (p : Policy) (a : Ledger) (r : Row) : Event × Ledger :=
  let tag := reason p a r
  let next := if tag = .accept then (a.1+r.amount,r.ident::a.2) else a
  (⟨r,tag,p.cap-next.1⟩,next)

def offer (allowed : Nat → Bool) (s : Nat) (a : Cache) (r : Row) : Event × Cache :=
  let tag := indexedReason allowed s a r
  let next := if tag = .accept then
      (a.1-r.amount,fun i => if i = r.ident then true else a.2 i)
    else a
  (⟨r,tag,next.1⟩,next)

def fast (p : Policy) := offer (member p.recipients) p.single

def run {α : Type} (f : α → Row → Event × α) : α → List Row → List Event × α
 | a, [] => ([],a)
 | a, r::rs =>
    let d := f a r
    let tail := run f d.2 rs
    (d.1::tail.1,tail.2)

theorem insertMember (xs : List Nat) (k : Nat) :
    member (k::xs) = (fun j => if j = k then true else member xs j) := by
  funext j
  by_cases h : j=k <;> simp [h,member]

theorem eligible (p : Policy) (a : Ledger) (r : Row) :
    reason p a r = .accept ↔
    r.ident ∉ a.2 ∧ r.scope = true ∧ r.wellFormed = true ∧ r.recipient ∈ p.recipients ∧
    0 < r.amount ∧ r.amount ≤ p.single ∧ a.1+r.amount ≤ p.cap := by
  simp [reason]
  <;> grind

theorem sameReason (p : Policy) (a : Ledger) (r : Row) (h : a.1 ≤ p.cap) :
    indexedReason (member p.recipients) p.single (cache p a) r = reason p a r := by
  have hfit : r.amount ≤ min p.single (p.cap-a.1) ↔
      r.amount ≤ p.single ∧ a.1+r.amount ≤ p.cap := by omega
  simp only [indexedReason,reason,cache,member,decide_eq_true_eq,hfit]
  split
  · rfl
  split
  · rfl
  by_cases hv : r.wellFormed = true <;>
    by_cases hx : r.recipient ∈ p.recipients <;> simp [hv,hx]

theorem stepBound (p : Policy) (a : Ledger) (r : Row) (h : a.1 ≤ p.cap) :
    (step p a r).2.1 ≤ p.cap := by
  by_cases acc : reason p a r = .accept
  · have e := (eligible p a r).mp acc
    simp [step,acc,e.2.2.2.2.2.2]
  · simp [step,acc,h]

theorem sameStep (p : Policy) (a : Ledger) (r : Row) (h : a.1 ≤ p.cap) :
    fast p (cache p a) r = ((step p a r).1,cache p (step p a r).2) := by
  unfold fast offer
  simp only [sameReason p a r h]
  by_cases yes : reason p a r = .accept <;>
    simp [step,yes,cache,insertMember,Nat.sub_sub]

/-- The fast scan retains all reasons, balances and input rows and the complete final ID set. -/
theorem fullHistory (p : Policy) (xs : List Row) (a : Ledger) (h : a.1 ≤ p.cap) :
    run (fast p) (cache p a) xs =
      ((run (step p) a xs).1,cache p (run (step p) a xs).2) := by
  induction xs generalizing a with
  | nil => rfl
  | cons x xs ih =>
    simp only [run,sameStep p a x h,ih (step p a x).2 (stepBound p a x h)]

theorem appendRun {α : Type} (f : α → Row → Event × α) (a : α) (xs ys : List Row) :
    run f a (xs++ys) =
     ((run f a xs).1 ++ (run f (run f a xs).2 ys).1,(run f (run f a xs).2 ys).2) := by
  induction xs generalizing a with
  | nil => simp [run]
  | cons x xs ih => simp only [List.cons_append,run,ih]

/-- Rehydrating from the original accepted prefix preserves even a mixed suffix. -/
theorem resume (p : Policy) (a : Ledger) (xs ys : List Row) (h : a.1 ≤ p.cap) :
    run (fast p) (cache p a) (xs++ys) =
     ((run (step p) a xs).1 ++ (run (fast p) (cache p (run (step p) a xs).2) ys).1,
       (run (fast p) (cache p (run (step p) a xs).2) ys).2) := by
  rw [appendRun,fullHistory p xs a h]

theorem replayPriority (p : Policy) (a : Ledger) (r : Row) (seen : r.ident ∈ a.2) :
    step p a r = (⟨r,.replay,p.cap-a.1⟩,a) := by
  simp [step,reason,seen]

theorem heldState (p : Policy) (a : Ledger) (r : Row) (held : reason p a r ≠ .accept) :
    (step p a r).2 = a := by simp [step,held]

theorem noDuplicates (p : Policy) (xs : List Row) (a : Ledger) (h : a.2.Nodup) :
    (run (step p) a xs).2.2.Nodup := by
  induction xs generalizing a with
  | nil => exact h
  | cons x xs ih =>
    simp only [run]
    apply ih
    by_cases yes : reason p a x = .accept
    · simp [step,yes,((eligible p a x).mp yes).1,h]
    · rw [heldState p a x yes]
      exact h

theorem boundedStep (p : Policy) (a : Ledger) (r : Row) (bits : Nat)
    (h : a.1 ≤ p.cap) (width : p.cap < 2^bits) :
    (step p a r).2.1 < 2^bits ∧ (step p a r).1.remaining < 2^bits := by
  refine ⟨Nat.lt_of_le_of_lt (stepBound p a r h) width, ?_⟩
  exact Nat.lt_of_le_of_lt (Nat.sub_le p.cap _) width

#print axioms insertMember
#print axioms eligible
#print axioms sameReason
#print axioms stepBound
#print axioms sameStep
#print axioms fullHistory
#print axioms appendRun
#print axioms resume
#print axioms replayPriority
#print axioms heldState
#print axioms noDuplicates
#print axioms boundedStep

def code : Reason → String
  | .accept => "0"
  | .replay => "1"
  | .scope => "2"
  | .policy => "3"
  | .budget => "4"

def rows : List Nat → List Row
 | i::r::x::s::v::tail => ⟨i,r,x,s==1,v==1⟩ :: rows tail
 | _ => []

def compare (b s : Nat) (xs : List Row) : String :=
  let p : Policy := ⟨b,s,[2,9]⟩
  let a : Ledger := (0,[])
  let out := run (fast p) (cache p a) xs
  let vals := out.1.map (fun e => code e.reason ++ ":" ++ toString e.remaining)
  String.intercalate "," (vals++[toString out.2.1])

end BudgetReview

def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (line.trimAscii.toString.splitOn " ").map String.toNat! with
    | b::s::xs =>
      if xs.length%5 ≠ 0 then throw (IO.userError "bad row length")
      IO.println (BudgetReview.compare b s (BudgetReview.rows xs))
    | _ => throw (IO.userError "missing limits")
