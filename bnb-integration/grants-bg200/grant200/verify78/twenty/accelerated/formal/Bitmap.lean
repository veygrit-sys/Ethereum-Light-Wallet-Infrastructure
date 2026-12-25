import Std

namespace SuffixIndex

/- Digits here are values 0..9, least significant first. `raw` restores
   forward order and uses a single already validated batch prefix. -/
def decimal : List Nat → Nat
 | [] => 0
 | d::ds => d + 10*decimal ds

inductive Canon : List Nat → Prop
 | one (d : Nat) (hd : d < 10) : Canon [d]
 | more (d : Nat) (ds : List Nat) (hd : d < 10) (h : Canon ds)
      (positive : 0 < decimal ds) : Canon (d::ds)

theorem decimalUnique (xs ys : List Nat) (hx : Canon xs) (hy : Canon ys)
    (h : decimal xs = decimal ys) : xs = ys := by
  induction hx generalizing ys with
  | one d hd =>
    cases hy with
    | one e he => simp [decimal] at h; rw [h]
    | more e es he _ hp => simp only [decimal] at h; omega
  | more d ds hd _ hp ih =>
    cases hy with
    | one e he => simp only [decimal] at h; omega
    | more e es he hv _ =>
      simp only [decimal] at h
      rw [show d=e by omega, ih es hv (by omega)]

structure Key where
  digits : List Nat
  valid : Canon digits
  bound : decimal digits < 67108864

def number (a : Key) := decimal a.digits
def raw (pre : List Nat) (a : Key) := pre ++ a.digits.reverse

theorem rawExact (pre : List Nat) (a b : Key) :
    raw pre a = raw pre b ↔ number a = number b := by
  constructor
  · intro h
    have eq := congrArg List.reverse (List.append_cancel_left h)
    simp only [List.reverse_reverse] at eq
    exact congrArg decimal eq
  · intro h
    unfold raw
    rw [decimalUnique _ _ a.valid b.valid h]

theorem layout (k : Nat) : k >>> 3 = k/8 ∧ k &&& 7 = k%8 := by
  exact ⟨Nat.shiftRight_eq_div_pow k 3,Nat.and_two_pow_sub_one_eq_mod k 3⟩

theorem addressBound (a : Key) : number a / 8 < 8388608 ∧ number a % 8 < 8 := by
  have h := a.bound
  unfold number
  omega

theorem noAlias (x y : Nat) : x/8 = y/8 ∧ x%8 = y%8 ↔ x=y := by omega

abbrev Bitmap := Nat → Nat
def zero : Bitmap := fun _ => 0
def contains (table : Bitmap) (k : Nat) := (table (k/8)).testBit (k%8)

def add (table : Bitmap) (k : Nat) : Bitmap :=
  fun i => if i = k/8 then table i ||| (2^(k%8)) else table i

theorem maskTest (x n : Nat) : x &&& (1 <<< n) ≠ 0 ↔ x.testBit n = true := by
  rw [Nat.shiftLeft_eq,Nat.one_mul]
  constructor
  · intro h
    cases test : x.testBit n with
    | true => rfl
    | false =>
      exfalso
      apply h
      apply Nat.eq_of_testBit_eq
      intro j
      by_cases eq : n=j
      · subst j; simp [test]
      · simp [eq]
  · intro h hz
    have atN := congrArg (fun t : Nat => t.testBit n) hz
    simp [h] at atN

theorem byteBound (table : Bitmap) (h : ∀ i, table i < 2^8) (k i : Nat) :
    add table k i < 2^8 := by
  unfold add
  split
  · exact Nat.or_lt_two_pow (h _) (Nat.pow_lt_pow_right (by decide) (by omega))
  · exact h _

theorem exactInsert (table : Bitmap) (k q : Nat) :
    contains (add table k) q = (contains table q || decide (k=q)) := by
  unfold contains add
  split
  next same =>
    have iff : k%8=q%8 ↔ k=q := by omega
    simp [Nat.testBit_two_pow,iff]
  next diff =>
    have ne : k≠q := by omega
    simp [ne]

/-- Events are stored newest first. Only an accepted event updates occupancy. -/
abbrev Event := Key × Bool

def history : List Event → Bitmap
 | [] => zero
 | (a,ok)::xs => if ok then add (history xs) (number a) else history xs

def kept (pre : List Nat) : List Event → List (List Nat)
 | [] => []
 | (a,ok)::xs => if ok then raw pre a :: kept pre xs else kept pre xs

theorem historyBound (xs : List Event) (i : Nat) : history xs i < 2^8 := by
  induction xs generalizing i with
  | nil => simp [history,zero]
  | cons e xs ih =>
    obtain ⟨a,ok⟩ := e
    cases ok
    · exact ih i
    · exact byteBound (history xs) ih (number a) i

theorem fullMembership (pre : List Nat) (xs : List Event) (q : Key) :
    contains (history xs) (number q) = true ↔ raw pre q ∈ kept pre xs := by
  induction xs with
  | nil => simp [contains,history,zero,kept]
  | cons e xs ih =>
    obtain ⟨a,ok⟩ := e
    cases ok
    · exact ih
    · simp only [history,kept,if_true,exactInsert,Bool.or_eq_true,decide_eq_true_eq,ih,List.mem_cons,rawExact]
      rw [show number a = number q ↔ number q = number a from eq_comm,or_comm]

theorem wireMembership (pre : List Nat) (xs : List Event) (q : Key) :
    history xs (number q >>> 3) &&& (1 <<< (number q &&& 7)) ≠ 0 ↔
      raw pre q ∈ kept pre xs := by
  rw [maskTest,(layout _).1,(layout _).2]
  exact fullMembership pre xs q

#print axioms decimalUnique
#print axioms rawExact
#print axioms layout
#print axioms addressBound
#print axioms noAlias
#print axioms maskTest
#print axioms byteBound
#print axioms exactInsert
#print axioms historyBound
#print axioms fullMembership
#print axioms wireMembership
end SuffixIndex
