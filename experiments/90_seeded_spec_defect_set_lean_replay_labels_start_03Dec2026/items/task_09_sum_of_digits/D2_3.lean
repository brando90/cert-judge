import Mathlib

namespace MySumDigits

def lastDigit (n : Nat) : Nat := n % 10

def removeLastDigit (n : Nat) : Nat := n / 10

def mySumDigits (n : Nat) : Nat :=
  match n with
  | 0 => 0
  | n + 1 =>
    if n + 1 < 10 then
      n + 1
    else
      lastDigit (n + 1) + mySumDigits (removeLastDigit (n + 1))
termination_by n
decreasing_by
  simp only [removeLastDigit]
  exact Nat.div_lt_self (by omega) (by norm_num)

def q003 (n : Nat) : Prop := True

def q004 : Prop := (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0)

theorem q005 : (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0) := sorry

theorem q006 (m : Nat) : (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0) := sorry

def q007 (n : Nat) : Prop := (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0)

theorem q008 (n : Nat) : (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0) := sorry

def q009 (n : Nat) : Prop := (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0)

theorem q010 (n : Nat) : (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0) := sorry

def q011 (n : Nat) : Prop := (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0)

theorem q012 (n : Nat) : (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0) := sorry

def q013 (n : Nat) : Prop := (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0)

theorem q014 (n : Nat) : (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0) := sorry

def q015 (n : Nat) : Prop := (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0)

theorem q016 (n : Nat) (hPre : q003 n) : (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0) := sorry

def mySumDigitsImp (n : Nat) : Nat :=
  Id.run do
    if n = 0 then
      return 0
    let mut acc := 0
    let mut num := n
    for _ in [0:n.log2 + 1] do
      if num > 0 then
        acc := acc + (num % 10)
        num := num / 10
    return acc

theorem q018 (l : List Nat) (acc num : Nat) (h : num < 2 ^ l.length) : (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0) := sorry

theorem q019 (n : Nat) : (MySumDigits.mySumDigits 0) = (MySumDigits.mySumDigits 0) := sorry

end MySumDigits
