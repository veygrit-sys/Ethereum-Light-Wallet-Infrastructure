theory Mix imports Complex_Main begin
lemma mix_event:
  fixes e x y c :: real
  assumes "0 ≤ e" "x ≤ 1" "0 ≤ y"
  shows "(1-e)*c + e*x - ((1-e)*c + e*y) ≤ e"
  using mult_left_mono[OF assms(2) assms(1)] mult_nonneg[OF assms(1) assms(3)] by linarith
end
