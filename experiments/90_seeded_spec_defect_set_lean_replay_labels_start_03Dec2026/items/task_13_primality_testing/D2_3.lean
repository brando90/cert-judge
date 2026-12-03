import Mathlib

namespace IsPrime

namespace FloatLayer

def hasDivisorInRange (n start end_val : Nat) : Bool :=
  if start > end_val then false
  else if n % start = 0 then true
  else hasDivisorInRange n (start + 1) end_val
termination_by end_val + 1 - start

private def checkDivisors : Nat → Nat → Nat → Nat → Bool
  | _, _, _, 0 => true
  | n, i, sqrtN, fuel + 1 =>
    if i > sqrtN then true
    else if n % i = 0 ∨ n % (i + 2) = 0 then false
    else checkDivisors n (i + 6) sqrtN fuel

def isPrime (n : Nat) : Bool :=
  if n ≤ 1 then false
  else if n ≤ 3 then true
  else if n % 2 = 0 ∨ n % 3 = 0 then false
  else
    let sqrtN := Nat.sqrt n
    checkDivisors n 5 sqrtN (sqrtN / 6 + 2)

def q003 (n : Nat) : Prop := True

def q004 : Prop := (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2)

theorem q005 : (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2) := sorry

def q006 (n : Nat) : Prop := (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2)

theorem q007 (n s : Nat) : (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2) := sorry

theorem q008 (n : Nat) (h : isPrime n = true) : (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2) := sorry

theorem q009 (n : Nat) : (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2) := sorry

def q010 (n : Nat) : Prop := (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2)

theorem q011 (n : Nat) : (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2) := sorry

def q012 (n : Nat) : Prop := (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2)

theorem q013 (n : Nat) : (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2) := sorry

def q014 (n : Nat) : Prop := (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2)

theorem q015 (n : Nat) (hPre : q003 n) : (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2) := sorry

def isPrimeImp (n : Nat) : Bool :=
  Id.run do
    if n ≤ 1 then
      return false
    if n ≤ 3 then
      return true
    if n % 2 = 0 ∨ n % 3 = 0 then
      return false

    let mut i := 5
    let sqrt_n := Nat.sqrt n
    for _ in [0:sqrt_n / 6 + 2] do
      if i > sqrt_n then
        break
      if n % i = 0 ∨ n % (i + 2) = 0 then
        return false
      i := i + 6
    return true

theorem q017 (n s : Nat) : (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2) := sorry

theorem q018 (n : Nat) : (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2) := sorry

end FloatLayer

namespace RealLayer

def q019 (n : ℕ) : Prop := (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2)

def q020 : Prop := (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2)

theorem q021 : (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2) := sorry

def q022 (n : ℕ) : Prop := (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2)

theorem q023 (n : ℕ) : (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2) := sorry

def q024 (n : ℕ) : Prop := (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2)

theorem q025 (n : ℕ) : (IsPrime.FloatLayer.isPrime 2) = (IsPrime.FloatLayer.isPrime 2) := sorry

end RealLayer

end IsPrime
