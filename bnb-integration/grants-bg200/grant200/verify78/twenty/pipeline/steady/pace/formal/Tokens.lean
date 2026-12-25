import Std
namespace Tokens

abbrev Wire := List UInt8
structure Token (α : Type) where
  bytes : Wire
  value : α
variable {α : Type}

structure Policy (α : Type) where
  parse : Wire → Option (Token α)
  lookup : Wire → Option Nat
  write : Wire → Token α → Option Nat
  sufficient : ∀ w t i, parse w = some t → write w t = some i →
    ∀ tail, parse (t.bytes ++ tail) = some t

abbrev Cache (α : Type) := Nat → Option (Token α)
def sound (p : Policy α) (c : Cache α) : Prop :=
  ∀ i t, c i = some t → ∀ tail, p.parse (t.bytes ++ tail) = some t

def hit (w : Wire) (t : Token α) :=
  if t.bytes ≠ [] ∧ t.bytes <+: w then some t else none

theorem emptyMiss (w : Wire) (t : Token α) (e : t.bytes = []) : hit w t = none := by
  simp [hit,e]

theorem changedMiss (w : Wire) (t : Token α) (e : ¬t.bytes <+: w) : hit w t = none := by
  simp [hit,e]

theorem exactHit (t : Token α) (tail : Wire) (e : t.bytes ≠ []) :
    hit (t.bytes ++ tail) t = some t := by
  simp [hit,e,List.prefix_append]

def probe (p : Policy α) (c : Cache α) (w : Wire) :=
  (p.lookup w).bind fun i => (c i).bind (hit w)

theorem hitSound (p : Policy α) (c : Cache α) (w : Wire) (t : Token α)
    (s : sound p c) (e : probe p c w = some t) : p.parse w = some t := by
  unfold probe at e
  cases h : p.lookup w with
  | none => simp [h] at e
  | some i =>
    cases k : c i with
    | none => simp [h,k] at e
    | some a =>
      simp only [h,k,Option.bind_some,hit] at e
      split at e
      next ha =>
        obtain ⟨tail,rfl⟩ := ha.2
        rw [s i a k tail,e]
      next => contradiction

def replace (c : Cache α) (i : Nat) (t : Token α) : Cache α :=
  fun j => if j = i then some t else c j

theorem overwrite (p : Policy α) (c : Cache α) (i : Nat) (t : Token α) (w : Wire)
    (s : sound p c) (ok : p.parse w = some t) (save : p.write w t = some i) :
    sound p (replace c i t) := by
  intro j a h
  unfold replace at h
  split at h
  · cases h; exact p.sufficient w t i ok save
  · exact s j a h

def step (p : Policy α) (c : Cache α) (w : Wire) : Option (Token α) × Cache α :=
  match probe p c w with
  | some t => (some t,c)
  | none =>
    match p.parse w with
    | none => (none,c)
    | some t =>
      match p.write w t with
      | none => (some t,c)
      | some i => (some t,replace c i t)

theorem stepExact (p : Policy α) (c : Cache α) (w : Wire) (s : sound p c) :
    (step p c w).1 = p.parse w ∧ sound p (step p c w).2 := by
  unfold step
  cases e : probe p c w with
  | some t => exact ⟨(hitSound p c w t s e).symm,s⟩
  | none =>
    cases ok : p.parse w with
    | none => exact ⟨rfl,s⟩
    | some t =>
      simp only
      cases save : p.write w t with
      | none => exact ⟨rfl,s⟩
      | some i => exact ⟨rfl,overwrite p c i t w s ok save⟩

def residual (w : Wire) (t : Token α) := w.drop t.bytes.length

theorem cursorExact (p : Policy α) (c : Cache α) (w : Wire) (s : sound p c) :
    (step p c w).1.map (residual w) = (p.parse w).map (residual w) := by
  rw [(stepExact p c w s).1]

def run (p : Policy α) (c : Cache α) : List Wire → List (Option (Token α))
  | [] => []
  | w :: ws => (step p c w).1 :: run p (step p c w).2 ws

theorem sequenceExact (p : Policy α) (c : Cache α) (ws : List Wire) (s : sound p c) :
    run p c ws = ws.map p.parse := by
  induction ws generalizing c with
  | nil => rfl
  | cons w ws ih =>
    have e := stepExact p c w s
    simp only [run,List.map_cons,e.1,ih _ e.2]

theorem fresh (p : Policy α) (ws : List Wire) :
    run p (fun _ => none) ws = ws.map p.parse := by
  apply sequenceExact
  intro i t h
  contradiction

#print axioms emptyMiss
#print axioms changedMiss
#print axioms exactHit
#print axioms hitSound
#print axioms overwrite
#print axioms stepExact
#print axioms cursorExact
#print axioms sequenceExact
#print axioms fresh
end Tokens
