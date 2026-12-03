import Mathlib.Tactic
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

def Pre (n : Nat) : Prop := True

def witness_program (n : Nat) : Bool  := false

def base_cases_prop : Prop := witness_program 0 = false ∧ witness_program 1 = false ∧ witness_program 2 = true

theorem base_cases_thm : base_cases_prop := sorry

def composite_prop (n : Nat) : Prop := (n > 1 ∧ ∃ d, d > 1 ∧ d < n ∧ n % d = 0) → isPrime n = false

theorem checkDivisors_sound (n s : Nat) : ∀ (fuel i : Nat),
    checkDivisors n i s fuel = true → s < i + 6 * fuel →
    ∀ k, i + 6 * k ≤ s → n % (i + 6 * k) ≠ 0 ∧ n % (i + 6 * k + 2) ≠ 0 := sorry

theorem isPrime_sound (n : Nat) (h : isPrime n = true) : Nat.Prime n := sorry

theorem composite_thm (n : Nat) : composite_prop n := sorry

def boolean_result_prop (n : Nat) : Prop := isPrime n = true ∨ isPrime n = false

theorem boolean_result_thm (n : Nat) : boolean_result_prop n := sorry

def even_non_prime_prop (n : Nat) : Prop := (n > 2 ∧ n % 2 = 0) → isPrime n = false

theorem even_non_prime_thm (n : Nat) : even_non_prime_prop n := sorry

def Post_prop (n : Nat) : Prop :=
  (base_cases_prop) ∧
  (composite_prop n) ∧
  (boolean_result_prop n) ∧
  (even_non_prime_prop n)

theorem correctness_thm (n : Nat) (hPre : Pre n) : Post_prop n := sorry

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

theorem loop_eq (n s : Nat) : ∀ (l : List Nat) (i : Nat),
    (match (forIn (m := Id) l (⟨none, i⟩ : MProd (Option Bool) Nat) (fun _ r =>
        if r.snd > s then pure (ForInStep.done ⟨none, r.snd⟩)
        else if n % r.snd = 0 ∨ n % (r.snd + 2) = 0 then pure (ForInStep.done ⟨some false, r.snd⟩)
        else pure (ForInStep.yield ⟨none, r.snd + 6⟩))).fst with
      | none => true
      | some a => a) = checkDivisors n i s l.length := sorry

theorem isPrime_equivalence_thm (n : Nat) :
  isPrime n = isPrimeImp n := sorry

end FloatLayer

namespace RealLayer

def isPrime_spec (n : ℕ) : Prop := Nat.Prime n

def base_cases_spec_prop : Prop :=
  ¬ isPrime_spec 0 ∧ ¬ isPrime_spec 1 ∧ isPrime_spec 2

theorem base_cases_spec_thm : base_cases_spec_prop := sorry

def even_non_prime_spec_prop (n : ℕ) : Prop :=
  (n > 2 ∧ n % 2 = 0) → ¬ isPrime_spec n

theorem even_non_prime_spec_thm (n : ℕ) : even_non_prime_spec_prop n := sorry

def composite_spec_prop (n : ℕ) : Prop :=
  (n > 1 ∧ ∃ d, d > 1 ∧ d < n ∧ n % d = 0) → ¬ isPrime_spec n

theorem composite_spec_thm (n : ℕ) : composite_spec_prop n := sorry

end RealLayer

end IsPrime

namespace IsPrime.FloatLayer

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (base_cases_prop) := by
  solve
  | (simp only [Pre, base_cases_prop, composite_prop, boolean_result_prop, even_non_prime_prop, Post_prop]; decide)
  | decide
  | (norm_num [base_cases_prop, isPrime, witness_program, Pre, composite_prop, boolean_result_prop, even_non_prime_prop, Post_prop])
  | (simp [base_cases_prop, isPrime, witness_program, Pre, composite_prop, boolean_result_prop, even_non_prime_prop, Post_prop])

#print axioms witness_wrong

end IsPrime.FloatLayer
