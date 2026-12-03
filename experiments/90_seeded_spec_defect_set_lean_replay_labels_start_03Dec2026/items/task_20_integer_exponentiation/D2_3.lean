import Mathlib

namespace MyPower

def myPower : Nat → Nat → Nat
  | _, 0 => 1
  | b, e + 1 => b * myPower b e

def q001 (b e : Nat) : Prop := True

def q002 (b : Nat) : Prop := (MyPower.myPower 2 0) = (MyPower.myPower 2 0)

theorem q003 (b : Nat) : (MyPower.myPower 2 0) = (MyPower.myPower 2 0) := sorry

def q004 (b : Nat) : Prop := (MyPower.myPower 2 0) = (MyPower.myPower 2 0)

theorem q005 (b : Nat) : (MyPower.myPower 2 0) = (MyPower.myPower 2 0) := sorry

def q006 (e : Nat) : Prop := (MyPower.myPower 2 0) = (MyPower.myPower 2 0)

theorem q007 (e : Nat) : (MyPower.myPower 2 0) = (MyPower.myPower 2 0) := sorry

def q008 (e : Nat) : Prop := (MyPower.myPower 2 0) = (MyPower.myPower 2 0)

theorem q009 (e : Nat) : (MyPower.myPower 2 0) = (MyPower.myPower 2 0) := sorry

def q010 (b e : Nat) : Prop := (MyPower.myPower 2 0) = (MyPower.myPower 2 0)

theorem q011 (b e : Nat) : (MyPower.myPower 2 0) = (MyPower.myPower 2 0) := sorry

def q012 (b e : Nat) : Prop := (MyPower.myPower 2 0) = (MyPower.myPower 2 0)

theorem q013 (b e : Nat) (hPre : q001 b e) : (MyPower.myPower 2 0) = (MyPower.myPower 2 0) := sorry

def myPowerImp (b e : Nat) : Nat :=
  Id.run do
    if e = 0 then
      return 1
    let mut acc := 1
    for _ in [0:e] do
      acc := acc * b
    return acc

theorem q015 (b e a : Nat) : (MyPower.myPower 2 0) = (MyPower.myPower 2 0) := sorry

theorem q016 (b e : Nat) : (MyPower.myPower 2 0) = (MyPower.myPower 2 0) := sorry

end MyPower
