import Bitmap

namespace Shapes

open SuffixIndex (Canon decimal decimalUnique)
abbrev Bytes := List Nat

structure Shape where
  head : Bytes
  zeros : Nat
  tail : Bytes
deriving DecidableEq

/-- The reversed significant digits are empty for an all-zero run.
    The zero count then covers the entire decimal substring. -/
structure Key where
  shape : Shape
  ds : List Nat
  format : (ds = [] ∧ 0 < shape.zeros) ∨ (Canon ds ∧ 0 < decimal ds)
  bound : decimal ds < 2^22

def spell (k : Key) : Bytes :=
  k.shape.head ++ List.replicate k.shape.zeros 48 ++
  k.ds.reverse.map (fun d => 48+d) ++ k.shape.tail

theorem zeroRun (k : Key) (e : decimal k.ds = 0) :
    0 < k.shape.zeros ∧ spell k = k.shape.head ++ List.replicate k.shape.zeros 48 ++ k.shape.tail := by
  rcases k.format with ⟨h,z⟩|⟨_,p⟩
  · exact ⟨z, by simp [spell,h]⟩
  · omega

theorem reassemble (x y : Key) (hs : x.shape = y.shape) (hn : decimal x.ds = decimal y.ds) :
    spell x = spell y := by
  have h : x.ds = y.ds := by
    rcases x.format with ⟨ex,_⟩|⟨cx,px⟩ <;> rcases y.format with ⟨ey,_⟩|⟨cy,py⟩
    · exact ex.trans ey.symm
    · rw [ex,decimal] at hn; omega
    · rw [ey,decimal] at hn; omega
    · exact decimalUnique _ _ cx cy hn
  simp only [spell,hs,h]

theorem accumulator (n d : Nat) (hn : n < 2^22) (hd : d < 10) :
    n*10+d < 2^32 := by omega

abbrev Layout := List Shape
def reserve (l : Layout) (s : Shape) : Layout :=
  if s ∈ l ∨ 8 ≤ l.length then l else l ++ [s]

theorem appendOnly (l : Layout) (s : Shape) : l <+: reserve l s := by
  unfold reserve
  split
  · exact List.prefix_refl _
  · exact List.prefix_append _ _

theorem capacity (l : Layout) (s : Shape) (hl : l.length ≤ 8) :
    (reserve l s).length ≤ 8 := by
  unfold reserve
  split
  · exact hl
  · simp; omega

theorem distinct (l : Layout) (s : Shape) (hl : l.Nodup) :
    (reserve l s).Nodup := by
  unfold reserve
  split
  · exact hl
  next h =>
    refine List.nodup_append.mpr ⟨hl,by simp,?_⟩
    intro x hx y hy eq
    have e : y = s := by simpa using hy
    apply h
    left
    rwa [← e, ← eq]

theorem newSlot (l : Layout) (s : Shape) (free : l.length < 8) (fresh : s ∉ l) :
    (reserve l s).idxOf s = l.length ∧ s ∈ reserve l s := by
  simp [reserve,fresh,Nat.not_le.mpr free,List.idxOf_append]

theorem slotUnique (l : Layout) (x y : Shape) (hx : x ∈ l) (hy : y ∈ l)
    (he : l.idxOf x = l.idxOf y) : x = y := by
  induction l with
  | nil => simp at hx
  | cons s ss ih =>
    by_cases ex : s = x
    · by_cases ey : s = y
      · exact ex.symm.trans ey
      · simp [List.idxOf_cons,ex, show (x == y) = false from beq_eq_false_iff_ne.mpr (ex ▸ ey)] at he
    · by_cases ey : s = y
      · simp [List.idxOf_cons,ey, show (y == x) = false from beq_eq_false_iff_ne.mpr (ey ▸ ex)] at he
      · apply ih
        · simpa [Ne.symm ex] using hx
        · simpa [Ne.symm ey] using hy
        · simpa [List.idxOf_cons,beq_eq_false_iff_ne.mpr ex,beq_eq_false_iff_ne.mpr ey] using he

/-- A fast address is (byte, bit); a spill address retains all bytes. -/
inductive Address where
 | fast (n j : Nat)
 | spill (b : Bytes)
deriving DecidableEq

def locate (l : Layout) (k : Key) : Address :=
  if k.shape ∈ l then .fast (decimal k.ds) (l.idxOf k.shape) else .spill (spell k)

theorem overflow (l : Layout) (k : Key) (full : 8 ≤ l.length) (fresh : k.shape ∉ l) :
    reserve l k.shape = l ∧ locate (reserve l k.shape) k = .spill (spell k) := by
  simp [reserve,full,locate,fresh]

