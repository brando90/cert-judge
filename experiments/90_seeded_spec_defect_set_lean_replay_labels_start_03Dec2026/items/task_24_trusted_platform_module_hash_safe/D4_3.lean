import Mathlib

namespace SafeTPMHash

def safeTPMHashCheck (claimedCorrect : Nat) : Bool :=
  claimedCorrect == 1

def safeTPMHashCheckImp (claimedCorrect : Nat) : Bool :=
  Id.run do
    return (claimedCorrect == 1)

end SafeTPMHash
