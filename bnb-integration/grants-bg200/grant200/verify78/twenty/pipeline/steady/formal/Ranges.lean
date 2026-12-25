import Hybrid

/- Half-open byte offsets into one immutable JSON source.
   The newest interval is kept at the head to model constant-time extension. -/
namespace Ranges
open BudgetReview ExactIndex

structure Span where
  lo : Nat
  hi : Nat

structure State where
  rev : List Span
  adjacent : Bool

def initial : State := ⟨[],false⟩

def next (lo hi : Nat) : Bool → State → State
  | false, s => ⟨s.rev,false⟩
  | true, ⟨z::zs,true⟩ => ⟨⟨z.lo,hi⟩::zs,true⟩
  | true, s => ⟨⟨lo,hi⟩::s.rev,true⟩

def scan {α : Type} (render : α → Bytes) (keep : α → Bool) :
    Nat → Bool → State → List α → State
  | _,_,s,[] => s
  | pos,prior,s,x::xs =>
      let start := pos + (comma prior).length
      let stop := start + (render x).length
      scan render keep stop true (next start stop (keep x) s) xs

def readSpan (src : Bytes) (z : Span) := (src.take z.hi).drop z.lo

def replay (src : Bytes) : List Span → Bytes
  | [] => []
  | z::zs => replay src zs ++ comma (!zs.isEmpty) ++ readSpan src z

theorem replayOrder (src : Bytes) (zs : List Span) :
    replay src zs = body (readSpan src) false zs.reverse := by
  induction zs with
  | nil => rfl
  | cons z zs ih =>
    simp [replay,ih,List.reverse_cons,bodyAppend,body,List.append_assoc]

def Bounds (pos : Nat) (zs : List Span) : Prop :=
  ∀ z ∈ zs, z.lo ≤ z.hi ∧ z.hi ≤ pos

structure Good (pos : Nat) (seen : Bool) (s : State) : Prop where
  bounded : Bounds pos s.rev
  adjoining : s.adjacent = true → seen = true ∧ ∃ a zs, s.rev = a::zs ∧ a.hi = pos

theorem initGood (pos : Nat) : Good pos false initial := by
  constructor <;> simp [initial,Bounds]

theorem longer (a b : Nat) (zs : List Span) (h : Bounds a zs) (hab : a ≤ b) :
    Bounds b zs := by
  intro z hz
  exact ⟨(h z hz).1,Nat.le_trans (h z hz).2 hab⟩

