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

def q005 (s : String) : Prop := True

def q006 (s : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (!s.isEmpty ∧ isSafeString s → quote_func s = s)

theorem q007 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q006 s) := sorry

def q008 (s : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (s.isEmpty → quote_func s = "''")

theorem q009 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q008 s) := sorry

def q010 (s : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (!s.isEmpty ∧ !isSafeString s →
    quote_func s = "'" ++ s.replace "'" "'\"'\"'" ++ "'")

theorem q011 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q010 s) := sorry

def q012 (s : String) : Prop := ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q006 s ∧ q008 s ∧ q010 s)

theorem q013 (s : String) (h : q005 s) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (q012 s) := sorry

private def escChar (c : Char) : List Char :=
  if c = '\'' then ['\'', '"', '\'', '"', '\''] else [c]

theorem q015 (p r : List Char) (c : Char) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (String.substrEq ⟨p ++ c :: r⟩ ⟨String.utf8Len p⟩ "'" 0 1 = (c == '\'')) := sorry

theorem q016 (s : String) (hP : 0 < ("'" : String).endPos.byteIdx) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (∀ (l2 m k : List Char) (acc : String) (accStop pos : String.Pos),
      s = ⟨m ++ k ++ l2⟩ → accStop = ⟨String.utf8Len m⟩ →
      pos = ⟨String.utf8Len m + String.utf8Len k⟩ →
      String.replace.loop s "'" "'\"'\"'" hP acc accStop pos =
        acc ++ ⟨k⟩ ++ ⟨l2.flatMap escChar⟩) := sorry

theorem q017 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (s.replace "'" "'\"'\"'" = ⟨s.data.flatMap escChar⟩) := sorry

theorem q018 (l : List Char) (res : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → ((forIn l res fun c r =>
      if (c == '\'') = true then do
        pure PUnit.unit
        pure (ForInStep.yield (r ++ "'\"'\"'"))
      else do
        pure PUnit.unit
        pure (ForInStep.yield (r.push c)) : Id String) =
    res ++ ⟨l.flatMap escChar⟩) := sorry

theorem q019 (s : String) : ∀ (xs0 : List Nat), xs0.length + 1 = 0 → (quote_imp s = quote_func s) := sorry

end ShlexQuote
