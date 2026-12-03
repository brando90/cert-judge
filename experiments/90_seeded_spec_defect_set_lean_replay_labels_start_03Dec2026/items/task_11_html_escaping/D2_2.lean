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

def q005 (s : String) (quote : Bool) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (escape_func s quote = s.foldl (fun acc c => acc ++ encodeChar quote c) "")

theorem q006 (s : String) (quote : Bool) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q005 s quote) := sorry

def q007 (s : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (escape_func ("&" ++ s) true = "&amp;" ++ escape_func s true)

theorem q008 (g : Char → String) (a b : String) (l : List Char) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (l.foldl (fun acc c => acc ++ g c) (a ++ b) = a ++ l.foldl (fun acc c => acc ++ g c) b) := sorry

theorem q009 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q007 s) := sorry

def q010 (s : String) (quote : Bool) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q005 s quote ∧ q007 s)

theorem q011 (s : String) (quote : Bool) (h : q004 s) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q010 s quote) := sorry

theorem q012 (s : String) (quote : Bool) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (escape_imp s quote = escape_func s quote) := sorry

end HtmlEscape
