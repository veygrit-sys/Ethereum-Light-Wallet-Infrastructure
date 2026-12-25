import Std

/- Arithmetic refinement. Scope, identity, policy, and non-replay checks precede
   this model. No action or settlement follows from these arithmetic decisions. -/
namespace BatchBudget

abbrev History := List (Bool × Nat)
abbrev State := History × Nat

def debit (b s x : Nat) : Bool × Nat :=
  if 0 < x ∧ x ≤ s ∧ x ≤ b then (true,b-x) else (false,b)

def scalar (s : Nat) : Nat → List Nat → State
 | b, [] => ([],b)
 | b, x::xs =>
   let d := debit b s x
   let suffix := scalar s d.2 xs
   (d :: suffix.1, suffix.2)

/-- A single scan with an absolute starting balance b and prefix offset u. -/
def scan (b : Nat) : Nat → List Nat → History
 | _, [] => []
 | u, x::xs => (true,b-(u+x)) :: scan b (u+x) xs

def Valid (s : Nat) (xs : List Nat) : Prop :=
  ∀ a ∈ xs, 0 < a ∧ a ≤ s

theorem refineScan (b s : Nat) (xs : List Nat) (valid : Valid s xs) (u : Nat)
    (fit : u + xs.sum ≤ b) :
    scalar s (b-u) xs = (scan b u xs,b-(u+xs.sum)) := by
  induction xs generalizing u with
  | nil => simp [scalar, scan]
  | cons x xs ih =>
    simp only [List.sum_cons] at fit
    have hx := valid x (by simp)
    have tail : Valid s xs := fun a h => valid a (List.mem_cons_of_mem _ h)
    have step : debit (b-u) s x = (true,b-(u+x)) := by
      unfold debit
      rw [if_pos (show 0<x ∧ x≤s ∧ x≤b-u from ⟨hx.1,hx.2,by omega⟩)]
      rw [Nat.sub_sub]
    simp only [scalar, step, scan, List.sum_cons]
    rw [ih tail (u+x) (by omega), Nat.add_assoc]

theorem allFit (b s : Nat) (xs : List Nat) (valid : Valid s xs)
    (fit : xs.sum ≤ b) :
    scalar s b xs = (scan b 0 xs,b-xs.sum) := by
  simpa using refineScan b s xs valid 0 (by omega)

/-- Closed form for uniform amounts, k requests already processed. -/
def closed (b a : Nat) : Nat → Nat → History
 | _, 0 => []
 | k, n+1 => (true,b-(k+1)*a) :: closed b a (k+1) n

theorem uniformScan (b a n k : Nat) :
    scan b (k*a) (List.replicate n a) = closed b a k n := by
  induction n generalizing k with
  | zero => simp [scan,closed]
  | succ n ih =>
    rw [List.replicate_succ, scan, closed, ← Nat.succ_mul, ih]

theorem fixedHistory (b s a n : Nat) (pos : 0<a) (single : a≤s)
    (fit : n*a ≤ b) :
    scalar s b (List.replicate n a) = (closed b a 0 n,b-n*a) := by
  have h : Valid s (List.replicate n a) := by
    intro x hx
    have eq : x=a := (List.mem_replicate.mp hx).2
    rw [eq]
    exact ⟨pos,single⟩
  have hs : (List.replicate n a).sum = n*a := by
    clear fit h
    induction n with
    | zero => simp
    | succ n ih =>
      rw [List.replicate_succ,List.sum_cons,ih,Nat.succ_mul,Nat.add_comm]
  rw [allFit b s _ h (by rwa [hs]),hs]
  simpa using congrArg (fun z : History => (z,b-n*a)) (uniformScan b a n 0)

theorem fixedThreshold (b n a : Nat) (pos : 0<a) :
    n*a ≤ b ↔ n ≤ b/a := (Nat.le_div_iff_mul_le pos).symm

/-- Exact replay from an unchanged prefix even if the prefix contains holds. -/
theorem appendReplay (s b : Nat) (xs ys : List Nat) :
    scalar s b (xs ++ ys) =
     ((scalar s b xs).1 ++ (scalar s (scalar s b xs).2 ys).1,
       (scalar s (scalar s b xs).2 ys).2) := by
  induction xs generalizing b with
  | nil => simp [scalar]
  | cons x xs ih => simp only [List.cons_append, scalar, ih]

theorem blockHistory (s b : Nat) (xs ys : List Nat)
    (vx : Valid s xs) (vy : Valid s ys) (fit : xs.sum + ys.sum ≤ b) :
    scalar s b (xs ++ ys) =
    (scan b 0 xs ++ scan b xs.sum ys,b-(xs.sum+ys.sum)) := by
  rw [appendReplay, allFit b s xs vx (by omega)]
  simp only
  rw [refineScan b s ys vy xs.sum fit]

theorem prefixBound (x y b bound : Nat) (fit : x+y ≤ b) (safe : b<bound) :
    x<bound ∧ x+y<bound ∧ b-(x+y)<bound ∧ b-x-y=b-(x+y) := by omega

theorem afterHold (s b x y : Nat) (over : b<x)
    (valid : 0<y ∧ y≤s ∧ y≤b) :
    scalar s b [x,y] = ([(false,b),(true,b-y)],b-y) := by
  simp [scalar,debit,valid,show ¬ x≤b by omega]

#print axioms refineScan
#print axioms allFit
#print axioms uniformScan
#print axioms fixedHistory
#print axioms fixedThreshold
#print axioms appendReplay
#print axioms blockHistory
#print axioms prefixBound
#print axioms afterHold
end BatchBudget

/-- Test adapter for generated, space-separated natural numbers. -/
def main : IO Unit := do
  let input ← IO.getStdin
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    match (line.trimAscii.toString.splitOn " ").map String.toNat! with
    | b::s::xs =>
      let (h,f) := BatchBudget.scalar s b xs
      let parts := h.map fun z => (if z.1 then "1" else "0") ++ toString z.2
      IO.println (String.intercalate "," (parts ++ [toString f]))
    | _ => throw (IO.userError "missing budget")
