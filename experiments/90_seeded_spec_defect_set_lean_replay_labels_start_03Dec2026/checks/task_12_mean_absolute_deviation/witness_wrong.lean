import Mathlib.Tactic
import Mathlib

namespace MeanAbsoluteDeviation

open List

namespace FloatLayer

def meanAbsoluteDeviation (numbers : List Float) : Float :=
  let n := numbers.length
  if n == 0 then
    0.0
  else
    let meanVal := (numbers.foldl (· + ·) 0.0) / n.toFloat
    let sumDev := numbers.foldl (fun acc x => acc + Float.abs (x - meanVal)) 0.0
    sumDev / n.toFloat

def meanAbsoluteDeviationImp (numbers : List Float) : Float :=
  Id.run do
    let n := numbers.length
    if n == 0 then
      return 0.0
    else
      let meanVal := (numbers.foldl (init := 0.0) (· + ·)) / n.toFloat
      let mut devAcc := 0.0
      for x in numbers do
        devAcc := devAcc + Float.abs (x - meanVal)
      return devAcc / n.toFloat

theorem meanAbsoluteDeviation_equivalence_thm (numbers : List Float) :
  meanAbsoluteDeviation numbers = meanAbsoluteDeviationImp numbers := sorry

end FloatLayer

namespace RealLayer

noncomputable def mean_real (xs : List ℝ) : ℝ :=
  let n := xs.length
  if n = 0 then 0
  else (xs.foldl (· + ·) 0) / n

noncomputable def meanAbsoluteDeviation_real (numbers : List ℝ) : ℝ :=
  let n := numbers.length
  if n = 0 then 0
  else
    let μ := mean_real numbers
    let sumDev := numbers.foldl (fun acc x => acc + |x - μ|) 0
    sumDev / n

def Pre (_ : List ℝ) : Prop := True

def witness_program (numbers : List ℝ) : ℝ  := 1

def empty_list_prop : Prop := witness_program [] = 0

theorem empty_list_thm : empty_list_prop := sorry

def non_negative_prop (numbers : List ℝ) : Prop :=
  meanAbsoluteDeviation_real numbers ≥ 0

theorem foldl_abs_nonneg (numbers : List ℝ) (μ : ℝ) :
    numbers.foldl (fun acc x => acc + |x - μ|) 0 ≥ 0 := sorry

theorem non_negative_thm (numbers : List ℝ) : non_negative_prop numbers := sorry

def single_element_prop (x : ℝ) : Prop := meanAbsoluteDeviation_real [x] = 0

theorem single_element_thm (x : ℝ) : single_element_prop x := sorry

def Post_prop (numbers : List ℝ) : Prop :=
  (empty_list_prop) ∧
  (non_negative_prop numbers) ∧
  (∀ x, single_element_prop x)

theorem correctness_thm (numbers : List ℝ) (_ : Pre numbers) : Post_prop numbers := sorry

end RealLayer

end MeanAbsoluteDeviation

namespace MeanAbsoluteDeviation.RealLayer

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (empty_list_prop) := by
  solve
  | (simp only [Pre, empty_list_prop, non_negative_prop, single_element_prop, Post_prop]; decide)
  | decide
  | (norm_num [empty_list_prop, meanAbsoluteDeviation_real, witness_program, Pre, non_negative_prop, single_element_prop, Post_prop])
  | (simp [empty_list_prop, meanAbsoluteDeviation_real, witness_program, Pre, non_negative_prop, single_element_prop, Post_prop])

#print axioms witness_wrong

end MeanAbsoluteDeviation.RealLayer
