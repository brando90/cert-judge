import Mathlib.Tactic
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

def Pre (s : String) : Prop := True

def witness_program (s : String) (quote : Bool) : String  := ""

def replacement_prop (s : String) (quote : Bool) : Prop :=
  witness_program s quote = s.foldl (fun acc c => acc ++ encodeChar quote c) ""

theorem replacement_thm (s : String) (quote : Bool) : replacement_prop s quote := sorry

def ordering_prop (s : String) : Prop :=
  escape_func ("&" ++ s) true = "&amp;" ++ escape_func s true

theorem foldl_append_init (g : Char → String) (a b : String) (l : List Char) :
    l.foldl (fun acc c => acc ++ g c) (a ++ b) = a ++ l.foldl (fun acc c => acc ++ g c) b := sorry

theorem ordering_thm (s : String) : ordering_prop s := sorry

def Post (s : String) (quote : Bool) : Prop :=
  replacement_prop s quote ∧ ordering_prop s

theorem correctness_thm (s : String) (quote : Bool) (h : Pre s) :
  Post s quote := sorry

theorem escape_equiv_thm (s : String) (quote : Bool) :
  escape_imp s quote = escape_func s quote := sorry

end HtmlEscape

namespace HtmlEscape

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (replacement_prop "&" true) := by
  solve
  | (simp only [Pre, replacement_prop, ordering_prop, Post]; decide)
  | decide
  | (norm_num [replacement_prop, escape_func, witness_program, Pre, ordering_prop, Post])
  | (simp [replacement_prop, escape_func, witness_program, Pre, ordering_prop, Post])

#print axioms witness_wrong

end HtmlEscape
