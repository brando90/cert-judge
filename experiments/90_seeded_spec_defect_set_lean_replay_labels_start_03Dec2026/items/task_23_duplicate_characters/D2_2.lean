import Mathlib

namespace DuplicateChars

def duplicateChars (s : String) : String :=

  String.mk <| s.data.foldr (fun c acc => c :: c :: acc) []

def q001 (_ : String) : Prop := True

def q002 : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (duplicateChars "" = "")

theorem q003 : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q002) := sorry

def q004 (s : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((duplicateChars s).length = 2 * s.length)

theorem q005 (l : List Char) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((l.foldr (fun c acc => c :: c :: acc) []).length = 2 * l.length) := sorry

theorem q006 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q004 s) := sorry

def q007 (c : Char) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (duplicateChars (String.mk [c]) = String.mk [c, c])

theorem q008 (c : Char) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q007 c) := sorry

def q009 (s : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ c ∈ s.data, c ∈ (duplicateChars s).data)

theorem q010 (c : Char) (l : List Char) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (c ∈ l → c ∈ l.foldr (fun c acc => c :: c :: acc) []) := sorry

theorem q011 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q009 s) := sorry

def q012 (s : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((duplicateChars s).length % 2 = 0)

theorem q013 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q012 s) := sorry

def q014 (s : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((q002) ∧
  (q004 s) ∧
  (∀ c, q007 c) ∧
  (q009 s) ∧
  (q012 s))

theorem q015 (s : String) (hPre : q001 s) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q014 s) := sorry

def duplicateCharsImp (s : String) : String :=
  Id.run do
    let mut out := ""
    for c in s.data do
      out := out.push c
      out := out.push c
    return out

theorem q017 (cs : List Char) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (String.mk (cs.foldr (fun c acc => c :: c :: acc) []) =
    cs.foldl (fun out c => (out.push c).push c) "") := sorry

theorem q018 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (duplicateChars s = duplicateCharsImp s) := sorry

end DuplicateChars
