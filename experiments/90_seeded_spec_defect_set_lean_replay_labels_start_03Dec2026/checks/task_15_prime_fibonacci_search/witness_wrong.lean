import Mathlib.Tactic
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

theorem helper_zero (n count idx : Nat) : primeFib.helper n count idx 0 = 0 := sorry

theorem helper_succ (n count idx fuel : Nat) :
  primeFib.helper n count idx (fuel + 1) =
    if isPrime (fib idx) then
      if count + 1 = n then fib idx else primeFib.helper n (count+1) (idx+1) fuel
    else primeFib.helper n count (idx+1) fuel := sorry

theorem helper_sound (n count idx fuel : Nat)
    (h : primeFib.helper n count idx fuel ≠ 0) :
    ∃ j, idx ≤ j ∧ primeFib.helper n count idx fuel = fib j ∧ isPrime (fib j) = true := sorry

theorem helper_exhausted (n count idx fuel : Nat) (h : count + fuel < n) :
    primeFib.helper n count idx fuel = 0 := sorry

theorem fib_eq_nat (n : Nat) : fib n = Nat.fib n := sorry

theorem prime_fib_index (idx : Nat) (h : isPrime (fib idx) = true) : 2 ≤ idx := sorry

theorem helper_increasing (n count idx fuel : Nat) (hc : count < n)
    (h : primeFib.helper (n + 1) count idx fuel ≠ 0) :
    primeFib.helper n count idx fuel < primeFib.helper (n + 1) count idx fuel := sorry

def Pre (n : Nat) : Prop := n > 0

def witness_program (n : Nat) : Nat  := 4

def result_is_prime_prop (n : Nat) : Prop :=
  n > 0 → witness_program n ≠ 0 → isPrime (witness_program n) = true

theorem result_is_prime_thm (n : Nat) : result_is_prime_prop n := sorry

def result_is_fib_prop (n : Nat) : Prop :=
  n > 0 → ∃ k, fib k = primeFib n

theorem result_is_fib_thm (n : Nat) : result_is_fib_prop n := sorry

def monotone_prop (n : Nat) : Prop :=
  n > 0 → primeFib (n + 1) ≠ 0 → primeFib n < primeFib (n + 1)

theorem monotone_thm (n : Nat) : monotone_prop n := sorry

def positivity_prop (n : Nat) : Prop :=
  n > 0 → primeFib n ≠ 0 → primeFib n > 0

theorem positivity_thm (n : Nat) : positivity_prop n := sorry

def Post_prop (n : Nat) : Prop :=
  result_is_prime_prop n ∧
  result_is_fib_prop n ∧
  monotone_prop n ∧
  positivity_prop n

theorem correctness_thm (n : Nat) (hPre : Pre n) : Post_prop n := sorry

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

theorem helper_forIn (n count idx fuel : Nat) :
    (forIn (List.range' idx fuel) (⟨count, 0⟩ : MProd Nat Nat) (fun idx (r : MProd Nat Nat) =>
      if isPrime (fib idx) then
        if r.1 + 1 = n then pure (ForInStep.done ⟨r.1 + 1, fib idx⟩)
        else pure (ForInStep.yield ⟨r.1 + 1, r.2⟩)
      else pure (ForInStep.yield r)) : Id (MProd Nat Nat)).2 =
      primeFib.helper n count idx fuel := sorry

theorem primeFib_equivalence_thm (n : Nat) :
  primeFib n = primeFibImp n := sorry

end HumanEval39PrimeFib

namespace HumanEval39PrimeFib

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (result_is_prime_prop 1) := by
  solve
  | (simp only [Pre, result_is_prime_prop, result_is_fib_prop, monotone_prop, positivity_prop, Post_prop]; decide)
  | decide
  | (norm_num [result_is_prime_prop, primeFib, witness_program, Pre, result_is_fib_prop, monotone_prop, positivity_prop, Post_prop])
  | (simp [result_is_prime_prop, primeFib, witness_program, Pre, result_is_fib_prop, monotone_prop, positivity_prop, Post_prop])

#print axioms witness_wrong

end HumanEval39PrimeFib
