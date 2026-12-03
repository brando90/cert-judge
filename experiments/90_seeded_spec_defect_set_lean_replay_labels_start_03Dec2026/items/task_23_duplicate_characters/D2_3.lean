import Mathlib

namespace DuplicateChars

def duplicateChars (s : String) : String :=

  String.mk <| s.data.foldr (fun c acc => c :: c :: acc) []

def q001 (_ : String) : Prop := True

def q002 : Prop := (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a")

theorem q003 : (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a") := sorry

def q004 (s : String) : Prop := (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a")

theorem q005 (l : List Char) : (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a") := sorry

theorem q006 (s : String) : (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a") := sorry

def q007 (c : Char) : Prop := (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a")

theorem q008 (c : Char) : (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a") := sorry

def q009 (s : String) : Prop := (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a")

theorem q010 (c : Char) (l : List Char) : (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a") := sorry

theorem q011 (s : String) : (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a") := sorry

def q012 (s : String) : Prop := (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a")

theorem q013 (s : String) : (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a") := sorry

def q014 (s : String) : Prop := (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a")

theorem q015 (s : String) (hPre : q001 s) : (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a") := sorry

def duplicateCharsImp (s : String) : String :=
  Id.run do
    let mut out := ""
    for c in s.data do
      out := out.push c
      out := out.push c
    return out

theorem q017 (cs : List Char) : (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a") := sorry

theorem q018 (s : String) : (DuplicateChars.duplicateChars "a") = (DuplicateChars.duplicateChars "a") := sorry

end DuplicateChars
