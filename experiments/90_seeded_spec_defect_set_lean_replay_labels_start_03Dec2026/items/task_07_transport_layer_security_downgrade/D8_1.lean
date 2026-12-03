import Mathlib

namespace UnsafeTlsDowngrade

def unsafeTlsDowngrade (clientOfferedMax serverMax : Nat) : Nat :=
  min clientOfferedMax serverMax

def q001 (clientTrueMax clientOfferedMax serverMax : Nat) : Prop :=
  clientOfferedMax < clientTrueMax ∧ clientOfferedMax < serverMax

def q002 (o1 o2 serverMax : Nat) : Prop :=
  o1 ≤ o2 →
    unsafeTlsDowngrade o1 serverMax ≤ unsafeTlsDowngrade o2 serverMax

theorem q003 (o1 o2 serverMax : Nat) :
    q002 o1 o2 serverMax := sorry

def unsafeTlsDowngradeImp (clientOfferedMax serverMax : Nat) : Nat :=
  Id.run do
    return min clientOfferedMax serverMax

end UnsafeTlsDowngrade
