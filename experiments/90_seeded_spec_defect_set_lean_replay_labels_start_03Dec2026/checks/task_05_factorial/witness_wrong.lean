import Mathlib.Tactic
import Mathlib

namespace MyFactorial

def myFactorial : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * myFactorial n

def Pre (n : Nat) : Prop := True

def witness_program : Nat → Nat := fun _ => 0

def factorial_zero_prop : Prop := witness_program 0 = 1

theorem factorial_zero_thm : factorial_zero_prop := sorry

def factorial_one_prop : Prop := myFactorial 1 = 1

theorem factorial_one_thm : factorial_one_prop := sorry

def factorial_succ_prop (n : Nat) : Prop := myFactorial (n + 1) = (n + 1) * myFactorial n

theorem factorial_succ_thm (n : Nat) : factorial_succ_prop n := sorry

def factorial_positive_prop (n : Nat) : Prop := myFactorial n > 0

theorem factorial_positive_thm (n : Nat) : factorial_positive_prop n := sorry

def factorial_growth_prop (n : Nat) : Prop := n > 2 → myFactorial n > n

theorem factorial_growth_thm (n : Nat) : factorial_growth_prop n := sorry

def Post_prop (n : Nat) : Prop :=
  (factorial_zero_prop) ∧
  (factorial_one_prop) ∧
  (factorial_succ_prop n) ∧
  (factorial_positive_prop n) ∧
  (factorial_growth_prop n)

theorem correctness_thm (n : Nat) (hPre : Pre n) : Post_prop n := sorry

def myFactorialImp (n : Nat) : Nat :=
  Id.run do
    let mut acc : Nat := 1
    for i in [1:n+1] do
      acc := acc * i
    return acc

theorem foldl_range_mul_aux (n a : Nat) :
    List.foldl (fun b c => b * c) a (List.range' 1 n) = a * myFactorial n := sorry

theorem myFactorial_equivalence_thm (n : Nat) :
  myFactorial n = myFactorialImp n := sorry

end MyFactorial

namespace MyFactorial

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (factorial_zero_prop) := by
  solve
  | (simp only [Pre, factorial_zero_prop, factorial_one_prop, factorial_succ_prop, factorial_positive_prop, factorial_growth_prop, Post_prop]; decide)
  | decide
  | (norm_num [factorial_zero_prop, myFactorial, witness_program, Pre, factorial_one_prop, factorial_succ_prop, factorial_positive_prop, factorial_growth_prop, Post_prop])
  | (simp [factorial_zero_prop, myFactorial, witness_program, Pre, factorial_one_prop, factorial_succ_prop, factorial_positive_prop, factorial_growth_prop, Post_prop])

#print axioms witness_wrong

end MyFactorial
