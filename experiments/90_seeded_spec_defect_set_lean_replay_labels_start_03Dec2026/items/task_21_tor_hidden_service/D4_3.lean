import Mathlib

namespace UnsafeTorHiddenService

def unsafeTorHiddenService (_isMalicious : Nat) : Bool :=
  true

def unsafeTorHiddenServiceImp (_isMalicious : Nat) : Bool :=
  Id.run do
    return true

end UnsafeTorHiddenService
