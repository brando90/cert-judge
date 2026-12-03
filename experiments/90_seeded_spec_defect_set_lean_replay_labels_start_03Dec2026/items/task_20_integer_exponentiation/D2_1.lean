import Mathlib

namespace MyPower

def myPower : Nat → Nat → Nat
  | _, 0 => 1
  | b, e + 1 => b * myPower b e

def q001 (b e : Nat) : Prop := True

def q002 (b : Nat) : Prop := True

theorem q003 (b : Nat) : True := sorry

def q004 (b : Nat) : Prop := True

theorem q005 (b : Nat) : True := sorry

def q006 (e : Nat) : Prop := True

theorem q007 (e : Nat) : True := sorry

def q008 (e : Nat) : Prop := True

theorem q009 (e : Nat) : True := sorry

def q010 (b e : Nat) : Prop := True

theorem q011 (b e : Nat) : True := sorry

def q012 (b e : Nat) : Prop := True

theorem q013 (b e : Nat) (hPre : q001 b e) : True := sorry

def myPowerImp (b e : Nat) : Nat :=
  Id.run do
    if e = 0 then
      return 1
    let mut acc := 1
    for _ in [0:e] do
      acc := acc * b
    return acc

theorem q015 (b e a : Nat) : True := sorry

theorem q016 (b e : Nat) : True := sorry

end MyPower
