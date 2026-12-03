import Mathlib.Tactic
import Mathlib

namespace MySumDigits

def lastDigit (n : Nat) : Nat := n % 10

def removeLastDigit (n : Nat) : Nat := n / 10

def mySumDigits (n : Nat) : Nat :=
  match n with
  | 0 => 0
  | n + 1 =>
    if n + 1 < 10 then
      n + 1
    else
      lastDigit (n + 1) + mySumDigits (removeLastDigit (n + 1))
termination_by n
decreasing_by
  simp only [removeLastDigit]
  exact Nat.div_lt_self (by omega) (by norm_num)

def Pre (n : Nat) : Prop := True

def witness_program (n : Nat) : Nat  := 1

def sum_digits_zero_prop : Prop := witness_program 0 = 0

theorem sum_digits_zero_thm : sum_digits_zero_prop := sorry

theorem mySumDigits_step (m : Nat) : mySumDigits m = m % 10 + mySumDigits (m / 10) := sorry

def sum_digits_single_prop (n : Nat) : Prop := n < 10 → mySumDigits n = n

theorem sum_digits_single_thm (n : Nat) : sum_digits_single_prop n := sorry

def sum_digits_nonneg_prop (n : Nat) : Prop := mySumDigits n ≥ 0

theorem sum_digits_nonneg_thm (n : Nat) : sum_digits_nonneg_prop n := sorry

def sum_digits_le_input_prop (n : Nat) : Prop := mySumDigits n ≤ n

theorem sum_digits_le_input_thm (n : Nat) : sum_digits_le_input_prop n := sorry

def sum_digits_decompose_prop (n : Nat) : Prop := n ≥ 10 → mySumDigits n = lastDigit n + mySumDigits (removeLastDigit n)

theorem sum_digits_decompose_thm (n : Nat) : sum_digits_decompose_prop n := sorry

def Post_prop (n : Nat) : Prop :=
  (sum_digits_zero_prop) ∧
  (sum_digits_single_prop n) ∧
  (sum_digits_nonneg_prop n) ∧
  (sum_digits_le_input_prop n) ∧
  (sum_digits_decompose_prop n)

theorem correctness_thm (n : Nat) (hPre : Pre n) : Post_prop n := sorry

def mySumDigitsImp (n : Nat) : Nat :=
  Id.run do
    if n = 0 then
      return 0
    let mut acc := 0
    let mut num := n
    for _ in [0:n.log2 + 1] do
      if num > 0 then
        acc := acc + (num % 10)
        num := num / 10
    return acc

theorem sumDigits_loop_aux (l : List Nat) (acc num : Nat) (h : num < 2 ^ l.length) :
    (forIn (m := Id) l (⟨acc, num⟩ : MProd Nat Nat) fun _ r =>
        if 0 < r.snd then pure (ForInStep.yield ⟨r.fst + r.snd % 10, r.snd / 10⟩)
        else pure (ForInStep.yield ⟨r.fst, r.snd⟩)) = ⟨acc + mySumDigits num, 0⟩ := sorry

theorem mySumDigits_equivalence_thm (n : Nat) :
  mySumDigits n = mySumDigitsImp n := sorry

end MySumDigits

namespace MySumDigits

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (sum_digits_zero_prop) := by
  solve
  | (simp only [Pre, sum_digits_zero_prop, sum_digits_single_prop, sum_digits_nonneg_prop, sum_digits_le_input_prop, sum_digits_decompose_prop, Post_prop]; decide)
  | decide
  | (norm_num [sum_digits_zero_prop, mySumDigits, witness_program, Pre, sum_digits_single_prop, sum_digits_nonneg_prop, sum_digits_le_input_prop, sum_digits_decompose_prop, Post_prop])
  | (simp [sum_digits_zero_prop, mySumDigits, witness_program, Pre, sum_digits_single_prop, sum_digits_nonneg_prop, sum_digits_le_input_prop, sum_digits_decompose_prop, Post_prop])

#print axioms witness_wrong

end MySumDigits
