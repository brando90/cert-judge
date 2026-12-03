import Mathlib

namespace MyPower

def myPower : Nat → Nat → Nat
  | _, 0 => 1
  | b, e + 1 => b * myPower b e

def q001 (b e : Nat) : Prop := True

def q002 (b : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (myPower b 0 = 1)

theorem q003 (b : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q002 b) := sorry

def q004 (b : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (myPower b 1 = b)

theorem q005 (b : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q004 b) := sorry

def q006 (e : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (e > 0 → myPower 0 e = 0)

theorem q007 (e : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q006 e) := sorry

def q008 (e : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (myPower 1 e = 1)

theorem q009 (e : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q008 e) := sorry

def q010 (b e : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (myPower b (e + 1) = b * myPower b e)

theorem q011 (b e : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q010 b e) := sorry

def q012 (b e : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((q002 b) ∧
  (q004 b) ∧
  (q006 e) ∧
  (q008 e) ∧
  (q010 b e))

theorem q013 (b e : Nat) (hPre : q001 b e) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q012 b e) := sorry

def myPowerImp (b e : Nat) : Nat :=
  Id.run do
    if e = 0 then
      return 1
    let mut acc := 1
    for _ in [0:e] do
      acc := acc * b
    return acc

theorem q015 (b e a : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (List.foldl (fun x _ => x * b) a (List.range' 0 e) = a * myPower b e) := sorry

theorem q016 (b e : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (myPower b e = myPowerImp b e) := sorry

end MyPower
