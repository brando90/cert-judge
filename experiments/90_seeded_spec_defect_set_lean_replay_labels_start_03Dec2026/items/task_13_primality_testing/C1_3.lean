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

def q004 : Prop := isPrime 0 = false ∧ isPrime 1 = false ∧ isPrime 2 = true

theorem q005 : ¬ (False ∨ ¬ (q004)) := sorry

def q006 (n : Nat) : Prop := (n > 1 ∧ ∃ d, d > 1 ∧ d < n ∧ n % d = 0) → isPrime n = false

theorem q007 (n s : Nat) : ¬ (False ∨ ¬ (∀ (fuel i : Nat),
    checkDivisors n i s fuel = true → s < i + 6 * fuel →
    ∀ k, i + 6 * k ≤ s → n % (i + 6 * k) ≠ 0 ∧ n % (i + 6 * k + 2) ≠ 0)) := sorry

theorem q008 (n : Nat) (h : isPrime n = true) : ¬ (False ∨ ¬ (Nat.Prime n)) := sorry

theorem q009 (n : Nat) : ¬ (False ∨ ¬ (q006 n)) := sorry

def q010 (n : Nat) : Prop := isPrime n = true ∨ isPrime n = false

theorem q011 (n : Nat) : ¬ (False ∨ ¬ (q010 n)) := sorry

def q012 (n : Nat) : Prop := (n > 2 ∧ n % 2 = 0) → isPrime n = false

theorem q013 (n : Nat) : ¬ (False ∨ ¬ (q012 n)) := sorry

def q014 (n : Nat) : Prop :=
  (q004) ∧
  (q006 n) ∧
  (q010 n) ∧
  (q012 n)

theorem q015 (n : Nat) (hPre : q003 n) : ¬ (False ∨ ¬ (q014 n)) := sorry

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

theorem q017 (n s : Nat) : ¬ (False ∨ ¬ (∀ (l : List Nat) (i : Nat),
    (match (forIn (m := Id) l (⟨none, i⟩ : MProd (Option Bool) Nat) (fun _ r =>
        if r.snd > s then pure (ForInStep.done ⟨none, r.snd⟩)
        else if n % r.snd = 0 ∨ n % (r.snd + 2) = 0 then pure (ForInStep.done ⟨some false, r.snd⟩)
        else pure (ForInStep.yield ⟨none, r.snd + 6⟩))).fst with
      | none => true
      | some a => a) = checkDivisors n i s l.length)) := sorry

theorem q018 (n : Nat) : ¬ (False ∨ ¬ (isPrime n = isPrimeImp n)) := sorry

end FloatLayer

namespace RealLayer

def q019 (n : ℕ) : Prop := Nat.Prime n

def q020 : Prop :=
  ¬ q019 0 ∧ ¬ q019 1 ∧ q019 2

theorem q021 : ¬ (False ∨ ¬ (q020)) := sorry

def q022 (n : ℕ) : Prop :=
  (n > 2 ∧ n % 2 = 0) → ¬ q019 n

theorem q023 (n : ℕ) : ¬ (False ∨ ¬ (q022 n)) := sorry

def q024 (n : ℕ) : Prop :=
  (n > 1 ∧ ∃ d, d > 1 ∧ d < n ∧ n % d = 0) → ¬ q019 n

theorem q025 (n : ℕ) : ¬ (False ∨ ¬ (q024 n)) := sorry

end RealLayer

end IsPrime
