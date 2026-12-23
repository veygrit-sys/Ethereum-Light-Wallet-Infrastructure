import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace VeyResearch

def observedTV (q32 : ℝ) : ℝ := 1 - q32
def bodyCost (p q16 q32 : ℝ) : ℝ := 32*p+(1-p)*(16*q16+32*q32)
def optimum (p e : ℝ) : ℝ := 32*(p+(1-p)*(1-e))

theorem tv_formula (q0 q16 q32 : ℝ) (h0 : 0 ≤ q0)
    (h16 : 0 ≤ q16) (h32 : q32 ≤ 1) (hn : q0+q16+q32=1) :
    (|0-q0|+|0-q16|+|1-q32|)/2 = observedTV q32 := by
  rw [show 0-q0 = -q0 by ring, show 0-q16 = -q16 by ring,
      abs_neg, abs_of_nonneg h0, abs_neg, abs_of_nonneg h16,
      abs_of_nonneg (sub_nonneg.mpr h32)]
  unfold observedTV
  linarith

theorem lower_bound (p e q16 q32 : ℝ) (hp : p ≤ 1)
    (h16 : 0 ≤ q16) (hTV : observedTV q32 ≤ e) :
    optimum p e ≤ bodyCost p q16 q32 := by
  unfold observedTV at hTV
  have h : 0 ≤ 16*q16+32*(q32-(1-e)) := by linarith
  have hm := mul_nonneg (sub_nonneg.mpr hp) h
  have hid : bodyCost p q16 q32 - optimum p e =
      (1-p)*(16*q16+32*(q32-(1-e))) := by
    unfold bodyCost optimum
    ring
  rw [← hid] at hm
  exact sub_nonneg.mp hm

theorem attaining (p e : ℝ) (he0 : 0 ≤ e) (he1 : e ≤ 1) :
    0 ≤ e ∧ 0 ≤ (1-e) ∧ e + 0 + (1-e) = 1 ∧
    observedTV (1-e) = e ∧ bodyCost p 0 (1-e) = optimum p e := by
  refine ⟨he0, sub_nonneg.mpr he1, ?_, ?_, ?_⟩
  · ring
  · unfold observedTV
    ring
  · unfold bodyCost optimum
    ring

theorem strict_middle (p e q16 q32 : ℝ) (hp : p < 1)
    (h16 : 0 < q16) (hTV : observedTV q32 ≤ e) :
    optimum p e < bodyCost p q16 q32 := by
  unfold observedTV at hTV
  have h : 0 < 16*q16+32*(q32-(1-e)) := by linarith
  have hm := mul_pos (sub_pos.mpr hp) h
  have hid : bodyCost p q16 q32 - optimum p e =
      (1-p)*(16*q16+32*(q32-(1-e))) := by
    unfold bodyCost optimum
    ring
  rw [← hid] at hm
  exact sub_pos.mp hm

end VeyResearch

#print axioms VeyResearch.tv_formula
#print axioms VeyResearch.lower_bound
#print axioms VeyResearch.attaining
#print axioms VeyResearch.strict_middle
