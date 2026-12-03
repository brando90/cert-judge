import Mathlib

namespace AllPrefixes

def allPrefixes (s : String) : List String :=
  (List.range s.length).map (fun i => s.take (i + 1))

def q001 (s : String) : Prop := True

def q002 : Prop := allPrefixes "" = []

theorem q003 : ¬ (False ∨ ¬ (q002)) := sorry

def q004 (s : String) : Prop :=
  (allPrefixes s).length = s.length

theorem q005 (s : String) : ¬ (False ∨ ¬ (q004 s)) := sorry

def q006 (s : String) : Prop :=
  s.length > 0 → (allPrefixes s).getLast? = some s

theorem q007 (s : String) : ¬ (False ∨ ¬ (q006 s)) := sorry

def q008 (s : String) : Prop :=
  ∀ i, i < (allPrefixes s).length →
    ((allPrefixes s)[i]!).length = i + 1

theorem q009 (s : String) : ¬ (False ∨ ¬ (q008 s)) := sorry

def q010 (s : String) : Prop :=
  ∀ p ∈ allPrefixes s, s.startsWith p

theorem q011 (m : List Char) : ¬ (False ∨ ¬ (∀ (l r l' r' : List Char),
    String.substrEq.loop ⟨l ++ m ++ r⟩ ⟨l' ++ m ++ r'⟩ ⟨String.utf8Len l⟩ ⟨String.utf8Len l'⟩
      ⟨String.utf8Len l + String.utf8Len m⟩ = true)) := sorry

theorem q012 (s p : String) (t : List Char) (h : s.data = p.data ++ t) : ¬ (False ∨ ¬ (s.startsWith p = true)) := sorry

theorem q013 (s : String) : ¬ (False ∨ ¬ (q010 s)) := sorry

def q014 (s : String) : Prop :=
  (q002) ∧
  (q004 s) ∧
  (q006 s) ∧
  (q008 s) ∧
  (q010 s)

theorem q015 (s : String) (hPre : q001 s) : ¬ (False ∨ ¬ (q014 s)) := sorry

def allPrefixesImp (s : String) : List String :=
  Id.run do
    let mut result : List String := []
    for i in [:s.length] do
      result := result ++ [s.take (i + 1)]
    return result

theorem q017 (s : String) : ¬ (False ∨ ¬ (allPrefixes s = allPrefixesImp s)) := sorry

end AllPrefixes
