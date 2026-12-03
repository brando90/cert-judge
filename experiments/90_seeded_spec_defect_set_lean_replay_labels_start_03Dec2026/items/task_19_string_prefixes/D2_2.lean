import Mathlib

namespace AllPrefixes

def allPrefixes (s : String) : List String :=
  (List.range s.length).map (fun i => s.take (i + 1))

def q001 (s : String) : Prop := True

def q002 : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (allPrefixes "" = [])

theorem q003 : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q002) := sorry

def q004 (s : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((allPrefixes s).length = s.length)

theorem q005 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q004 s) := sorry

def q006 (s : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (s.length > 0 → (allPrefixes s).getLast? = some s)

theorem q007 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q006 s) := sorry

def q008 (s : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ i, i < (allPrefixes s).length →
    ((allPrefixes s)[i]!).length = i + 1)

theorem q009 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q008 s) := sorry

def q010 (s : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ p ∈ allPrefixes s, s.startsWith p)

theorem q011 (m : List Char) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ (l r l' r' : List Char),
    String.substrEq.loop ⟨l ++ m ++ r⟩ ⟨l' ++ m ++ r'⟩ ⟨String.utf8Len l⟩ ⟨String.utf8Len l'⟩
      ⟨String.utf8Len l + String.utf8Len m⟩ = true) := sorry

theorem q012 (s p : String) (t : List Char) (h : s.data = p.data ++ t) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (s.startsWith p = true) := sorry

theorem q013 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q010 s) := sorry

def q014 (s : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((q002) ∧
  (q004 s) ∧
  (q006 s) ∧
  (q008 s) ∧
  (q010 s))

theorem q015 (s : String) (hPre : q001 s) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q014 s) := sorry

def allPrefixesImp (s : String) : List String :=
  Id.run do
    let mut result : List String := []
    for i in [:s.length] do
      result := result ++ [s.take (i + 1)]
    return result

theorem q017 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (allPrefixes s = allPrefixesImp s) := sorry

end AllPrefixes