theorem nextGood (pos lo hi : Nat) (seen takeRow : Bool) (s : State)
    (g : Good pos seen s) (h : pos ≤ lo) (h' : lo ≤ hi) :
    Good hi true (next lo hi takeRow s) := by
  have b := longer pos hi s.rev g.bounded (Nat.le_trans h h')
  cases takeRow with
  | false => exact ⟨b, by simp [next]⟩
  | true =>
    rcases s with ⟨zs,ad⟩
    cases ad with
    | false =>
      constructor
      · intro z hz
        simp [next] at hz
        rcases hz with rfl|old
        · exact ⟨h',Nat.le_refl _⟩
        · exact b z old
      · simp [next]
    | true =>
      obtain ⟨_,a,t,rfl',endAt⟩ := g.adjoining rfl
      change zs = a::t at rfl'
      subst zs
      constructor
      · intro z hz
        simp [next] at hz
        rcases hz with rfl|old
        · have ha := b a (by simp)
          exact ⟨Nat.le_trans ha.1 ha.2,Nat.le_refl _⟩
        · exact b z (by simp [old])
      · simp [next]

theorem exactSingle (pre row tail : Bytes) :
    readSpan (pre ++ row ++ tail) ⟨pre.length,(pre++row).length⟩ = row := by
  simp only [readSpan,List.take_left,List.drop_left]

theorem exactExtension (pre row tail : Bytes) (z : Span)
    (stop : z.hi = pre.length) (lower : z.lo ≤ z.hi) :
    readSpan (pre ++ row ++ tail) ⟨z.lo,(pre++row).length⟩ =
      readSpan (pre ++ row ++ tail) z ++ row := by
  rw [stop] at lower
  simp only [readSpan,List.take_left,stop]
  rw [List.drop_append_of_le_length lower]
  simp only [List.append_assoc,List.take_left]

theorem replayNext (pre row tail : Bytes) (seen takeRow : Bool) (s : State)
    (g : Good pre.length seen s) :
    let src := pre ++ comma seen ++ row ++ tail
    let ns := next (pre ++ comma seen).length (pre ++ comma seen ++ row).length takeRow s
    replay src ns.rev =
      replay src s.rev ++ (if takeRow then comma (!s.rev.isEmpty) ++ row else []) := by
  cases takeRow with
  | false => simp [next]
  | true =>
    rcases s with ⟨zs,ad⟩
    cases ad with
    | false =>
      simp only [next,replay,exactSingle,ite_true]
      simp only [List.append_assoc]
    | true =>
      obtain ⟨rfl,a,t,shape,last⟩ := g.adjoining rfl
      change zs = a::t at shape
      subst zs
      have lower := (g.bounded a (by simp)).1
      have eq := exactExtension pre (comma true ++ row) tail a last lower
      rw [← List.append_assoc pre (comma true) row] at eq
      simp only [next,replay,eq,ite_true,List.isEmpty_cons,Bool.not_false]
      simp only [List.append_assoc]

theorem later (s : State) (lo hi : Nat) (ok : Bool) :
    (!(next lo hi ok s).rev.isEmpty) = (!s.rev.isEmpty || ok) := by
  rcases s with ⟨zs,a⟩
  cases ok <;> cases a <;> cases zs <;> simp [next]

theorem replayScan {α : Type} (render : α → Bytes) (keep : α → Bool)
    (pre tail : Bytes) (prior : Bool) (s : State) (xs : List α)
    (g : Good pre.length prior s) :
    let src := pre ++ body render prior xs ++ tail
    replay src (scan render keep pre.length prior s xs).rev =
     replay src s.rev ++ body render (!s.rev.isEmpty) (xs.filter keep) := by
  induction xs generalizing pre prior s with
  | nil => simp [scan,body]
  | cons a xs ih =>
    let front := pre ++ comma prior
    let upto := front ++ render a
    let ns := next front.length upto.length (keep a) s
    have g' : Good upto.length true ns :=
      nextGood _ _ _ _ _ _ g (by simp [front]) (by simp [upto])
    have eq := ih upto true ns g'
    have srcEq : pre ++ body render prior (a::xs) ++ tail =
        upto ++ body render true xs ++ tail := by
      simp only [upto,front,body,List.append_assoc]
    have scanEq : scan render keep pre.length prior s (a::xs) =
        scan render keep upto.length true ns xs := by
      simp only [scan,upto,front,ns,List.length_append]
    have step := replayNext pre (render a) (body render true xs ++ tail) prior (keep a) s g
    have commaStep := later s front.length upto.length (keep a)
    simp only [← List.append_assoc] at step
    simp only [srcEq,scanEq,eq]
    rw [show replay (upto ++ body render true xs ++ tail) ns.rev = _ from step]
    rw [show (!ns.rev.isEmpty) = _ from commaStep]
    cases ok : keep a <;> simp [List.filter,ok,body,upto,front,List.append_assoc]

theorem filtered {α : Type} (render : α → Bytes) (keep : α → Bool)
    (pre tail : Bytes) (xs : List α) :
    replay (pre ++ body render false xs ++ tail)
      (scan render keep pre.length false initial xs).rev =
      body render false (xs.filter keep) := by
  simpa only [initial,replay,List.isEmpty_nil,Bool.not_true,List.nil_append] using
    replayScan render keep pre tail false initial xs (initGood pre.length)

theorem finalGood {α : Type} (render : α → Bytes) (keep : α → Bool)
    (pos : Nat) (prior : Bool) (s : State) (xs : List α)
    (g : Good pos prior s) :
    Good (pos + (body render prior xs).length) (prior || !xs.isEmpty)
      (scan render keep pos prior s xs) := by
  induction xs generalizing pos prior s with
  | nil => simpa [body,scan]
  | cons a xs ih =>
    have h := nextGood pos (pos+(comma prior).length)
      (pos+(comma prior).length+(render a).length) prior (keep a) s g
      (by omega) (by omega)
    simpa [body,scan,Nat.add_assoc] using ih _ _ _ h

theorem fitsWord {α : Type} (render : α → Bytes) (keep : α → Bool)
    (pre tail : Bytes) (xs : List α)
    (size : (pre ++ body render false xs ++ tail).length ≤ 512*1024*1024) :
    ∀ z ∈ (scan render keep pre.length false initial xs).rev,
      z.lo ≤ z.hi ∧ z.hi ≤ (pre ++ body render false xs ++ tail).length ∧
      z.lo < 2^32 ∧ z.hi < 2^32 := by
  intro z hz
  have hz' := (finalGood render keep _ _ _ xs (initGood pre.length)).bounded z hz
  simp only [List.length_append] at size ⊢
  omega

def cost (s : State) : Nat := 2 * s.rev.length - s.adjacent.toNat

theorem nextCost (lo hi : Nat) (ok : Bool) (s : State)
    (prior : Bool) (pos : Nat) (g : Good pos prior s) :
    cost (next lo hi ok s) ≤ cost s + 1 := by
  rcases s with ⟨zs,ad⟩
  cases ad with
  | false => cases ok <;> simp [cost,next,Bool.toNat] <;> omega
  | true =>
    obtain ⟨_,a,t,shape,_⟩ := g.adjoining rfl
    change zs = a::t at shape
    subst zs
    cases ok <;> simp [cost,next,Bool.toNat] <;> omega

theorem finalCost {α : Type} (render : α → Bytes) (keep : α → Bool)
    (pos : Nat) (prior : Bool) (s : State) (xs : List α)
    (g : Good pos prior s) :
    cost (scan render keep pos prior s xs) ≤ cost s + xs.length := by
  induction xs generalizing pos prior s with
  | nil => simp [scan]
  | cons a xs ih =>
    have h := nextGood pos (pos+(comma prior).length)
      (pos+(comma prior).length+(render a).length) prior (keep a) s g
      (by omega) (by omega)
    have h₁ := ih _ _ _ h
    have h₂ := nextCost (pos+(comma prior).length)
      (pos+(comma prior).length+(render a).length) (keep a) s _ _ g
    simp only [scan,List.length_cons]
    omega

theorem wordBudget {α : Type} (render : α → Bytes) (keep : α → Bool)
    (pos : Nat) (xs : List α) :
    let n := (scan render keep pos false initial xs).rev.length
    n ≤ (xs.length+1)/2 ∧ 8*n ≤ 4*(xs.length+1) := by
  have h := finalCost render keep pos false initial xs (initGood pos)
  have b : (scan render keep pos false initial xs).adjacent.toNat ≤ 1 := by
    cases (scan render keep pos false initial xs).adjacent <;> decide
  simp only [cost] at h
  have e : 2 * initial.rev.length - initial.adjacent.toNat = 0 := by decide
  rw [e] at h
  omega

def offsetsOutput (pre src : Bytes) (f : Formatter) (blocks : List (List Event)) :=
  let spans := scan (fun e : Event => f.reserved e.row) accepted pre.length
                     false initial blocks.flatten
  f.header ++ chunks f.result false blocks ++ f.middle ++ replay src spans.rev ++ f.trailer

theorem allRows (f : Formatter) (p : Policy) (a : Ledger) (xs : List Row)
    (prior : Bool) :
    body (fun e : Event => f.reserved e.row) prior (run (step p) a xs).1 =
      body f.reserved prior xs := by
  induction xs generalizing a prior with
  | nil => rfl
  | cons x xs ih =>
    simp only [run,body]
    rw [ih]
    rfl

theorem completeBytes (c : Hybrid.Classifier) (hc : Hybrid.Unique c) (r : Routes)
    (external : Row → Bool) (p : Policy) (xs : List Row) (f : Formatter)
    (blocks : List (List Event)) (pre tail : Bytes)
    (order : blocks.flatten = (run (Hybrid.advance c r external p) (p.cap,Hybrid.empty) xs).1) :
    offsetsOutput pre (pre ++ body f.reserved false xs ++ tail) f blocks =
      serial f (run (step p) (0,[]) xs).1 := by
  have history := congrArg Prod.fst (Hybrid.fullHistory c hc r external p xs)
  change (run (Hybrid.advance c r external p) (p.cap,Hybrid.empty) xs).1 =
    (run (step p) (0,[]) xs).1 at history
  unfold offsetsOutput
  simp only [chunkBytes,order,history]
  rw [← allRows f p (0,[]) xs false,filtered]
  rfl

abbrev Pair32 := UInt32 × UInt32
def encode (z : Span) : Pair32 := (z.lo.toUInt32,z.hi.toUInt32)
def decode (z : Pair32) : Span := ⟨z.1.toNat,z.2.toNat⟩

theorem packExact (z : Span) (low : z.lo < 2^32) (high : z.hi < 2^32) :
    decode (encode z) = z := by
  have lo : z.lo.toUInt32.toNat = z.lo := by
    exact Nat.mod_eq_of_lt low
  have hi : z.hi.toUInt32.toNat = z.hi := by
    exact Nat.mod_eq_of_lt high
  simp [encode,decode,lo,hi]

theorem packAll (zs : List Span) (bounds : ∀ z ∈ zs, z.lo < 2^32 ∧ z.hi < 2^32) :
    (zs.map encode).map decode = zs := by
  induction zs with
  | nil => rfl
  | cons z zs ih =>
    have b := bounds z (by simp)
    rw [List.map_cons,List.map_cons,packExact z b.1 b.2,ih]
    intro y hy
    exact bounds y (by simp [hy])

def packedOutput (pre src : Bytes) (f : Formatter) (blocks : List (List Event)) :=
  let plan := scan (fun e : Event => f.reserved e.row) accepted pre.length
                    false initial blocks.flatten
  let records := plan.rev.map encode
  f.header ++ chunks f.result false blocks ++ f.middle ++
    replay src (records.map decode) ++ f.trailer

theorem packedBytes (c : Hybrid.Classifier) (hc : Hybrid.Unique c) (r : Routes)
    (external : Row → Bool) (p : Policy) (xs : List Row) (f : Formatter)
    (blocks : List (List Event)) (pre tail : Bytes)
    (order : blocks.flatten = (run (Hybrid.advance c r external p) (p.cap,Hybrid.empty) xs).1)
    (size : (pre ++ body f.reserved false xs ++ tail).length ≤ 512*1024*1024) :
    packedOutput pre (pre ++ body f.reserved false xs ++ tail) f blocks =
      serial f (run (step p) (0,[]) xs).1 := by
  have history := congrArg Prod.fst (Hybrid.fullHistory c hc r external p xs)
  change (run (Hybrid.advance c r external p) (p.cap,Hybrid.empty) xs).1 =
    (run (step p) (0,[]) xs).1 at history
  have wire : body (fun e : Event => f.reserved e.row) false blocks.flatten =
      body f.reserved false xs := by rw [order,history,allRows]
  rw [← wire] at size
  have bounds := fitsWord _ accepted pre tail blocks.flatten size
  rw [← completeBytes c hc r external p xs f blocks pre tail order]
  unfold packedOutput offsetsOutput
  simp only
  rw [packAll]
  intro z hz
  exact (bounds z hz).2.2

end Ranges
#print axioms Ranges.replayOrder
#print axioms Ranges.initGood
#print axioms Ranges.longer
#print axioms Ranges.nextGood
#print axioms Ranges.exactSingle
#print axioms Ranges.exactExtension
#print axioms Ranges.replayNext
#print axioms Ranges.later
#print axioms Ranges.replayScan
#print axioms Ranges.filtered
#print axioms Ranges.finalGood
#print axioms Ranges.fitsWord
#print axioms Ranges.nextCost
#print axioms Ranges.finalCost
#print axioms Ranges.wordBudget
#print axioms Ranges.allRows
#print axioms Ranges.completeBytes
#print axioms Ranges.packExact
#print axioms Ranges.packAll
#print axioms Ranges.packedBytes
