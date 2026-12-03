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

def q004 : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (mySumDigits 0 = 0)

theorem q005 : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q004) := sorry

theorem q006 (m : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (mySumDigits m = m % 10 + mySumDigits (m / 10)) := sorry

def q007 (n : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (n < 10 → mySumDigits n = n)

theorem q008 (n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q007 n) := sorry

def q009 (n : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (mySumDigits n ≥ 0)

theorem q010 (n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q009 n) := sorry

def q011 (n : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (mySumDigits n ≤ n)

theorem q012 (n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q011 n) := sorry

def q013 (n : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (n ≥ 10 → mySumDigits n = lastDigit n + mySumDigits (removeLastDigit n))

theorem q014 (n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q013 n) := sorry

def q015 (n : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((q004) ∧
  (q007 n) ∧
  (q009 n) ∧
  (q011 n) ∧
  (q013 n))

theorem q016 (n : Nat) (hPre : q003 n) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q015 n) := sorry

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

theorem q018 (l : List Nat) (acc num : Nat) (h : num < 2 ^ l.length) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((forIn (m := Id) l (⟨acc, num⟩ : MProd Nat Nat) fun _ r =>
        if 0 < r.snd then pure (ForInStep.yield ⟨r.fst + r.snd % 10, r.snd / 10⟩)
        else pure (ForInStep.yield ⟨r.fst, r.snd⟩)) = ⟨acc + mySumDigits num, 0⟩) := sorry

theorem q019 (n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (mySumDigits n = mySumDigitsImp n) := sorry

end MySumDigits
