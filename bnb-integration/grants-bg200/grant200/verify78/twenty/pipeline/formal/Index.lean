import Review

/- Refinement of an immutable, insertion-only index. Byte keys are represented by
   a reversible label. Neither the routing function nor the stamp is assumed
   collision-free. Slots are modeled in reverse insertion order. -/
namespace ExactIndex
open BudgetReview

def label : List UInt8 → Nat
  | [] => 0
  | b::bs => 1 + b.toNat + 256 * label bs

theorem labelExact (xs ys : List UInt8) : label xs = label ys ↔ xs = ys := by
  constructor
  · induction xs generalizing ys with
    | nil => cases ys <;> simp [label] <;> omega
    | cons b bs ih =>
      cases ys with
      | nil => simp [label]
      | cons d ds =>
        simp only [label]
        intro h
        have hb := b.toNat_lt
        have hd := d.toNat_lt
        have hb' : b.toNat = d.toNat := by omega
        have he : b = d := UInt8.toNat_inj.mp hb'
        have ht : label bs = label ds := by omega
        rw [he, ih ds ht]
  · exact congrArg label

structure Routes where
  bucket : Nat → Nat
  stamp : Nat → Nat
  capacity : Nat

abbrev Cell := Nat × Nat
structure Table where
  bins : Nat → List Cell
  spill : List Nat
  external : Bool
  emptyKey : Bool

def blank : Table := ⟨fun _ => [], [], false, false⟩
def cell (r : Routes) (k : Nat) : Cell := (r.stamp k, k)
def matchCell (r : Routes) (k : Nat) (x : Cell) : Bool :=
  decide (x.1 = r.stamp k) && decide (x.2 = k)

theorem exactStamp (r : Routes) (i j : Nat) :
    matchCell r i (cell r j) = true ↔ i = j := by
  simp [matchCell,cell]
  grind

theorem matchesBytes (r : Routes) (xs ys : List UInt8) :
    matchCell r (label xs) (cell r (label ys)) = true ↔ xs = ys := by
  rw [exactStamp,labelExact]

def findKey (r : Routes) (t : Table) (k : Nat) : Bool :=
  if k = 0 then t.emptyKey else
  let bin := t.bins (r.bucket k)
  bin.any (matchCell r k) ||
    ((t.external || decide (r.capacity ≤ bin.length)) && member t.spill k)

def put (r : Routes) (t : Table) (k : Nat) (external : Bool) : Table :=
  if k = 0 then {t with emptyKey := true}
  else if external = true ∧ (t.bins (r.bucket k)).length < r.capacity then {t with spill := k::t.spill, external := true}
  else if (t.bins (r.bucket k)).length < r.capacity then
    {t with bins := fun b =>
      if b = r.bucket k then cell r k :: t.bins b else t.bins b}
  else {t with spill := k::t.spill}

/-- Without this invariant a newly full bucket could reveal an older hidden spill. -/
def Safe (r : Routes) (t : Table) : Prop :=
  ∀ j ∈ t.spill, t.external = true ∨ r.capacity ≤ (t.bins (r.bucket j)).length

theorem blankSafe (r : Routes) : Safe r blank := by simp [Safe,blank]

theorem insertSafe (r : Routes) (t : Table) (k : Nat) (e : Bool)
    (h : Safe r t) : Safe r (put r t k e) := by
  unfold put
  split
  · exact h
  split
  · simp [Safe]
  split
  · intro j hj
    have hj' := h j hj
    simp only
    split
    · simp only [List.length_cons]
      exact Or.imp_right (fun q => Nat.le_succ_of_le q) hj'
    · exact hj'
  · intro j hj
    simp only [List.mem_cons] at hj
    rcases hj with eq|old
    · subst j
      right
      simp only
      omega
    · exact h j old

def plain (r : Routes) (t : Table) (j : Nat) : Bool :=
  if j = 0 then t.emptyKey else
    (t.bins (r.bucket j)).any (matchCell r j) || member t.spill j

theorem skipSpill (r : Routes) (t : Table) (j : Nat) (h : Safe r t) :
    findKey r t j = plain r t j := by
  by_cases hj : j ∈ t.spill
  · rcases h j hj with he|hc <;> simp_all [findKey,plain,member]
  · simp [findKey,plain,member,hj]

