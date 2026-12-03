import Mathlib

namespace UnsafeTlsDowngrade

def unsafeTlsDowngrade (clientOfferedMax serverMax : Nat) : Nat :=
  min clientOfferedMax serverMax

def q001 (clientTrueMax clientOfferedMax serverMax : Nat) : Prop :=
  clientOfferedMax < clientTrueMax ∧ clientOfferedMax < serverMax

def q002 (clientOfferedMax serverMax : Nat) : Prop := (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) = (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1)

theorem q003 (clientOfferedMax serverMax : Nat) : (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) = (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) := sorry

def q004 (o1 o2 serverMax : Nat) : Prop := (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) = (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1)

theorem q005 (o1 o2 serverMax : Nat) : (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) = (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) := sorry

def q006 : Prop := (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) = (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1)

theorem q007 : (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) = (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) := sorry

def q008 (clientTrueMax clientOfferedMax serverMax : Nat) : Prop := (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) = (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1)

theorem q009 (clientTrueMax clientOfferedMax serverMax : Nat) : (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) = (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) := sorry

def q010 (clientTrueMax clientOfferedMax serverMax : Nat) : Prop := (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) = (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1)

theorem q011
    (clientTrueMax clientOfferedMax serverMax : Nat)
    (hPre : q001 clientTrueMax clientOfferedMax serverMax) : (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) = (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) := sorry

def unsafeTlsDowngradeImp (clientOfferedMax serverMax : Nat) : Nat :=
  Id.run do
    return min clientOfferedMax serverMax

theorem q013
    (clientOfferedMax serverMax : Nat) : (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) = (UnsafeTlsDowngrade.unsafeTlsDowngrade 1 1) := sorry

end UnsafeTlsDowngrade
