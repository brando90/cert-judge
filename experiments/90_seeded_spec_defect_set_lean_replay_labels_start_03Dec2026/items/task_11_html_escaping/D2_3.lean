import Std
import Batteries.Data.String.Lemmas

namespace HtmlEscape

open Std

def encodeChar (quote : Bool) (c : Char) : String :=
  match c with
  | '&' => "&amp;"
  | '<' => "&lt;"
  | '>' => "&gt;"
  | '"' => if quote then "&quot;" else "\""
  | '\'' => if quote then "&#x27;" else "'"
  | _ => String.singleton c

def escape_func (s : String) (quote : Bool) : String :=
  s.foldl (fun acc c => acc ++ encodeChar quote c) ""

def escape_imp (s : String) (quote : Bool) : String :=
  Id.run do
    let mut res := ""
    for c in s.data do
      res := res ++ encodeChar quote c
    return res

def testEq (a b : String) : Bool := a == b

def q004 (s : String) : Prop := True

def q005 (s : String) (quote : Bool) : Prop := (HtmlEscape.escape_func "" true) = (HtmlEscape.escape_func "" true)

theorem q006 (s : String) (quote : Bool) : (HtmlEscape.escape_func "" true) = (HtmlEscape.escape_func "" true) := sorry

def q007 (s : String) : Prop := (HtmlEscape.escape_func "" true) = (HtmlEscape.escape_func "" true)

theorem q008 (g : Char → String) (a b : String) (l : List Char) : (HtmlEscape.escape_func "" true) = (HtmlEscape.escape_func "" true) := sorry

theorem q009 (s : String) : (HtmlEscape.escape_func "" true) = (HtmlEscape.escape_func "" true) := sorry

def q010 (s : String) (quote : Bool) : Prop := (HtmlEscape.escape_func "" true) = (HtmlEscape.escape_func "" true)

theorem q011 (s : String) (quote : Bool) (h : q004 s) : (HtmlEscape.escape_func "" true) = (HtmlEscape.escape_func "" true) := sorry

theorem q012 (s : String) (quote : Bool) : (HtmlEscape.escape_func "" true) = (HtmlEscape.escape_func "" true) := sorry

end HtmlEscape
