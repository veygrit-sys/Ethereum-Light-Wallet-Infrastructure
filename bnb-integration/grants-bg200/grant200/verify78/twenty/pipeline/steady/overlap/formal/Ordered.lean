import Std
namespace Ordered

abbrev Bytes := List UInt8
inductive Code where
 | replay | scope | policy | budget | accepted
deriving DecidableEq
structure Row where
  raw : Bytes
  id : Bytes
  valid : Bool
  inScope : Bool
  permitted : Bool
  amount : Option Nat

/-- Account state and both observable sequences, in input order. -/
structure State where
  rest : Nat
  seen : List Bytes
  replies : List (Code × Nat)
  kept : List Bytes

def known (s : State) (id : Bytes) (valid : Bool) := valid && decide (id ∈ s.seen)

def reject (s : State) (c : Code) : State :=
  { s with replies := s.replies ++ [(c,s.rest)] }

def accept (s : State) (id raw : Bytes) (cost : Nat) : State :=
  {rest := s.rest-cost, seen := id :: s.seen,
   replies := s.replies ++ [(.accepted,s.rest-cost)], kept := s.kept ++ [raw]}

/-- Replay-first sequential review. Malformed numbers fail the policy check. -/
def review (cap : Nat) (s : State) (r : Row) : State :=
  if known s r.id r.valid then reject s .replay
  else if !r.inScope then reject s .scope
  else if !r.valid || !r.permitted then reject s .policy
  else match r.amount with
    | none => reject s .policy
    | some n =>
      if n = 0 ∨ cap < n ∨ s.rest < n then reject s .budget
      else accept s r.id r.raw n

inductive Preliminary where
 | refused (code : Code)
 | candidate (cost : Nat)

structure Ready where
  raw : Bytes
  id : Bytes
  valid : Bool
  verdict : Preliminary

/-- No mutable state is read in the producer. -/
def prepare (cap : Nat) (r : Row) : Ready :=
  ⟨r.raw,r.id,r.valid,
    if !r.inScope then .refused .scope
    else if !r.valid || !r.permitted then .refused .policy
    else match r.amount with
      | none => .refused .policy
      | some n =>
        if n = 0 ∨ cap < n then .refused .budget else .candidate n⟩

def commit (s : State) (a : Ready) : State :=
  if known s a.id a.valid then reject s .replay
  else match a.verdict with
    | .refused c => reject s c
    | .candidate n => if s.rest < n then reject s .budget else accept s a.id a.raw n

theorem replayFirst (s : State) (a : Ready) (k : known s a.id a.valid = true) :
    commit s a = reject s .replay := by simp [commit,k]

theorem rejection (s : State) (c : Code) :
    (reject s c).rest = s.rest ∧ (reject s c).seen = s.seen ∧
    (reject s c).kept = s.kept := by exact ⟨rfl,rfl,rfl⟩

theorem stepExact (cap : Nat) (s : State) (r : Row) :
    commit s (prepare cap r) = review cap s r := by
  unfold commit prepare review
  simp only
  by_cases k : known s r.id r.valid = true
  · simp [k]
  by_cases sc : (!r.inScope) = true
  · simp only [if_neg k,if_pos sc]
  by_cases deny : (!r.valid || !r.permitted) = true
  · simp only [if_neg k,if_neg sc,if_pos deny]
  simp only [if_neg k,if_neg sc,if_neg deny]
  cases r.amount with
  | none => rfl
  | some n =>
    by_cases early : n = 0 ∨ cap < n
    · have h : n = 0 ∨ cap < n ∨ s.rest < n := by omega
      simp [early,h]
    · have nz : n ≠ 0 := by omega
      have small : ¬cap < n := by omega
      simp [nz,small]

theorem oneBlock (cap : Nat) (s : State) (rows : List Row) :
    (rows.map (prepare cap)).foldl commit s = rows.foldl (review cap) s := by
  induction rows generalizing s with
  | nil => rfl
  | cons r rs ih => simp only [List.map_cons,List.foldl_cons,stepExact,ih]

def consume (s : State) (bs : List (List Ready)) :=
  bs.foldl (fun prev block => block.foldl commit prev) s

theorem orderedBlocks (cap : Nat) (s : State) (bs : List (List Row)) :
    consume s (bs.map (List.map (prepare cap))) = bs.flatten.foldl (review cap) s := by
  unfold consume
  induction bs generalizing s with
  | nil => rfl
  | cons b rest ih =>
    simp only [List.map_cons,List.foldl_cons,List.flatten_cons,List.foldl_append,oneBlock,ih]

theorem released (cap : Nat) (s : State) (rows : List Row) (bs : List (List Row))
    (fifo : bs.flatten = rows) :
    consume s (bs.map (List.map (prepare cap))) = rows.foldl (review cap) s := by
  rw [orderedBlocks,fifo]

theorem emitsOnce (s : State) (a : Ready) :
    (commit s a).replies.length = s.replies.length + 1 := by
  unfold commit
  split
  · simp [reject]
  split
  · simp [reject]
  split <;> simp [accept,reject]

theorem replyCount (cap : Nat) (s : State) (bs : List (List Row)) :
    (consume s (bs.map (List.map (prepare cap)))).replies.length =
      s.replies.length + bs.flatten.length := by
  rw [orderedBlocks]
  induction bs.flatten generalizing s with
  | nil => rfl
  | cons r rs ih =>
    rw [List.foldl_cons, ih, ← stepExact, emitsOnce, List.length_cons]
    omega

#print axioms replayFirst
#print axioms rejection
#print axioms stepExact
#print axioms oneBlock
#print axioms orderedBlocks
#print axioms released
#print axioms emitsOnce
#print axioms replyCount
end Ordered
