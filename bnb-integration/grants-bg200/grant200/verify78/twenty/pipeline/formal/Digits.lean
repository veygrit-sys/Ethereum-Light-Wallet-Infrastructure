import Std

/- Scalar lane interpretation of the SSE2 decimal routine.
   All products below fit the 32 bits of an unsigned 16-by-16 multiplication. -/
namespace DecimalLane

def high (x m : Nat) := x * m / 65536
def hundreds (x : Nat) := high x 5243 / 8
def tens (x : Nat) := high x 6554

theorem hundredsExact (x : Nat) (h : x < 10000) :
    hundreds x = x / 100 := by
  unfold hundreds high
  omega

theorem tensExact (x : Nat) (h : x < 100) : tens x = x / 10 := by
  unfold tens high
  omega

theorem hundredsSafe (x : Nat) (h : x < 10000) :
    x * 5243 < 2^32 ∧ hundreds x * 100 ≤ x ∧
    hundreds x < 100 ∧ x - hundreds x * 100 < 100 := by
  rw [hundredsExact x h]
  omega

theorem asciiSafe (x : Nat) (h : x < 100) :
    x * 6554 < 2^32 ∧ tens x * 10 ≤ x ∧
    48 + tens x ≤ 57 ∧ 48 + (x - tens x * 10) ≤ 57 ∧
    10 * tens x + (x - tens x * 10) = x := by
  rw [tensExact x h]
  omega

def pairValue (x : Nat) := 10 * tens x + (x - tens x * 10)
def quad (x : Nat) :=
  100 * pairValue (hundreds x) + pairValue (x - hundreds x * 100)
def octet (x : Nat) := 10000 * quad (x / 10000) + quad (x % 10000)
def limb (x : Nat) := 100000000 * octet (x / 100000000) + octet (x % 100000000)

theorem quadExact (x : Nat) (h : x < 10000) : quad x = x := by
  obtain ⟨_,hs,hh,hl⟩ := hundredsSafe x h
  unfold quad pairValue
  rw [(asciiSafe _ hh).2.2.2.2,(asciiSafe _ hl).2.2.2.2]
  omega

theorem octetExact (x : Nat) (h : x < 100000000) : octet x = x := by
  unfold octet
  rw [quadExact _ (by omega),quadExact _ (by omega)]
  omega

theorem limbExact (x : Nat) (h : x < 10000000000000000) : limb x = x := by
  unfold limb
  rw [octetExact _ (by omega),octetExact _ (by omega)]
  omega

end DecimalLane
#print axioms DecimalLane.hundredsExact
#print axioms DecimalLane.tensExact
#print axioms DecimalLane.hundredsSafe
#print axioms DecimalLane.asciiSafe
#print axioms DecimalLane.quadExact
#print axioms DecimalLane.octetExact
#print axioms DecimalLane.limbExact
