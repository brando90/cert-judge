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

private def escChar (c : Char) : List Char :=
  if c = '\'' then ['\'', '"', '\'', '"', '\''] else [c]

end ShlexQuote
