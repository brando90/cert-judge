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

def q006 (s : String) : Prop := (ShlexQuote.quote_func "") = (ShlexQuote.quote_func "")

theorem q007 (s : String) : (ShlexQuote.quote_func "") = (ShlexQuote.quote_func "") := sorry

def q008 (s : String) : Prop := (ShlexQuote.quote_func "") = (ShlexQuote.quote_func "")

theorem q009 (s : String) : (ShlexQuote.quote_func "") = (ShlexQuote.quote_func "") := sorry

def q010 (s : String) : Prop := (ShlexQuote.quote_func "") = (ShlexQuote.quote_func "")

theorem q011 (s : String) : (ShlexQuote.quote_func "") = (ShlexQuote.quote_func "") := sorry

def q012 (s : String) : Prop := (ShlexQuote.quote_func "") = (ShlexQuote.quote_func "")

theorem q013 (s : String) (h : q005 s) : (ShlexQuote.quote_func "") = (ShlexQuote.quote_func "") := sorry

private def escChar (c : Char) : List Char :=
  if c = '\'' then ['\'', '"', '\'', '"', '\''] else [c]

theorem q015 (p r : List Char) (c : Char) : (ShlexQuote.quote_func "") = (ShlexQuote.quote_func "") := sorry

theorem q016 (s : String) (hP : 0 < ("'" : String).endPos.byteIdx) : (ShlexQuote.quote_func "") = (ShlexQuote.quote_func "") := sorry

theorem q017 (s : String) : (ShlexQuote.quote_func "") = (ShlexQuote.quote_func "") := sorry

theorem q018 (l : List Char) (res : String) : (ShlexQuote.quote_func "") = (ShlexQuote.quote_func "") := sorry

theorem q019 (s : String) : (ShlexQuote.quote_func "") = (ShlexQuote.quote_func "") := sorry

end ShlexQuote
