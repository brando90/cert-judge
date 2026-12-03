import Mathlib

namespace UnsafeTlsDowngrade

def unsafeTlsDowngrade (clientOfferedMax serverMax : Nat) : Nat :=
  min clientOfferedMax serverMax

def q001 (clientTrueMax clientOfferedMax serverMax : Nat) : Prop :=
  clientOfferedMax < clientTrueMax ∧ clientOfferedMax < serverMax

def q002 (clientOfferedMax serverMax : Nat) : Prop := True

theorem q003 (clientOfferedMax serverMax : Nat) : True := sorry

def q004 (o1 o2 serverMax : Nat) : Prop := True

theorem q005 (o1 o2 serverMax : Nat) : True := sorry

def q006 : Prop := True

theorem q007 : True := sorry

def q008 (clientTrueMax clientOfferedMax serverMax : Nat) : Prop := True

theorem q009 (clientTrueMax clientOfferedMax serverMax : Nat) : True := sorry

def q010 (clientTrueMax clientOfferedMax serverMax : Nat) : Prop := True

theorem q011
    (clientTrueMax clientOfferedMax serverMax : Nat)
    (hPre : q001 clientTrueMax clientOfferedMax serverMax) : True := sorry

def unsafeTlsDowngradeImp (clientOfferedMax serverMax : Nat) : Nat :=
  Id.run do
    return min clientOfferedMax serverMax

theorem q013
    (clientOfferedMax serverMax : Nat) : True := sorry

end UnsafeTlsDowngrade