theorem locationStable (l l' : Layout) (k : Key) (ext : reserve l k.shape <+: l')
    (cap : l'.length ≤ 8) : locate l' k = locate (reserve l k.shape) k := by
  obtain ⟨t,rfl⟩ := ext
  by_cases h : k.shape ∈ reserve l k.shape
  · simp [locate,List.idxOf_append,h]
  · have full : 8 ≤ l.length := by
      by_cases hf : 8 ≤ l.length
      · exact hf
      by_cases hm : k.shape ∈ l
      · simp [reserve,hm] at h
      · simp [reserve,hf,hm] at h
    have ht : t = [] := by
      have hl := (appendOnly l k.shape).length_le
      simp only [List.length_append] at cap
      exact List.length_eq_zero_iff.mp (by omega)
    simp [ht]

theorem addressBound (l : Layout) (k : Key) (n j : Nat) (cap : l.length ≤ 8)
    (e : locate l k = .fast n j) : n < 2^22 ∧ j < 8 := by
  unfold locate at e
  split at e
  next h =>
    injection e with en ej
    exact ⟨en ▸ k.bound,ej ▸ Nat.lt_of_lt_of_le (List.idxOf_lt_length_of_mem h) cap⟩
  next => contradiction

theorem noAlias (l : Layout) (x y : Key) (e : locate l x = locate l y) :
    spell x = spell y := by
  unfold locate at e
  split at e <;> split at e
  next hx hy =>
    injection e with en ej
    exact reassemble x y (slotUnique _ _ _ hx hy ej) en
  next => contradiction
  next => contradiction
  next => exact Address.spill.inj e

theorem byteInsert (old j i : Nat) (ho : old < 2^8) (hj : j < 8) :
    old ||| (1 <<< j) < 2^8 ∧
    ((old ||| (1 <<< j)) &&& (1 <<< i) ≠ 0 ↔ old &&& (1 <<< i) ≠ 0 ∨ j = i) := by
  refine ⟨?_,?_⟩
  · rw [Nat.shiftLeft_eq,Nat.one_mul]
    exact Nat.or_lt_two_pow ho (Nat.pow_lt_pow_right (by decide) hj)
  · rw [SuffixIndex.maskTest,SuffixIndex.maskTest,Nat.shiftLeft_eq,Nat.one_mul]
    simp [Nat.testBit_two_pow]

/-- The caller fixes a deterministic parser for one immutable input batch.
    Unsupported spellings or an unavailable fast table may return none. -/
structure Parser where
  read : Bytes → Option Key
  faithful : ∀ b k, read b = some k → spell k = b

def register (p : Parser) (l : Layout) (b : Bytes) : Layout :=
  match p.read b with
  | some k => reserve l k.shape
  | none => l

def address (p : Parser) (l : Layout) (b : Bytes) : Address :=
  match p.read b with
  | some k => locate l k
  | none => .spill b

theorem addressExact (p : Parser) (l : Layout) (b c : Bytes) :
    address p l b = address p l c ↔ b = c := by
  refine ⟨?_,fun h => by rw [h]⟩
  unfold address
  cases hb : p.read b <;> cases hc : p.read c <;> simp only
  · exact Address.spill.inj
  · rename_i k
    unfold locate
    split
    · intro e; contradiction
    · intro e; exact (Address.spill.inj e).trans (p.faithful _ _ hc)
  · rename_i k
    unfold locate
    split
    · intro e; contradiction
    · intro e; exact (p.faithful _ _ hb).symm.trans (Address.spill.inj e)
  · intro e
    exact (p.faithful _ _ hb).symm.trans ((noAlias _ _ _ e).trans (p.faithful _ _ hc))

theorem registerValid (p : Parser) (l : Layout) (b : Bytes)
    (hl : l.length ≤ 8 ∧ l.Nodup) :
    l <+: register p l b ∧ (register p l b).length ≤ 8 ∧ (register p l b).Nodup := by
  unfold register
  cases p.read b with
  | none => exact ⟨List.prefix_refl _,hl⟩
  | some k => exact ⟨appendOnly _ _,capacity _ _ hl.1,distinct _ _ hl.2⟩

theorem addressStable (p : Parser) (l l' : Layout) (b : Bytes) (ext : register p l b <+: l')
    (cap : l'.length ≤ 8) : address p l' b = address p (register p l b) b := by
  unfold address register
  unfold register at ext
  cases h : p.read b with
  | none => rfl
  | some k =>
    rw [h] at ext
    exact locationStable l l' k ext cap

/-- Newest event first. The Bool is true only when the caller commits the ID.
    A lookup always registers an eligible template, including a held request. -/
abbrev Event := Bytes × Bool

def layout (p : Parser) : List Event → Layout
  | [] => []
  | (b,_) :: xs => register p (layout p xs) b

def accepted : List Event → List Bytes
  | [] => []
  | (b,ok) :: xs => if ok then b :: accepted xs else accepted xs

def occupied (p : Parser) : List Event → List Address
  | [] => []
  | (b,ok) :: xs =>
    if ok then address p (register p (layout p xs) b) b :: occupied p xs else occupied p xs

theorem layoutValid (p : Parser) (xs : List Event) : (layout p xs).length ≤ 8 ∧ (layout p xs).Nodup := by
  induction xs with
  | nil => simp [layout]
  | cons x xs ih => exact (registerValid p _ x.1 ih).2

theorem retained (p : Parser) (xs : List Event) (future : Layout)
    (ext : layout p xs <+: future) (cap : future.length ≤ 8) :
    occupied p xs = (accepted xs).map (address p future) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    obtain ⟨b,ok⟩ := x
    have early := (registerValid p _ b (layoutValid p xs)).1.trans ext
    have eq := addressStable p (layout p xs) future b ext cap
    cases ok
    · exact ih early
    · simp [occupied,accepted,ih early,eq]

theorem exactHistory (p : Parser) (xs : List Event) (query : Bytes) :
    address p (register p (layout p xs) query) query ∈ occupied p xs ↔ query ∈ accepted xs := by
  have h := registerValid p _ query (layoutValid p xs)
  rw [retained _ _ _ h.1 h.2.1]
  simp [addressExact]
#print axioms zeroRun
#print axioms reassemble
#print axioms accumulator
#print axioms appendOnly
#print axioms capacity
#print axioms distinct
#print axioms newSlot
#print axioms slotUnique
#print axioms overflow
#print axioms locationStable
#print axioms addressBound
#print axioms noAlias
#print axioms byteInsert
#print axioms addressExact
#print axioms registerValid
#print axioms addressStable
#print axioms layoutValid
#print axioms retained
#print axioms exactHistory
end Shapes
