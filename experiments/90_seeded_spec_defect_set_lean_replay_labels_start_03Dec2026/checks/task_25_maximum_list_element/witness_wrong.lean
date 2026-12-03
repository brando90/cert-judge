import Mathlib.Tactic
import Mathlib

namespace MaxElement

def max_element (l : List Int) : Int :=
  match l with
  | [] => 0
  | x :: xs => xs.foldl (fun m e => if e > m then e else m) x

def Pre (l : List Int) : Prop := l ≠ []

def upper_bound_prop (l : List Int) : Prop :=
  l ≠ [] → ∀ x ∈ l, x ≤ max_element l

private def maxFold (m e : Int) : Int := if e > m then e else m

private abbrev maxf : Int → Int → Int := fun m e => if e > m then e else m

lemma foldl_max_ge (xs : List Int) (init : Int) :
    init ≤ xs.foldl maxf init := sorry

lemma foldl_max_mem (xs : List Int) (init : Int) :
    xs.foldl maxf init = init ∨ xs.foldl maxf init ∈ xs := sorry

lemma foldl_max_upper_bound (xs : List Int) (init : Int) (x : Int)
    (hx : x ∈ xs) : x ≤ xs.foldl maxf init := sorry

lemma max_element_eq (x : Int) (xs : List Int) :
    max_element (x :: xs) = xs.foldl maxf x := sorry

theorem upper_bound_thm (l : List Int) : upper_bound_prop l := sorry

def membership_prop (l : List Int) : Prop :=
  l ≠ [] → max_element l ∈ l

theorem membership_thm (l : List Int) : membership_prop l := sorry

def witness_program (l : List Int) : Int  := 0

def single_element_prop (x : Int) : Prop := witness_program [x] = x

theorem single_element_thm (x : Int) : single_element_prop x := sorry

def Post_prop (l : List Int) : Prop :=
  (upper_bound_prop l) ∧
  (membership_prop l) ∧
  (∀ x, single_element_prop x)

theorem correctness_thm (l : List Int) (hPre : Pre l) : Post_prop l := sorry

def max_elementImp (l : List Int) : Int :=
  Id.run do
    match l with
    | [] => return 0
    | x :: xs =>
      let mut m := x
      for e in xs do
        if e > m then
          m := e
      return m

lemma forIn_max (xs : List Int) (init : Int) :
    (forIn xs init (fun (e : Int) (r : Int) =>
      if e > r then do pure PUnit.unit; pure (ForInStep.yield e)
      else do pure PUnit.unit; pure (ForInStep.yield r)) : Id Int) =
    xs.foldl maxf init := sorry

theorem max_element_equivalence_thm (l : List Int) :
  max_element l = max_elementImp l := sorry

end MaxElement

namespace MaxElement

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (single_element_prop 1) := by
  solve
  | (simp only [Pre, upper_bound_prop, membership_prop, single_element_prop, Post_prop]; decide)
  | decide
  | (norm_num [single_element_prop, max_element, witness_program, Pre, upper_bound_prop, membership_prop, Post_prop])
  | (simp [single_element_prop, max_element, witness_program, Pre, upper_bound_prop, membership_prop, Post_prop])

#print axioms witness_wrong

end MaxElement
