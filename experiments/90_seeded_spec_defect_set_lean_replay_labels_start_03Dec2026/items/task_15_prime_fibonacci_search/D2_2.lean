import Mathlib

namespace HumanEval39PrimeFib

def isPrime (p : Nat) : Bool :=
  if p < 2 then false
  else
    let rec loop (k : Nat) (fuel : Nat) : Bool :=
      if fuel = 0 then true
      else if k * k > p then true
      else if p % k = 0 then false
      else loop (k + 1) (fuel - 1)
    loop 2 p

def fib : Nat → Nat
  | 0 => 0
  | 1 => 1
  | n + 2 => fib (n + 1) + fib n

def primeFib (n : Nat) : Nat :=
  let rec helper (count : Nat) (idx : Nat) (fuel : Nat) : Nat :=
    if fuel = 0 then 0
    else
      let f := fib idx
      if isPrime f then
        if count + 1 = n then f
        else helper (count + 1) (idx + 1) fuel.pred
      else helper count (idx + 1) fuel.pred
  helper 0 0 10000

theorem q003 (n count idx : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (primeFib.helper n count idx 0 = 0) := sorry

theorem q004 (n count idx fuel : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (primeFib.helper n count idx (fuel + 1) =
    if isPrime (fib idx) then
      if count + 1 = n then fib idx else primeFib.helper n (count+1) (idx+1) fuel
    else primeFib.helper n count (idx+1) fuel) := sorry

theorem q005 (n count idx fuel : Nat)
    (h : primeFib.helper n count idx fuel ≠ 0) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∃ j, idx ≤ j ∧ primeFib.helper n count idx fuel = fib j ∧ isPrime (fib j) = true) := sorry

theorem q006 (n count idx fuel : Nat) (h : count + fuel < n) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (primeFib.helper n count idx fuel = 0) := sorry

theorem q007 (n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (fib n = Nat.fib n) := sorry

theorem q008 (idx : Nat) (h : isPrime (fib idx) = true) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (2 ≤ idx) := sorry

theorem q009 (n count idx fuel : Nat) (hc : count < n)
    (h : primeFib.helper (n + 1) count idx fuel ≠ 0) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (primeFib.helper n count idx fuel < primeFib.helper (n + 1) count idx fuel) := sorry

def q010 (n : Nat) : Prop := n > 0

def q011 (n : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (n > 0 → primeFib n ≠ 0 → isPrime (primeFib n) = true)

theorem q012 (n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q011 n) := sorry

def q013 (n : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (n > 0 → ∃ k, fib k = primeFib n)

theorem q014 (n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q013 n) := sorry

def q015 (n : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (n > 0 → primeFib (n + 1) ≠ 0 → primeFib n < primeFib (n + 1))

theorem q016 (n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q015 n) := sorry

def q017 (n : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (n > 0 → primeFib n ≠ 0 → primeFib n > 0)

theorem q018 (n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q017 n) := sorry

def q019 (n : Nat) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q011 n ∧
  q013 n ∧
  q015 n ∧
  q017 n)

theorem q020 (n : Nat) (hPre : q010 n) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q019 n) := sorry

def primeFibImp (n : Nat) : Nat :=
  Id.run do
    let mut count := 0
    let mut result := 0
    for idx in [:10000] do
      let f := fib idx
      if isPrime f then
        count := count + 1
        if count = n then
          result := f
          break
    return result

theorem q022 (n count idx fuel : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((forIn (List.range' idx fuel) (⟨count, 0⟩ : MProd Nat Nat) (fun idx (r : MProd Nat Nat) =>
      if isPrime (fib idx) then
        if r.1 + 1 = n then pure (ForInStep.done ⟨r.1 + 1, fib idx⟩)
        else pure (ForInStep.yield ⟨r.1 + 1, r.2⟩)
      else pure (ForInStep.yield r)) : Id (MProd Nat Nat)).2 =
      primeFib.helper n count idx fuel) := sorry

theorem q023 (n : Nat) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (primeFib n = primeFibImp n) := sorry

end HumanEval39PrimeFib
