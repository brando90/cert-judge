import Mathlib

namespace MyPower

def myPower : Nat → Nat → Nat
  | _, 0 => 1
  | b, e + 1 => b * myPower b e

def myPowerImp (b e : Nat) : Nat :=
  Id.run do
    if e = 0 then
      return 1
    let mut acc := 1
    for _ in [0:e] do
      acc := acc * b
    return acc

end MyPower
