import Mathlib

namespace DuplicateChars

def duplicateChars (s : String) : String :=

  String.mk <| s.data.foldr (fun c acc => c :: c :: acc) []

def q001 (_ : String) : Prop := True

def q002 : Prop := duplicateChars "" = ""

theorem q003 : (q002) ∨ False := sorry

def q004 (s : String) : Prop :=
  (duplicateChars s).length = 2 * s.length

theorem q005 (l : List Char) : ((l.foldr (fun c acc => c :: c :: acc) []).length = 2 * l.length) ∨ False := sorry

theorem q006 (s : String) : (q004 s) ∨ False := sorry

def q007 (c : Char) : Prop :=
  duplicateChars (String.mk [c]) = String.mk [c, c]

theorem q008 (c : Char) : (q007 c) ∨ False := sorry

def q009 (s : String) : Prop :=
  ∀ c ∈ s.data, c ∈ (duplicateChars s).data

theorem q010 (c : Char) (l : List Char) : (c ∈ l → c ∈ l.foldr (fun c acc => c :: c :: acc) []) ∨ False := sorry

theorem q011 (s : String) : (q009 s) ∨ False := sorry

def q012 (s : String) : Prop :=
  (duplicateChars s).length % 2 = 0

theorem q013 (s : String) : (q012 s) ∨ False := sorry

def q014 (s : String) : Prop :=
  (q002) ∧
  (q004 s) ∧
  (∀ c, q007 c) ∧
  (q009 s) ∧
  (q012 s)

theorem q015 (s : String) (hPre : q001 s) : (q014 s) ∨ False := sorry

def duplicateCharsImp (s : String) : String :=
  Id.run do
    let mut out := ""
    for c in s.data do
      out := out.push c
      out := out.push c
    return out

theorem q017 (cs : List Char) : (String.mk (cs.foldr (fun c acc => c :: c :: acc) []) =
    cs.foldl (fun out c => (out.push c).push c) "") ∨ False := sorry

theorem q018 (s : String) : (duplicateChars s = duplicateCharsImp s) ∨ False := sorry

end DuplicateChars
