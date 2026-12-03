import Mathlib

namespace MyFactorial

def myFactorial : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * myFactorial n

def q001 (n : Nat) : Prop := True

def q002 : Prop := myFactorial 0 = 1

theorem q003 : (q002) ∨ False := sorry

def q004 : Prop := myFactorial 1 = 1

theorem q005 : (q004) ∨ False := sorry

def q006 (n : Nat) : Prop := myFactorial (n + 1) = (n + 1) * myFactorial n

theorem q007 (n : Nat) : (q006 n) ∨ False := sorry

def q008 (n : Nat) : Prop := myFactorial n > 0

theorem q009 (n : Nat) : (q008 n) ∨ False := sorry

def q010 (n : Nat) : Prop := n > 2 → myFactorial n > n

theorem q011 (n : Nat) : (q010 n) ∨ False := sorry

def q012 (n : Nat) : Prop :=
  (q002) ∧
  (q004) ∧
  (q006 n) ∧
  (q008 n) ∧
  (q010 n)

theorem q013 (n : Nat) (hPre : q001 n) : (q012 n) ∨ False := sorry

def myFactorialImp (n : Nat) : Nat :=
  Id.run do
    let mut acc : Nat := 1
    for i in [1:n+1] do
      acc := acc * i
    return acc

theorem q015 (n a : Nat) : (List.foldl (fun b c => b * c) a (List.range' 1 n) = a * myFactorial n) ∨ False := sorry

theorem q016 (n : Nat) : (myFactorial n = myFactorialImp n) ∨ False := sorry

end MyFactorial
