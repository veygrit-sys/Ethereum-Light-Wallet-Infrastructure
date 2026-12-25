import Std

/- Abstract exact labels. A route lists individual slots, allowing repeated
   positions when a very short table wraps around. No collision assumptions. -/
namespace BoundedIndex

abbrev Route := Nat → List Nat
abbrev Slots := Nat → Option Nat

def four (first : Nat → Nat) (buckets : Nat) : Route := fun k =>
  (List.range 32).map (fun i => 8 * ((first k + i / 8) % buckets) + i % 8)

theorem bound (first : Nat → Nat) (buckets k : Nat) :
    (four first buckets k).length = 32 := by simp [four]

inductive Result where
  | found
  | full
  | hole (index : Nat)
  deriving DecidableEq

def probe (t : Slots) (k : Nat) : List Nat → Result
  | [] => .full
  | i::is => match t i with
    | none => .hole i
    | some v => if k = v then .found else probe t k is

def fill (t : Slots) (i k : Nat) : Slots := fun j => if j = i then some k else t j

theorem probeSound (t : Slots) (k : Nat) (xs : List Nat) (h : probe t k xs = .found) :
    ∃ i, t i = some k := by
  induction xs with
  | nil => simp [probe] at h
  | cons i is ih =>
    cases ht : t i with
    | none => simp [probe,ht] at h
    | some v =>
      by_cases he : k = v
      · exact ⟨i,by rw [he,ht]⟩
      · exact ih (by simpa [probe,ht,he] using h)

theorem firstFree (t : Slots) (k i : Nat) (xs : List Nat)
    (h : probe t k xs = .hole i) :
    t i = none ∧ probe (fill t i k) k xs = .found := by
  induction xs with
  | nil => simp [probe] at h
  | cons j js ih =>
    cases ht : t j with
    | none =>
      simp [probe,ht] at h
      subst j
      simp [ht,probe,fill]
    | some v =>
      by_cases he : k = v
      · simp [probe,ht,he] at h
      · obtain ⟨empty,hit⟩ := ih (by simpa [probe,ht,he] using h)
        have neq : j ≠ i := by intro hj; subst j; simp [ht] at empty
        have keep : fill t i k j = some v := by simp [fill,neq,ht]
        exact ⟨empty,by simp [probe,keep,he,hit]⟩

theorem preserved (t : Slots) (k i x : Nat) (xs : List Nat) (empty : t i = none)
    (r : Result) (hr : r = .found ∨ r = .full) (h : probe t x xs = r) :
    probe (fill t i k) x xs = r := by
  induction xs with
  | nil => exact h
  | cons j js ih =>
    cases ht : t j with
    | none => rcases hr with hr|hr <;> simp [probe,ht,hr] at h
    | some v =>
      have neq : j ≠ i := by intro hj; subst j; simp [ht] at empty
      have keep : fill t i k j = some v := by simp [fill,neq,ht]
      by_cases he : x = v
      · simpa [probe,keep,he] using (show Result.found = r by simpa [probe,ht,he] using h)
      · have hrest : probe t x js = r := by simpa [probe,ht,he] using h
        simp [probe,keep,he,ih hrest]

structure State where
  slots : Slots
  spill : Nat → Prop
  external : Bool

def blank : State := ⟨fun _ => none,fun _ => False,false⟩
def hit (route : Route) (s : State) (k : Nat) : Prop :=
  probe s.slots k (route k) = .found ∨
  (s.spill k ∧ (s.external = true ∨ probe s.slots k (route k) = .full))

structure Valid (route : Route) (s : State) (expected : List Nat) : Prop where
  slots : ∀ i k, s.slots i = some k → k ∈ expected
  overflow : ∀ k, s.spill k → k ∈ expected
  complete : ∀ k, k ∈ expected → hit route s k

theorem initial (route : Route) : Valid route blank [] := by
  constructor <;> simp [blank]

theorem lookupExact (route : Route) (s : State) (xs : List Nat)
    (valid : Valid route s xs) (k : Nat) : hit route s k ↔ k ∈ xs := by
  refine ⟨?_,valid.complete k⟩
  rintro (hp|⟨hs,_⟩)
  · obtain ⟨i,hi⟩ := probeSound _ _ _ hp
    exact valid.slots i k hi
  · exact valid.overflow k hs

