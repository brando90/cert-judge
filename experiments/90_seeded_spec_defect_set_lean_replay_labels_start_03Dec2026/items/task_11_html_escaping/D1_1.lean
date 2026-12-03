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

def q005 (s : String) (quote : Bool) : Prop :=
  escape_func s quote = s.foldl (fun acc c => acc ++ encodeChar quote c) ""

theorem q006 (s : String) (quote : Bool) : q005 s quote := sorry

def q007 (s : String) : Prop :=
  escape_func ("&" ++ s) true = "&amp;" ++ escape_func s true

theorem q008 (g : Char → String) (a b : String) (l : List Char) :
    l.foldl (fun acc c => acc ++ g c) (a ++ b) = a ++ l.foldl (fun acc c => acc ++ g c) b := sorry

theorem q009 (s : String) : q007 s := sorry

def q010 (s : String) (quote : Bool) : Prop :=
  q005 s quote ∧ q007 s

theorem q011 (s : String) (quote : Bool) (h : q004 s) :
  q010 s quote := sorry

theorem q012 (s : String) (quote : Bool) :
  escape_imp s quote = escape_func s quote := sorry


axiom q800 : Nat
axiom q801 : q800 ≤ 0
axiom q802 : 1 ≤ q800

end HtmlEscape