theorem insertPlain (r : Routes) (t : Table) (k j : Nat) (e : Bool) :
    plain r (put r t k e) j = if j = k then true else plain r t j := by
  unfold put
  split
  · rename_i eq
    subst k
    by_cases h : j = 0 <;> simp [plain,h]
  rename_i nz
  split
  · by_cases h : j = k
    · subst j
      simp [plain,nz,member]
    · simp [plain,member,h]
  split
  · by_cases h : j = k
    · subst j
      simp [plain,nz,exactStamp]
    · have miss : matchCell r j (cell r k) = false := by
        exact Bool.eq_false_iff.mpr (fun h' => h ((exactStamp _ _ _).mp h'))
      by_cases hb : r.bucket j = r.bucket k <;> simp [plain,h,hb,miss]
  · by_cases h : j = k
    · subst j
      simp [plain,nz,member]
    · simp [plain,member,h]

theorem insertExact (r : Routes) (t : Table) (k : Nat) (e : Bool) (h : Safe r t) :
    findKey r (put r t k e) = fun j => if j = k then true else findKey r t j := by
  funext j
  rw [skipSpill _ _ _ (insertSafe r t k e h),insertPlain,skipSpill _ _ _ h]

theorem emptyExact (r : Routes) :
    findKey r blank = member [] := by
  funext k
  simp [findKey,blank,member]

abbrev State := Nat × Table

def view (r : Routes) (t : State) : Cache := (t.1,findKey r t.2)

def advance (r : Routes) (external : Row → Bool) (p : Policy) (a : State)
    (x : Row) : Event × State :=
  let why := indexedReason (member p.recipients) p.single (view r a) x
  let next := if why = .accept then
      (a.1 - x.amount, put r a.2 x.ident (external x))
    else a
  (⟨x,why,next.1⟩,next)

theorem advanceSafe (r : Routes) (external : Row → Bool) (p : Policy) (a : State)
    (x : Row) (h : Safe r a.2) :
    Safe r (advance r external p a x).2.2 := by
  unfold advance
  simp only
  split
  · exact insertSafe r _ _ _ h
  · exact h

theorem holdPreserved (r : Routes) (external : Row → Bool) (p : Policy) (a : State)
    (x : Row) (h : (advance r external p a x).1.reason ≠ .accept) :
    (advance r external p a x).2 = a := by
  simp only [advance] at h
  simp [advance,h]

theorem stepRefines (r : Routes) (external : Row → Bool) (p : Policy) (a : State)
    (x : Row) (h : Safe r a.2) :
    ((advance r external p a x).1, view r (advance r external p a x).2) =
      fast p (view r a) x := by
  unfold advance fast offer
  simp only
  split <;> simp [view,insertExact r a.2 _ _ h]

theorem runRefines (r : Routes) (external : Row → Bool) (p : Policy) (a : State)
    (xs : List Row) (h : Safe r a.2) :
    ((run (advance r external p) a xs).1,view r (run (advance r external p) a xs).2) =
       run (fast p) (view r a) xs := by
  induction xs generalizing a with
  | nil => rfl
  | cons x xs ih =>
    simp only [run, ← stepRefines r external p a x h,
      ← ih _ (advanceSafe r external p a x h)]

theorem exactHistory (r : Routes) (external : Row → Bool) (p : Policy) (xs : List Row) :
    let out := run (advance r external p) (p.cap,blank) xs
    let expected := run (step p) (0,[]) xs
    (out.1,view r out.2) = (expected.1,cache p expected.2) := by
  have he : view r (p.cap,blank) = cache p (0,[]) := by simp [view,emptyExact,cache]
  simp only [runRefines r external p (p.cap,blank) xs (blankSafe r),he]
  exact fullHistory p xs (0,[]) (Nat.zero_le _)

end ExactIndex

namespace ExactIndex
open BudgetReview

def Bounded (r : Routes) (t : Table) := ∀ b, (t.bins b).length ≤ r.capacity

theorem insertBound (r : Routes) (t : Table) (k : Nat) (e : Bool)
    (h : Bounded r t) : Bounded r (put r t k e) := by
  intro b
  unfold put
  split
  · exact h b
  split
  · exact h b
  split
  · simp only
    split
    · rename_i hb
      subst b
      simp only [List.length_cons]
      omega
    · exact h b
  · exact h b

theorem runBound (r : Routes) (external : Row → Bool) (p : Policy)
    (xs : List Row) (a : State) (h : Bounded r a.2) :
    Bounded r (run (advance r external p) a xs).2.2 := by
  induction xs generalizing a with
  | nil => exact h
  | cons x xs ih =>
    simp only [run]
    apply ih
    unfold advance
    simp only
    split
    · exact insertBound _ _ _ _ h
    · exact h