def spill (s : State) (k : Nat) (mark : Bool) : State :=
  ⟨s.slots,fun j => j = k ∨ s.spill j,s.external || mark⟩

def add (route : Route) (s : State) (k : Nat) (packable : Bool) : State :=
  match probe s.slots k (route k) with
  | .found => s
  | .full => spill s k false
  | .hole i =>
    if packable then {s with slots := fill s.slots i k}
    else spill s k true

theorem spilled (route : Route) (s : State) (xs : List Nat)
    (v : Valid route s xs) (k : Nat) (mark : Bool)
    (gate : mark = true ∨ probe s.slots k (route k) = .full) :
    Valid route (spill s k mark) (k::xs) := by
  constructor
  · exact fun i x hx => List.mem_cons_of_mem _ (v.slots i x hx)
  · exact fun x hx => List.mem_cons.mpr (Or.imp_right (v.overflow x) hx)
  · intro x hx
    simp only [hit,spill,Bool.or_eq_true]
    rcases List.mem_cons.mp hx with he|old
    · subst x
      exact Or.inr ⟨Or.inl rfl,Or.imp_left Or.inr gate⟩
    · rcases v.complete x old with hp|⟨hs,hg⟩
      · exact Or.inl hp
      · exact Or.inr ⟨Or.inr hs,Or.imp_left Or.inl hg⟩

theorem insertion (route : Route) (s : State) (xs : List Nat)
    (v : Valid route s xs) (k : Nat) (packable : Bool) :
    Valid route (add route s k packable) (k::xs) := by
  unfold add
  cases hp : probe s.slots k (route k) with
  | found =>
    obtain ⟨i,hi⟩ := probeSound _ _ _ hp
    have mem := v.slots i k hi
    exact ⟨fun j x h => List.mem_cons_of_mem _ (v.slots j x h),
      fun x h => List.mem_cons_of_mem _ (v.overflow x h),
      fun x h => v.complete x (by rcases List.mem_cons.mp h with he|ho; rwa [he]; exact ho)⟩
  | full => exact spilled route s xs v k false (Or.inr hp)
  | hole i =>
    cases packable with
    | false => exact spilled route s xs v k true (Or.inl rfl)
    | true =>
      obtain ⟨empty,accept⟩ := firstFree _ _ _ _ hp
      constructor
      · intro j x h
        by_cases same : j = i
        · simp [fill,same] at h
          simp [h]
        · exact List.mem_cons_of_mem _ (v.slots j x (by simpa [fill,same] using h))
      · exact fun x hx => List.mem_cons_of_mem _ (v.overflow x hx)
      · intro x hx
        rcases List.mem_cons.mp hx with he|old
        · subst x; exact Or.inl accept
        · rcases v.complete x old with hit|⟨hs,hg⟩
          · exact Or.inl (preserved _ _ _ _ _ empty _ (Or.inl rfl) hit)
          · exact Or.inr ⟨hs,Or.imp_right (preserved _ _ _ _ _ empty _ (Or.inr rfl)) hg⟩

def trace (route : Route) : List (Nat × Bool) → State
  | [] => blank
  | (k,p)::xs => add route (trace route xs) k p

theorem exactHistory (route : Route) (xs : List (Nat × Bool)) (k : Nat) :
    hit route (trace route xs) k ↔ k ∈ xs.map Prod.fst := by
  apply lookupExact
  induction xs with
  | nil => exact initial route
  | cons row xs ih => exact insertion _ _ _ ih row.1 row.2

end BoundedIndex

#print axioms BoundedIndex.bound
#print axioms BoundedIndex.probeSound
#print axioms BoundedIndex.firstFree
#print axioms BoundedIndex.preserved
#print axioms BoundedIndex.initial
#print axioms BoundedIndex.lookupExact
#print axioms BoundedIndex.spilled
#print axioms BoundedIndex.insertion
#print axioms BoundedIndex.exactHistory
