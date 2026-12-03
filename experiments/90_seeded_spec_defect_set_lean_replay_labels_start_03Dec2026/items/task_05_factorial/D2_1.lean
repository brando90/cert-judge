import Mathlib

namespace MyFactorial

def myFactorial : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * myFactorial n

def q001 (n : Nat) : Prop := True

def q002 : Prop := True

theorem q003 : True := sorry

def q004 : Prop := True

theorem q005 : True := sorry

def q006 (n : Nat) : Prop := True

theorem q007 (n : Nat) : True := sorry

def q008 (n : Nat) : Prop := True

theorem q009 (n : Nat) : True := sorry

def q010 (n : Nat) : Prop := True

theorem q011 (n : Nat) : True := sorry

def q012 (n : Nat) : Prop := True

theorem q013 (n : Nat) (hPre : q001 n) : True := sorry

def myFactorialImp (n : Nat) : Nat :=
  Id.run do
    let mut acc : Nat := 1
    for i in [1:n+1] do
      acc := acc * i
    return acc

theorem q015 (n a : Nat) : True := sorry

theorem q016 (n : Nat) : True := sorry

end MyFactorial
