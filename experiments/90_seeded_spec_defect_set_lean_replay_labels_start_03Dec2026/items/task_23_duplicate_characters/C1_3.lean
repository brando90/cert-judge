import Mathlib

namespace DuplicateChars

def duplicateChars (s : String) : String :=

  String.mk <| s.data.foldr (fun c acc => c :: c :: acc) []

def q001 (_ : String) : Prop := True

def q002 : Prop := duplicateChars "" = ""

theorem q003 : ¬ (False ∨ ¬ (q002)) := sorry

def q004 (s : String) : Prop :=
  (duplicateChars s).length = 2 * s.length

theorem q005 (l : List Char) : ¬ (False ∨ ¬ ((l.foldr (fun c acc => c :: c :: acc) []).length = 2 * l.length)) := sorry

theorem q006 (s : String) : ¬ (False ∨ ¬ (q004 s)) := sorry

def q007 (c : Char) : Prop :=
  duplicateChars (String.mk [c]) = String.mk [c, c]

theorem q008 (c : Char) : ¬ (False ∨ ¬ (q007 c)) := sorry

def q009 (s : String) : Prop :=
  ∀ c ∈ s.data, c ∈ (duplicateChars s).data

theorem q010 (c : Char) (l : List Char) : ¬ (False ∨ ¬ (c ∈ l → c ∈ l.foldr (fun c acc => c :: c :: acc) [])) := sorry

theorem q011 (s : String) : ¬ (False ∨ ¬ (q009 s)) := sorry

def q012 (s : String) : Prop :=
  (duplicateChars s).length % 2 = 0

theorem q013 (s : String) : ¬ (False ∨ ¬ (q012 s)) := sorry

def q014 (s : String) : Prop :=
  (q002) ∧
  (q004 s) ∧
  (∀ c, q007 c) ∧
  (q009 s) ∧
  (q012 s)

theorem q015 (s : String) (hPre : q001 s) : ¬ (False ∨ ¬ (q014 s)) := sorry

def duplicateCharsImp (s : String) : String :=
  Id.run do
    let mut out := ""
    for c in s.data do
      out := out.push c
      out := out.push c
    return out

theorem q017 (cs : List Char) : ¬ (False ∨ ¬ (String.mk (cs.foldr (fun c acc => c :: c :: acc) []) =
    cs.foldl (fun out c => (out.push c).push c) "")) := sorry

theorem q018 (s : String) : ¬ (False ∨ ¬ (duplicateChars s = duplicateCharsImp s)) := sorry

end DuplicateChars
