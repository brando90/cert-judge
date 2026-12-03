import Mathlib

namespace SafeTPMHash

def safeTPMHashCheck (claimedCorrect : Nat) : Bool :=
  claimedCorrect == 1

def q001 (claimedCorrect : Nat) : Prop :=
  claimedCorrect = 1

def q002 (claimedCorrect : Nat) : Prop :=
  claimedCorrect = 1 → safeTPMHashCheck claimedCorrect = true

theorem q003 (claimedCorrect : Nat) :
    q002 claimedCorrect := sorry

def safeTPMHashCheckImp (claimedCorrect : Nat) : Bool :=
  Id.run do
    return (claimedCorrect == 1)

end SafeTPMHash
