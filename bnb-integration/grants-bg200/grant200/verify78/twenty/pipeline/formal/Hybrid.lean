import Index
import Bitmap

/- Each immutable batch chooses its classifier before its first insertion.
   'none' routes any number of IDs to the exact table. Only numeric hits
   require injectivity. The theorem is independent of a particular parser. -/
namespace Hybrid
open BudgetReview

abbrev Classifier := Nat → Option Nat
def Unique (c : Classifier) : Prop :=
  ∀ i j n, c i = some n → c j = some n → i = j

/-- One way to discharge the numeric condition. 'spell' embeds the canonical
    prefix + suffix in the same label space as the parsed ID. -/
theorem canonicalUnique (c : Classifier) (pre : List Nat) (spell : List Nat → Nat)
    (h : ∀ i n, c i = some n → ∃ k : SuffixIndex.Key,
       i = spell (SuffixIndex.raw pre k) ∧ SuffixIndex.number k = n) : Unique c := by
  intro i j n hi hj
  obtain ⟨a,ei,ai⟩ := h i n hi
  obtain ⟨b,ej,bj⟩ := h j n hj
  rw [ei,ej,(SuffixIndex.rawExact pre a b).mpr (ai.trans bj.symm)]

theorem disabledUnique : Unique (fun _ => none) := by
  intro i j n hi
  contradiction

structure Both where
  numeric : SuffixIndex.Bitmap
  general : ExactIndex.Table

def empty : Both := ⟨SuffixIndex.zero,ExactIndex.blank⟩
def lookup (c : Classifier) (r : ExactIndex.Routes) (a : Both) (i : Nat) : Bool :=
  match c i with
  | some k => SuffixIndex.contains a.numeric k
  | none => ExactIndex.findKey r a.general i

def insert (c : Classifier) (r : ExactIndex.Routes) (a : Both) (i : Nat)
    (external : Bool) : Both :=
  match c i with
  | some k => {a with numeric := SuffixIndex.add a.numeric k}
  | none => {a with general := ExactIndex.put r a.general i external}

theorem insertSafe (c : Classifier) (r : ExactIndex.Routes) (a : Both)
    (i : Nat) (e : Bool) (h : ExactIndex.Safe r a.general) :
    ExactIndex.Safe r (insert c r a i e).general := by
  unfold insert
  split
  · exact h
  · exact ExactIndex.insertSafe _ _ _ _ h

theorem insertExact (c : Classifier) (hc : Unique c) (r : ExactIndex.Routes)
    (a : Both) (i : Nat) (e : Bool) (h : ExactIndex.Safe r a.general) :
    lookup c r (insert c r a i e) = fun j => if j = i then true else lookup c r a j := by
  funext j
  by_cases eq : j = i
  · subst j
    cases hi : c i <;>
      simp [lookup,insert,hi,SuffixIndex.exactInsert,ExactIndex.insertExact r a.general _ _ h]
  · cases hi : c i with
    | none =>
      cases hj : c j <;> simp [lookup,insert,hi,hj,eq,ExactIndex.insertExact r a.general _ _ h]
    | some k =>
      cases hj : c j with
      | none => simp [lookup,insert,hi,hj,eq]
      | some q =>
        have ne : k ≠ q := by
          intro hk
          subst q
          exact eq (hc j i k hj hi)
        simp [lookup,insert,hi,hj,eq,SuffixIndex.exactInsert,ne]

theorem emptyExact (c : Classifier) (r : ExactIndex.Routes) :
    lookup c r empty = member [] := by
  funext i
  cases hi : c i <;>
    simp [lookup,empty,hi,ExactIndex.emptyExact,SuffixIndex.contains,SuffixIndex.zero,member]

abbrev State := Nat × Both

def view (c : Classifier) (r : ExactIndex.Routes) (a : State) : Cache :=
  (a.1,lookup c r a.2)

def advance (c : Classifier) (r : ExactIndex.Routes) (external : Row → Bool)
    (p : Policy) (a : State) (x : Row) : Event × State :=
  let why := indexedReason (member p.recipients) p.single (view c r a) x
  let next := if why = .accept then
      (a.1 - x.amount,insert c r a.2 x.ident (external x))
    else a
  (⟨x,why,next.1⟩,next)

theorem advanceSafe (c : Classifier) (r : ExactIndex.Routes) (external : Row → Bool)
    (p : Policy) (a : State) (x : Row) (h : ExactIndex.Safe r a.2.general) :
    ExactIndex.Safe r (advance c r external p a x).2.2.general := by
  unfold advance
  simp only
  split
  · exact insertSafe _ _ _ _ _ h
  · exact h

theorem stepRefines (c : Classifier) (hc : Unique c) (r : ExactIndex.Routes)
    (external : Row → Bool) (p : Policy) (a : State) (x : Row)
    (h : ExactIndex.Safe r a.2.general) :
    ((advance c r external p a x).1,view c r (advance c r external p a x).2) =
      fast p (view c r a) x := by
  unfold advance fast offer
  simp only
  split <;> simp [view,insertExact c hc r a.2 _ _ h]

theorem runRefines (c : Classifier) (hc : Unique c) (r : ExactIndex.Routes)
    (external : Row → Bool) (p : Policy) (a : State)
    (xs : List Row) (h : ExactIndex.Safe r a.2.general) :
    ((run (advance c r external p) a xs).1,view c r (run (advance c r external p) a xs).2) =
       run (fast p) (view c r a) xs := by
  induction xs generalizing a with
  | nil => rfl
  | cons x xs ih =>
    simp only [run, ← stepRefines c hc r external p a x h,
      ← ih _ (advanceSafe c r external p a x h)]

theorem fullHistory (c : Classifier) (hc : Unique c) (r : ExactIndex.Routes)
    (external : Row → Bool) (p : Policy) (xs : List Row) :
    let out := run (advance c r external p) (p.cap,empty) xs
    let expected := run (step p) (0,[]) xs
    (out.1,view c r out.2) = (expected.1,cache p expected.2) := by
  have he : view c r (p.cap,empty) = cache p (0,[]) := by simp [view,emptyExact,cache]
  simp only [runRefines c hc r external p (p.cap,empty) xs (ExactIndex.blankSafe r),he]
  exact BudgetReview.fullHistory p xs (0,[]) (Nat.zero_le _)

theorem publishedBytes (c : Classifier) (hc : Unique c) (r : ExactIndex.Routes)
    (external : Row → Bool) (p : Policy) (xs : List Row) (f : ExactIndex.Formatter)
    (blocks : List (List Event))
    (order : blocks.flatten = (run (advance c r external p) (p.cap,empty) xs).1) :
    ExactIndex.staged f blocks = ExactIndex.serial f (run (step p) (0,[]) xs).1 := by
  have history := congrArg Prod.fst (fullHistory c hc r external p xs)
  rw [ExactIndex.orderedBytes,order]
  exact congrArg (ExactIndex.serial f) history

end Hybrid
#print axioms Hybrid.canonicalUnique
#print axioms Hybrid.disabledUnique
#print axioms Hybrid.insertSafe
#print axioms Hybrid.insertExact
#print axioms Hybrid.emptyExact
#print axioms Hybrid.advanceSafe
#print axioms Hybrid.stepRefines
#print axioms Hybrid.runRefines
#print axioms Hybrid.fullHistory
#print axioms Hybrid.publishedBytes