theorem eightSlots (bucket stamp : Nat → Nat) (external : Row → Bool)
    (p : Policy) (xs : List Row) (b : Nat) :
    let r : Routes := ⟨bucket, stamp, 8⟩
    let out := run (advance r external p) (p.cap, blank) xs
    (out.2.2.bins b).length ≤ 8 := by
  exact runBound ⟨bucket,stamp,8⟩ external p xs (p.cap,blank)
    (by simp [Bounded,blank]) b

/-- Abstract the results of per-item JSON rendering. The separator must also
    span partitions with no events or with no accepted rows. -/
abbrev Bytes := List UInt8

def comma (prior : Bool) : Bytes := if prior then [44] else []

def body {α : Type} (render : α → Bytes) : Bool → List α → Bytes
  | _, [] => []
  | prior, a::tail => comma prior ++ render a ++ body render true tail

def chunks {α : Type} (render : α → Bytes) : Bool → List (List α) → Bytes
  | _, [] => []
  | prior, xs::tail =>
      body render prior xs ++ chunks render (prior || !xs.isEmpty) tail

theorem bodyAppend {α : Type} (render : α → Bytes) (prior : Bool) (xs ys : List α) :
    body render prior (xs ++ ys) =
      body render prior xs ++ body render (prior || !xs.isEmpty) ys := by
  induction xs generalizing prior with
  | nil => simp [body]
  | cons x xs ih => simp only [List.cons_append,body,ih,List.append_assoc]; simp

theorem chunkBytes {α : Type} (render : α → Bytes) (prior : Bool) (blocks : List (List α)) :
    chunks render prior blocks = body render prior blocks.flatten := by
  induction blocks generalizing prior with
  | nil => rfl
  | cons xs rest ih => simp only [chunks,ih,List.flatten_cons,bodyAppend]

def accepted (e : Event) := decide (e.reason = Reason.accept)

theorem flattenAccepted (xs : List (List Event)) :
    (xs.map (List.filter accepted)).flatten = xs.flatten.filter accepted := by
  induction xs with
  | nil => rfl
  | cons head rest ih => simp only [List.map_cons,List.flatten_cons,List.filter_append,ih]

structure Formatter where
  header : Bytes
  result : Event → Bytes
  middle : Bytes
  reserved : Row → Bytes
  trailer : Bytes

def serial (f : Formatter) (es : List Event) : Bytes :=
  f.header ++ body f.result false es ++ f.middle ++
  body (fun e => f.reserved e.row) false (es.filter accepted) ++ f.trailer

def staged (f : Formatter) (es : List (List Event)) : Bytes :=
  f.header ++ chunks f.result false es ++ f.middle ++
  chunks (fun e => f.reserved e.row) false (es.map (List.filter accepted)) ++ f.trailer

theorem orderedBytes (f : Formatter) (es : List (List Event)) :
    staged f es = serial f es.flatten := by
  simp only [staged,serial,chunkBytes,flattenAccepted]

theorem publishedHistory (r : Routes) (external : Row → Bool) (p : Policy)
    (xs : List Row) (f : Formatter) (blocks : List (List Event))
    (order : blocks.flatten = (run (advance r external p) (p.cap,blank) xs).1) :
    staged f blocks = serial f (run (step p) (0,[]) xs).1 := by
  have history := congrArg Prod.fst (exactHistory r external p xs)
  rw [orderedBytes,order]
  exact congrArg (serial f) history

end ExactIndex
#print axioms ExactIndex.labelExact
#print axioms ExactIndex.exactStamp
#print axioms ExactIndex.matchesBytes
#print axioms ExactIndex.blankSafe
#print axioms ExactIndex.insertSafe
#print axioms ExactIndex.skipSpill
#print axioms ExactIndex.insertPlain
#print axioms ExactIndex.insertExact
#print axioms ExactIndex.emptyExact
#print axioms ExactIndex.advanceSafe
#print axioms ExactIndex.holdPreserved
#print axioms ExactIndex.stepRefines
#print axioms ExactIndex.runRefines
#print axioms ExactIndex.exactHistory
#print axioms ExactIndex.insertBound
#print axioms ExactIndex.runBound
#print axioms ExactIndex.eightSlots
#print axioms ExactIndex.bodyAppend
#print axioms ExactIndex.chunkBytes
#print axioms ExactIndex.flattenAccepted
#print axioms ExactIndex.orderedBytes
#print axioms ExactIndex.publishedHistory
