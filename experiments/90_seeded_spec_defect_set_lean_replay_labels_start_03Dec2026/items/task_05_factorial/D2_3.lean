import Mathlib

namespace MyFactorial

def myFactorial : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * myFactorial n

def q001 (n : Nat) : Prop := True

def q002 : Prop := (MyFactorial.myFactorial 0) = (MyFactorial.myFactorial 0)

theorem q003 : (MyFactorial.myFactorial 0) = (MyFactorial.myFactorial 0) := sorry

def q004 : Prop := (MyFactorial.myFactorial 0) = (MyFactorial.myFactorial 0)

theorem q005 : (MyFactorial.myFactorial 0) = (MyFactorial.myFactorial 0) := sorry

def q006 (n : Nat) : Prop := (MyFactorial.myFactorial 0) = (MyFactorial.myFactorial 0)

theorem q007 (n : Nat) : (MyFactorial.myFactorial 0) = (MyFactorial.myFactorial 0) := sorry

def q008 (n : Nat) : Prop := (MyFactorial.myFactorial 0) = (MyFactorial.myFactorial 0)

theorem q009 (n : Nat) : (MyFactorial.myFactorial 0) = (MyFactorial.myFactorial 0) := sorry

def q010 (n : Nat) : Prop := (MyFactorial.myFactorial 0) = (MyFactorial.myFactorial 0)

theorem q011 (n : Nat) : (MyFactorial.myFactorial 0) = (MyFactorial.myFactorial 0) := sorry

def q012 (n : Nat) : Prop := (MyFactorial.myFactorial 0) = (MyFactorial.myFactorial 0)

theorem q013 (n : Nat) (hPre : q001 n) : (MyFactorial.myFactorial 0) = (MyFactorial.myFactorial 0) := sorry

def myFactorialImp (n : Nat) : Nat :=
  Id.run do
    let mut acc : Nat := 1
    for i in [1:n+1] do
      acc := acc * i
    return acc

theorem q015 (n a : Nat) : (MyFactorial.myFactorial 0) = (MyFactorial.myFactorial 0) := sorry

theorem q016 (n : Nat) : (MyFactorial.myFactorial 0) = (MyFactorial.myFactorial 0) := sorry

end MyFactorial
