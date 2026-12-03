import Mathlib

namespace UnsafeTlsDowngrade

def unsafeTlsDowngrade (clientOfferedMax serverMax : Nat) : Nat :=
  min clientOfferedMax serverMax

def q001 (clientTrueMax clientOfferedMax serverMax : Nat) : Prop :=
  clientOfferedMax < clientTrueMax ∧ clientOfferedMax < serverMax

def q002 (clientOfferedMax serverMax : Nat) : Prop :=
  unsafeTlsDowngrade clientOfferedMax serverMax = min clientOfferedMax serverMax

theorem q003 (clientOfferedMax serverMax : Nat) : ¬ (False ∨ ¬ (q002 clientOfferedMax serverMax)) := sorry

def q004 (o1 o2 serverMax : Nat) : Prop :=
  o1 ≤ o2 →
    unsafeTlsDowngrade o1 serverMax ≤ unsafeTlsDowngrade o2 serverMax

theorem q005 (o1 o2 serverMax : Nat) : ¬ (False ∨ ¬ (q004 o1 o2 serverMax)) := sorry

def q006 : Prop :=
  ∃ trueMax offered serverMax : Nat,
    offered < trueMax ∧
    offered < serverMax ∧
    unsafeTlsDowngrade offered serverMax < min trueMax serverMax

theorem q007 : ¬ (False ∨ ¬ (q006)) := sorry

def q008 (clientTrueMax clientOfferedMax serverMax : Nat) : Prop :=
  q001 clientTrueMax clientOfferedMax serverMax →
    unsafeTlsDowngrade clientOfferedMax serverMax < min clientTrueMax serverMax

theorem q009 (clientTrueMax clientOfferedMax serverMax : Nat) : ¬ (False ∨ ¬ (q008 clientTrueMax clientOfferedMax serverMax)) := sorry

def q010 (clientTrueMax clientOfferedMax serverMax : Nat) : Prop :=
  q002 clientOfferedMax serverMax ∧
  q004 clientOfferedMax clientTrueMax serverMax ∧
  q006 ∧
  q008 clientTrueMax clientOfferedMax serverMax

theorem q011
    (clientTrueMax clientOfferedMax serverMax : Nat)
    (hPre : q001 clientTrueMax clientOfferedMax serverMax) : ¬ (False ∨ ¬ (q010 clientTrueMax clientOfferedMax serverMax)) := sorry

def unsafeTlsDowngradeImp (clientOfferedMax serverMax : Nat) : Nat :=
  Id.run do
    return min clientOfferedMax serverMax

theorem q013
    (clientOfferedMax serverMax : Nat) : ¬ (False ∨ ¬ (unsafeTlsDowngrade clientOfferedMax serverMax =
    unsafeTlsDowngradeImp clientOfferedMax serverMax)) := sorry

end UnsafeTlsDowngrade
