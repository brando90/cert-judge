import Mathlib

namespace MaxElement

def max_element (l : List Int) : Int :=
  match l with
  | [] => 0
  | x :: xs => xs.foldl (fun m e => if e > m then e else m) x

def q001 (l : List Int) : Prop := l ≠ []

def q002 (l : List Int) : Prop := True

private def maxFold (m e : Int) : Int := if e > m then e else m

private abbrev maxf : Int → Int → Int := fun m e => if e > m then e else m

lemma q005 (xs : List Int) (init : Int) : True := sorry

lemma q006 (xs : List Int) (init : Int) : True := sorry

lemma q007 (xs : List Int) (init : Int) (x : Int)
    (hx : x ∈ xs) : True := sorry

lemma q008 (x : Int) (xs : List Int) : True := sorry

theorem q009 (l : List Int) : True := sorry

def q010 (l : List Int) : Prop := True

theorem q011 (l : List Int) : True := sorry

def q012 (x : Int) : Prop := True

theorem q013 (x : Int) : True := sorry

def q014 (l : List Int) : Prop := True

theorem q015 (l : List Int) (hPre : q001 l) : True := sorry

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

lemma q017 (xs : List Int) (init : Int) : True := sorry

theorem q018 (l : List Int) : True := sorry

end MaxElement
