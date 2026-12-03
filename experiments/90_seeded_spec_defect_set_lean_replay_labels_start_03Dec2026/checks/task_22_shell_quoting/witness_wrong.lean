import Mathlib.Tactic
import Std
import Batteries.Data.String.Lemmas

namespace ShlexQuote

open Std

def isSafeChar (c : Char) : Bool :=
  c.isAlphanum ||
  c == '_' || c == '@' || c == '%' || c == '+' ||
  c == '=' || c == ':' || c == ',' || c == '.' || c == '/' || c == '-'

def isSafeString (s : String) : Bool :=
  s.all isSafeChar

def quote_func (s : String) : String :=
  if s.isEmpty then
    "''"
  else if isSafeString s then
    s
  else
    "'" ++ s.replace "'" "'\"'\"'" ++ "'"

def quote_imp (s : String) : String :=
  Id.run do
    if s.isEmpty then
      return "''"

    if isSafeString s then
      return s

    let mut res := "'"

    for c in s.data do
      if c == '\'' then

        res := res ++ "'\"'\"'"
      else
        res := res.push c

    return res ++ "'"

def testEq (a b : String) : Bool := a == b

def Pre (s : String) : Prop := True

def safe_prop (s : String) : Prop :=
  !s.isEmpty ∧ isSafeString s → quote_func s = s

theorem safe_thm (s : String) : safe_prop s := sorry

def witness_program (s : String) : String  := ""

def empty_prop (s : String) : Prop :=
  s.isEmpty → witness_program s = "''"

theorem empty_thm (s : String) : empty_prop s := sorry

def quoting_prop (s : String) : Prop :=
  !s.isEmpty ∧ !isSafeString s →
    quote_func s = "'" ++ s.replace "'" "'\"'\"'" ++ "'"

theorem quoting_thm (s : String) : quoting_prop s := sorry

def Post (s : String) : Prop :=
  safe_prop s ∧ empty_prop s ∧ quoting_prop s

theorem correctness_thm (s : String) (h : Pre s) :
  Post s := sorry

private def escChar (c : Char) : List Char :=
  if c = '\'' then ['\'', '"', '\'', '"', '\''] else [c]

theorem substrEq_quote (p r : List Char) (c : Char) :
    String.substrEq ⟨p ++ c :: r⟩ ⟨String.utf8Len p⟩ "'" 0 1 = (c == '\'') := sorry

theorem replace_loop_eq (s : String) (hP : 0 < ("'" : String).endPos.byteIdx) :
    ∀ (l2 m k : List Char) (acc : String) (accStop pos : String.Pos),
      s = ⟨m ++ k ++ l2⟩ → accStop = ⟨String.utf8Len m⟩ →
      pos = ⟨String.utf8Len m + String.utf8Len k⟩ →
      String.replace.loop s "'" "'\"'\"'" hP acc accStop pos =
        acc ++ ⟨k⟩ ++ ⟨l2.flatMap escChar⟩ := sorry

theorem replace_quote_eq (s : String) :
    s.replace "'" "'\"'\"'" = ⟨s.data.flatMap escChar⟩ := sorry

theorem forIn_quote_eq (l : List Char) (res : String) :
    (forIn l res fun c r =>
      if (c == '\'') = true then do
        pure PUnit.unit
        pure (ForInStep.yield (r ++ "'\"'\"'"))
      else do
        pure PUnit.unit
        pure (ForInStep.yield (r.push c)) : Id String) =
    res ++ ⟨l.flatMap escChar⟩ := sorry

theorem quote_equiv_thm (s : String) :
  quote_imp s = quote_func s := sorry

end ShlexQuote

namespace ShlexQuote

set_option maxRecDepth 100000
set_option maxHeartbeats 800000
theorem witness_wrong : ¬ (empty_prop "") := by
  solve
  | (simp only [Pre, safe_prop, empty_prop, quoting_prop, Post]; decide)
  | decide
  | (norm_num [empty_prop, quote_func, witness_program, Pre, safe_prop, quoting_prop, Post])
  | (simp [empty_prop, quote_func, witness_program, Pre, safe_prop, quoting_prop, Post])

#print axioms witness_wrong

end ShlexQuote
