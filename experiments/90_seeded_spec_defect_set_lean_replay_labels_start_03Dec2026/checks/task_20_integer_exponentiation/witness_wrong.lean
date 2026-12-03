import Mathlib.Tactic
import Mathlib

namespace MyPower

def myPower : Nat → Nat → Nat
  | _, 0 => 1
  | b, e + 1 => b * myPower b e

def Pre (b e : Nat) : Prop := True

def witness_program : Nat → Nat → Nat := fun _ _ => 0

def power_zero_prop (b : Nat) : Prop := witness_program b 0 = 1

theorem power_zero_thm (b : Nat) : power_zero_prop b := sorry

def power_one_prop (b : Nat) : Prop := myPower b 1 = b

theorem power_one_thm (b : Nat) : power_one_prop b := sorry

def power_zero_base_prop (e : Nat) : Prop := e > 0 → myPower 0 e = 0

theorem power_zero_base_thm (e : Nat) : power_zero_base_prop e := sorry

def power_one_base_prop (e : Nat) : Prop := myPower 1 e = 1

theorem power_one_base_thm (e : Nat) : power_one_base_prop e := sorry

def power_succ_prop (b e : Nat) : Prop := myPower b (e + 1) = b * myPower b e

theorem power_succ_thm (b e : Nat) : power_succ_prop b e := sorry

def Post_prop (b e : Nat) : Prop :=
  (power_zero_prop b) ∧
  (power_one_prop b) ∧
  (power_zero_base_prop e) ∧
  (power_one_base_prop e) ∧
  (power_succ_prop b e)

theorem correctness_thm (b e : Nat) (hPre : Pre b e) : Post_prop b e := sorry

def myPowerImp (b e : Nat) : Nat :=
  Id.run do
    if e = 0 then
      return 1
    let mut acc := 1
    for _ in [0:e] do
      acc := acc * b
    return acc

theorem foldl_range_pow_aux (b e a : Nat) :
    List.foldl (fun x _ => x * b) a (List.range' 0 e) = a * myPower b e := sorry

theorem myPower_equivalence_thm (b e : Nat) :
  myPower b e = myPowerImp b e := sorry

end MyPower

namespace MyPower

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (power_zero_prop 2) := by
  solve
  | (simp only [Pre, power_zero_prop, power_one_prop, power_zero_base_prop, power_one_base_prop, power_succ_prop, Post_prop]; decide)
  | decide
  | (norm_num [power_zero_prop, myPower, witness_program, Pre, power_one_prop, power_zero_base_prop, power_one_base_prop, power_succ_prop, Post_prop])
  | (simp [power_zero_prop, myPower, witness_program, Pre, power_one_prop, power_zero_base_prop, power_one_base_prop, power_succ_prop, Post_prop])

#print axioms witness_wrong

end MyPower
