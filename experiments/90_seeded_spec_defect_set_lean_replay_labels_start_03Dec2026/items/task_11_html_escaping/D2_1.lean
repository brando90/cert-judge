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

def q005 (s : String) (quote : Bool) : Prop := True

theorem q006 (s : String) (quote : Bool) : True := sorry

def q007 (s : String) : Prop := True

theorem q008 (g : Char → String) (a b : String) (l : List Char) : True := sorry

theorem q009 (s : String) : True := sorry

def q010 (s : String) (quote : Bool) : Prop := True

theorem q011 (s : String) (quote : Bool) (h : q004 s) : True := sorry

theorem q012 (s : String) (quote : Bool) : True := sorry

end HtmlEscape
