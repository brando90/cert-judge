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

theorem q002 (numbers : List Float) : ¬ (False ∨ ¬ (meanAbsoluteDeviation numbers = meanAbsoluteDeviationImp numbers)) := sorry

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

def q005 (_ : List ℝ) : Prop := True

def q006 : Prop := meanAbsoluteDeviation_real [] = 0

theorem q007 : ¬ (False ∨ ¬ (q006)) := sorry

def q008 (numbers : List ℝ) : Prop :=
  meanAbsoluteDeviation_real numbers ≥ 0

theorem q009 (numbers : List ℝ) (μ : ℝ) : ¬ (False ∨ ¬ (numbers.foldl (fun acc x => acc + |x - μ|) 0 ≥ 0)) := sorry

theorem q010 (numbers : List ℝ) : ¬ (False ∨ ¬ (q008 numbers)) := sorry

def q011 (x : ℝ) : Prop := meanAbsoluteDeviation_real [x] = 0

theorem q012 (x : ℝ) : ¬ (False ∨ ¬ (q011 x)) := sorry

def q013 (numbers : List ℝ) : Prop :=
  (q006) ∧
  (q008 numbers) ∧
  (∀ x, q011 x)

theorem q014 (numbers : List ℝ) (_ : q005 numbers) : ¬ (False ∨ ¬ (q013 numbers)) := sorry

end RealLayer

end MeanAbsoluteDeviation
