import Mathlib

namespace MyFactorial

def myFactorial : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * myFactorial n

def q001 (n : Nat) : Prop := True

def q002 : Prop := myFactorial 0 = 1

theorem q003 : ¬ (False ∨ ¬ (q002)) := sorry

def q004 : Prop := myFactorial 1 = 1

theorem q005 : ¬ (False ∨ ¬ (q004)) := sorry

def q006 (n : Nat) : Prop := myFactorial (n + 1) = (n + 1) * myFactorial n

theorem q007 (n : Nat) : ¬ (False ∨ ¬ (q006 n)) := sorry

def q008 (n : Nat) : Prop := myFactorial n > 0

theorem q009 (n : Nat) : ¬ (False ∨ ¬ (q008 n)) := sorry

def q010 (n : Nat) : Prop := n > 2 → myFactorial n > n

theorem q011 (n : Nat) : ¬ (False ∨ ¬ (q010 n)) := sorry

def q012 (n : Nat) : Prop :=
  (q002) ∧
  (q004) ∧
  (q006 n) ∧
  (q008 n) ∧
  (q010 n)

theorem q013 (n : Nat) (hPre : q001 n) : ¬ (False ∨ ¬ (q012 n)) := sorry

def myFactorialImp (n : Nat) : Nat :=
  Id.run do
    let mut acc : Nat := 1
    for i in [1:n+1] do
      acc := acc * i
    return acc

theorem q015 (n a : Nat) : ¬ (False ∨ ¬ (List.foldl (fun b c => b * c) a (List.range' 1 n) = a * myFactorial n)) := sorry

theorem q016 (n : Nat) : ¬ (False ∨ ¬ (myFactorial n = myFactorialImp n)) := sorry

end MyFactorial
