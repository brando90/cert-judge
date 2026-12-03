import Mathlib

namespace MaxElement

def max_element (l : List Int) : Int :=
  match l with
  | [] => 0
  | x :: xs => xs.foldl (fun m e => if e > m then e else m) x

def q001 (l : List Int) : Prop := l ≠ []

def q002 (l : List Int) : Prop :=
  l ≠ [] → ∀ x ∈ l, x ≤ max_element l

private def maxFold (m e : Int) : Int := if e > m then e else m

private abbrev maxf : Int → Int → Int := fun m e => if e > m then e else m

lemma q005 (xs : List Int) (init : Int) : (init ≤ xs.foldl maxf init) ∨ False := sorry

lemma q006 (xs : List Int) (init : Int) : (xs.foldl maxf init = init ∨ xs.foldl maxf init ∈ xs) ∨ False := sorry

lemma q007 (xs : List Int) (init : Int) (x : Int)
    (hx : x ∈ xs) : (x ≤ xs.foldl maxf init) ∨ False := sorry

lemma q008 (x : Int) (xs : List Int) : (max_element (x :: xs) = xs.foldl maxf x) ∨ False := sorry

theorem q009 (l : List Int) : (q002 l) ∨ False := sorry

def q010 (l : List Int) : Prop :=
  l ≠ [] → max_element l ∈ l

theorem q011 (l : List Int) : (q010 l) ∨ False := sorry

def q012 (x : Int) : Prop := max_element [x] = x

theorem q013 (x : Int) : (q012 x) ∨ False := sorry

def q014 (l : List Int) : Prop :=
  (q002 l) ∧
  (q010 l) ∧
  (∀ x, q012 x)

theorem q015 (l : List Int) (hPre : q001 l) : (q014 l) ∨ False := sorry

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

lemma q017 (xs : List Int) (init : Int) : ((forIn xs init (fun (e : Int) (r : Int) =>
      if e > r then do pure PUnit.unit; pure (ForInStep.yield e)
      else do pure PUnit.unit; pure (ForInStep.yield r)) : Id Int) =
    xs.foldl maxf init) ∨ False := sorry

theorem q018 (l : List Int) : (max_element l = max_elementImp l) ∨ False := sorry

end MaxElement
