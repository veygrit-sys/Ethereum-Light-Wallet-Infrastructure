import Std

theorem retainingCheaper (other cheaper dearer budget : Nat)
    (cheaperCost : cheaper ≤ dearer) (before : other + dearer ≤ budget) :
    other + cheaper ≤ budget := by
  omega

theorem protectedIntervalParts (clean cap total : Nat) (h : clean ≤ total) :
    clean - cap ≤ total := by
  omega

#print axioms retainingCheaper
#print axioms protectedIntervalParts
