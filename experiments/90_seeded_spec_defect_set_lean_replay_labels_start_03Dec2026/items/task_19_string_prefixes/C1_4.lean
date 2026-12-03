import Mathlib

namespace AllPrefixes

def allPrefixes (s : String) : List String :=
  (List.range s.length).map (fun i => s.take (i + 1))

def q001 (s : String) : Prop := True

def q002 : Prop := allPrefixes "" = []

theorem q003 : (q002) ∨ False := sorry

def q004 (s : String) : Prop :=
  (allPrefixes s).length = s.length

theorem q005 (s : String) : (q004 s) ∨ False := sorry

def q006 (s : String) : Prop :=
  s.length > 0 → (allPrefixes s).getLast? = some s

theorem q007 (s : String) : (q006 s) ∨ False := sorry

def q008 (s : String) : Prop :=
  ∀ i, i < (allPrefixes s).length →
    ((allPrefixes s)[i]!).length = i + 1

theorem q009 (s : String) : (q008 s) ∨ False := sorry

def q010 (s : String) : Prop :=
  ∀ p ∈ allPrefixes s, s.startsWith p

theorem q011 (m : List Char) : (∀ (l r l' r' : List Char),
    String.substrEq.loop ⟨l ++ m ++ r⟩ ⟨l' ++ m ++ r'⟩ ⟨String.utf8Len l⟩ ⟨String.utf8Len l'⟩
      ⟨String.utf8Len l + String.utf8Len m⟩ = true) ∨ False := sorry

theorem q012 (s p : String) (t : List Char) (h : s.data = p.data ++ t) : (s.startsWith p = true) ∨ False := sorry

theorem q013 (s : String) : (q010 s) ∨ False := sorry

def q014 (s : String) : Prop :=
  (q002) ∧
  (q004 s) ∧
  (q006 s) ∧
  (q008 s) ∧
  (q010 s)

theorem q015 (s : String) (hPre : q001 s) : (q014 s) ∨ False := sorry

def allPrefixesImp (s : String) : List String :=
  Id.run do
    let mut result : List String := []
    for i in [:s.length] do
      result := result ++ [s.take (i + 1)]
    return result

theorem q017 (s : String) : (allPrefixes s = allPrefixesImp s) ∨ False := sorry

end AllPrefixes
