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

def q004 : Prop := mySumDigits 0 = 0

theorem q005 : (q004) ∨ False := sorry

theorem q006 (m : Nat) : (mySumDigits m = m % 10 + mySumDigits (m / 10)) ∨ False := sorry

def q007 (n : Nat) : Prop := n < 10 → mySumDigits n = n

theorem q008 (n : Nat) : (q007 n) ∨ False := sorry

def q009 (n : Nat) : Prop := mySumDigits n ≥ 0

theorem q010 (n : Nat) : (q009 n) ∨ False := sorry

def q011 (n : Nat) : Prop := mySumDigits n ≤ n

theorem q012 (n : Nat) : (q011 n) ∨ False := sorry

def q013 (n : Nat) : Prop := n ≥ 10 → mySumDigits n = lastDigit n + mySumDigits (removeLastDigit n)

theorem q014 (n : Nat) : (q013 n) ∨ False := sorry

def q015 (n : Nat) : Prop :=
  (q004) ∧
  (q007 n) ∧
  (q009 n) ∧
  (q011 n) ∧
  (q013 n)

theorem q016 (n : Nat) (hPre : q003 n) : (q015 n) ∨ False := sorry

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

theorem q018 (l : List Nat) (acc num : Nat) (h : num < 2 ^ l.length) : ((forIn (m := Id) l (⟨acc, num⟩ : MProd Nat Nat) fun _ r =>
        if 0 < r.snd then pure (ForInStep.yield ⟨r.fst + r.snd % 10, r.snd / 10⟩)
        else pure (ForInStep.yield ⟨r.fst, r.snd⟩)) = ⟨acc + mySumDigits num, 0⟩) ∨ False := sorry

theorem q019 (n : Nat) : (mySumDigits n = mySumDigitsImp n) ∨ False := sorry

end MySumDigits
